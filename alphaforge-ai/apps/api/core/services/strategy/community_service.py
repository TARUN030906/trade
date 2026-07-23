import uuid
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from core.models.marketplace import (
    CreatorProfile, Strategy, CommunityDiscussion, CommunityComment, StrategyReview
)

class CommunityService:
    """
    CommunityService handles the social networking features of AlphaForge Marketplace,
    including commenting, thread moderation, and creator profile verification.
    """

    @staticmethod
    async def create_creator_profile(
        db: AsyncSession,
        user_id: uuid.UUID,
        display_name: str,
        bio: str
    ) -> CreatorProfile:
        # Check if already exists
        stmt = select(CreatorProfile).where(CreatorProfile.user_id == user_id)
        res = await db.execute(stmt)
        profile = res.scalar_one_or_none()
        if profile:
            raise ValueError("Creator profile already exists for this user.")

        profile = CreatorProfile(
            id=uuid.uuid4(),
            user_id=user_id,
            display_name=display_name,
            bio=bio,
            is_verified=False,
            reputation_score=10.0, # base default
            revenue_share_pct=20.0
        )
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
        return profile

    @staticmethod
    async def verify_creator(db: AsyncSession, creator_id: uuid.UUID) -> CreatorProfile:
        stmt = select(CreatorProfile).where(CreatorProfile.id == creator_id)
        res = await db.execute(stmt)
        profile = res.scalar_one_or_none()
        if not profile:
            raise ValueError("Creator profile not found.")
        profile.is_verified = True
        profile.reputation_score = min(profile.reputation_score + 25.0, 100.0) # Boost on verification
        await db.commit()
        return profile

    @classmethod
    async def create_discussion(
        cls,
        db: AsyncSession,
        creator_id: uuid.UUID,
        title: str,
        content: str,
        strategy_id: Optional[uuid.UUID] = None,
        is_private: bool = False
    ) -> CommunityDiscussion:
        discussion = CommunityDiscussion(
            id=uuid.uuid4(),
            creator_id=creator_id,
            strategy_id=strategy_id,
            title=title,
            content=content,
            is_private=is_private
        )
        db.add(discussion)
        
        # Boost creator base score of activity
        stmt = select(CreatorProfile).where(CreatorProfile.id == creator_id)
        res = await db.execute(stmt)
        creator = res.scalar_one_or_none()
        if creator:
            creator.reputation_score = min(creator.reputation_score + 0.5, 100.0)

        await db.commit()
        await db.refresh(discussion)
        return discussion

    @staticmethod
    async def add_comment(
        db: AsyncSession,
        discussion_id: uuid.UUID,
        user_id: uuid.UUID,
        content: str
    ) -> CommunityComment:
        # Check if discussion exists
        stmt = select(CommunityDiscussion).where(CommunityDiscussion.id == discussion_id)
        res = await db.execute(stmt)
        disc = res.scalar_one_or_none()
        if not disc:
            raise ValueError("Discussion thread not found.")

        comment = CommunityComment(
            id=uuid.uuid4(),
            discussion_id=discussion_id,
            user_id=user_id,
            content=content
        )
        db.add(comment)
        await db.commit()
        await db.refresh(comment)
        return comment

    @staticmethod
    async def post_review(
        db: AsyncSession,
        strategy_id: uuid.UUID,
        user_id: uuid.UUID,
        rating: int, # 1-5
        comment: Optional[str] = None
    ) -> StrategyReview:
        if rating < 1 or rating > 5:
            raise ValueError("Rating must be between 1 and 5.")

        # Check strategy existence
        strat_stmt = select(Strategy).where(Strategy.id == strategy_id)
        strat_res = await db.execute(strat_stmt)
        strategy = strat_res.scalar_one_or_none()
        if not strategy:
            raise ValueError("Strategy not found.")

        # Upsert Strategy Review
        stmt = select(StrategyReview).where(
            StrategyReview.strategy_id == strategy_id,
            StrategyReview.user_id == user_id
        )
        res = await db.execute(stmt)
        review = res.scalar_one_or_none()

        if review:
            review.rating = rating
            review.comment = comment
        else:
            review = StrategyReview(
                id=uuid.uuid4(),
                strategy_id=strategy_id,
                user_id=user_id,
                rating=rating,
                comment=comment
            )
            db.add(review)

        # Re-calc creator reputation based on average review rating
        creator_stmt = select(CreatorProfile).where(CreatorProfile.id == strategy.creator_id)
        creator_res = await db.execute(creator_stmt)
        creator = creator_res.scalar_one_or_none()
        if creator:
            # Shift reputation score towards rating average
            current_rep = creator.reputation_score
            weighted_rating = float(rating) * 20.0 # scale 5-star to 100 max
            # smooth moving average: 95% previous, 5% new rating
            creator.reputation_score = min(max((current_rep * 0.95) + (weighted_rating * 0.05), 1.0), 100.0)

        await db.commit()
        await db.refresh(review)
        return review

    @staticmethod
    async def get_strategy_discussions(
        db: AsyncSession,
        strategy_id: uuid.UUID
    ) -> List[CommunityDiscussion]:
        stmt = select(CommunityDiscussion).where(
            CommunityDiscussion.strategy_id == strategy_id
        ).order_by(desc(CommunityDiscussion.created_at))
        res = await db.execute(stmt)
        return list(res.scalars().all())

    @staticmethod
    async def get_discussion_comments(
        db: AsyncSession,
        discussion_id: uuid.UUID
    ) -> List[CommunityComment]:
        stmt = select(CommunityComment).where(
            CommunityComment.discussion_id == discussion_id
        ).order_by(CommunityComment.created_at)
        res = await db.execute(stmt)
        return list(res.scalars().all())
