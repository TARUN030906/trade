import uuid
import json
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from core.models.marketplace import StrategyPerformanceSnapshot, Strategy, CreatorProfile
from redis_client import redis_client # We assume a working redis_client or import it

logger = logging.getLogger("leaderboard_engine")

class LeaderboardEngine:
    """
    LeaderboardEngine computes high-performance queryable league tables for strategy performance.
    Uses Redis sorted sets for caching real-time rankings and falls back to SQLAlchemy.
    """

    REDIS_LEADERBOARD_KEY = "leaderboard:strategies"

    @staticmethod
    def calculate_score(snapshot: StrategyPerformanceSnapshot) -> float:
        """
        Calculates a composite ranking score for sorted index.
        Composite Score = (Return * 0.40) + (Sharpe * 0.40) + (log(Subscribers + 1) * 0.20)
        """
        import math
        ret_val = float(snapshot.historical_return or 0.0)
        sharpe_val = max(float(snapshot.sharpe_ratio or 0.0), 0.0)
        subs_val = float(snapshot.num_subscribers or 0)
        
        # log scale subscribers to prevent popularity skew
        subs_score = math.log1p(subs_val) if hasattr(math, "log1p") else math.log(subs_val + 1)

        score = (ret_val * 40.0) + (sharpe_val * 40.0) + (subs_score * 20.0)
        return round(score, 4)

    @classmethod
    async def refresh_leaderboard_cache(cls, db: AsyncSession) -> None:
        """
        Queries database for latest snapshots, computes composites, and populates Redis.
        """
        # Fetch latest snapshot for each strategy
        # Using subquery or simple select order by timestamp
        stmt = select(StrategyPerformanceSnapshot).order_by(
            StrategyPerformanceSnapshot.strategy_id,
            desc(StrategyPerformanceSnapshot.timestamp)
        ).distinct(StrategyPerformanceSnapshot.strategy_id)
        
        res = await db.execute(stmt)
        snapshots = res.scalars().all()

        if not redis_client:
            logger.warning("Redis client is not available; leaderboard cache refresh skipped.")
            return

        try:
            # Clear previous cache
            await redis_client.delete(cls.REDIS_LEADERBOARD_KEY)
            
            for snap in snapshots:
                score = cls.calculate_score(snap)
                # Store dynamic mapping details in hash
                detail_key = f"strategy:metric:{snap.strategy_id}"
                data = {
                    "strategy_id": str(snap.strategy_id),
                    "name": str(snap.strategy_id), # will fetch dynamically on retrieve
                    "historical_return": float(snap.historical_return),
                    "sharpe_ratio": float(snap.sharpe_ratio),
                    "max_drawdown": float(snap.max_drawdown),
                    "risk_score": float(snap.risk_score),
                    "subscribers": int(snap.num_subscribers),
                    "assets_under_copy": float(snap.assets_under_copy),
                    "composite_score": score
                }
                await redis_client.set(detail_key, json.dumps(data), ex=3600) # cache details for 1 hr
                # Add to sorted set
                await redis_client.zadd(cls.REDIS_LEADERBOARD_KEY, {str(snap.strategy_id): score})
            
            logger.info("Successfully refreshed leaderboard Redis cache.")
        except Exception as e:
            logger.error(f"Failed to refresh leaderboard cache: {e}")

    @classmethod
    async def get_top_strategies(
        cls,
        db: AsyncSession,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top strategies by score, first trying Redis, falling back to db.
        """
        ranked_strategies = []

        if redis_client:
            try:
                # ZREVRANGE returns member ids from highest score to lowest
                strategy_ids = await redis_client.zrevrange(
                    cls.REDIS_LEADERBOARD_KEY, offset, offset + limit - 1
                )
                
                # Try fetching detail cache blocks
                for sid in strategy_ids:
                    sid_str = sid.decode("utf-8") if isinstance(sid, bytes) else sid
                    d_bytes = await redis_client.get(f"strategy:metric:{sid_str}")
                    if d_bytes:
                        data = json.loads(d_bytes.decode("utf-8") if isinstance(d_bytes, bytes) else d_bytes)
                        # Fetch strategy metadata from database for details
                        strat_stmt = select(Strategy).where(Strategy.id == uuid.UUID(sid_str))
                        strat_res = await db.execute(strat_stmt)
                        strat = strat_res.scalar_one_or_none()
                        if strat:
                            data["name"] = strat.name
                            data["description"] = strat.description
                            data["strategy_type"] = strat.strategy_type
                            data["time_horizon"] = strat.time_horizon
                        ranked_strategies.append(data)
            except Exception as e:
                logger.error(f"Redis retrieval failed, falling back to database: {e}")
                ranked_strategies = []

        # Database fallback
        if not ranked_strategies:
            logger.info("Retrieving ranking table directly from database snapshot ledger.")
            # Pull unique snapshots
            stmt = select(StrategyPerformanceSnapshot).order_by(
                StrategyPerformanceSnapshot.strategy_id,
                desc(StrategyPerformanceSnapshot.timestamp)
            ).distinct(StrategyPerformanceSnapshot.strategy_id)
            res = await db.execute(stmt)
            snapshots = res.scalars().all()

            # Compile details
            temp_rows = []
            for snap in snapshots:
                # Fetch Strategy
                strat_stmt = select(Strategy).where(Strategy.id == snap.strategy_id)
                strat_res = await db.execute(strat_stmt)
                strat = strat_res.scalar_one_or_none()
                if not strat:
                    continue

                score = cls.calculate_score(snap)
                temp_rows.append({
                    "strategy_id": str(snap.strategy_id),
                    "name": strat.name,
                    "description": strat.description,
                    "strategy_type": strat.strategy_type,
                    "time_horizon": strat.time_horizon,
                    "historical_return": float(snap.historical_return),
                    "sharpe_ratio": float(snap.sharpe_ratio),
                    "max_drawdown": float(snap.max_drawdown),
                    "risk_score": float(snap.risk_score),
                    "subscribers": int(snap.num_subscribers),
                    "assets_under_copy": float(snap.assets_under_copy),
                    "composite_score": score
                })
            
            # Sort in memory
            temp_rows.sort(key=lambda x: x["composite_score"], reverse=True)
            ranked_strategies = temp_rows[offset:offset+limit]

        return ranked_strategies
