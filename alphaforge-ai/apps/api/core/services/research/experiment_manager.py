import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.quant_research import ResearchExperiment, ResearchExperimentSnapshot, ResearchReview

class ExperimentManagerService:
    @staticmethod
    async def create_experiment(
        db: AsyncSession,
        workspace_id: uuid.UUID,
        name: str,
        description: Optional[str] = None,
        parent_experiment_id: Optional[uuid.UUID] = None,
        user_id: Optional[uuid.UUID] = None
    ) -> ResearchExperiment:
        experiment = ResearchExperiment(
            workspace_id=workspace_id,
            name=name,
            description=description,
            parent_experiment_id=parent_experiment_id,
            created_by=user_id
        )
        db.add(experiment)
        await db.commit()
        await db.refresh(experiment)
        return experiment

    @staticmethod
    async def get_experiment(db: AsyncSession, experiment_id: uuid.UUID) -> Optional[ResearchExperiment]:
        stmt = select(ResearchExperiment).where(ResearchExperiment.id == experiment_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def log_snapshot(
        db: AsyncSession,
        experiment_id: uuid.UUID,
        workspace_id: uuid.UUID,
        dataset_version_id: uuid.UUID,
        feature_pipeline_id: uuid.UUID,
        model_version: str,
        hypervalues: Dict[str, Any],
        training_metrics: Dict[str, Any],
        validation_metrics: Dict[str, Any],
        backtest_metrics: Dict[str, Any],
        benchmark_comparison: Dict[str, Any],
        generated_artifacts: List[str] = [],
        execution_environment: Dict[str, Any] = {},
        researchers: List[str] = []
    ) -> ResearchExperimentSnapshot:
        snapshot = ResearchExperimentSnapshot(
            experiment_id=experiment_id,
            workspace_id=workspace_id,
            dataset_version_id=dataset_version_id,
            feature_pipeline_id=feature_pipeline_id,
            model_version=model_version,
            hypervalues=hypervalues,
            training_metrics=training_metrics,
            validation_metrics=validation_metrics,
            backtest_metrics=backtest_metrics,
            benchmark_comparison=benchmark_comparison,
            generated_artifacts=generated_artifacts,
            execution_environment=execution_environment,
            researchers=researchers,
            review_status="PENDING",
            publication_status="DRAFT"
        )
        db.add(snapshot)
        
        # Mark parent experiment as completed
        stmt = select(ResearchExperiment).where(ResearchExperiment.id == experiment_id)
        res = await db.execute(stmt)
        expr = res.scalar_one_or_none()
        if expr:
            expr.status = "COMPLETED"
            
        await db.commit()
        await db.refresh(snapshot)
        return snapshot

    @staticmethod
    async def get_snapshot(db: AsyncSession, snapshot_id: uuid.UUID) -> Optional[ResearchExperimentSnapshot]:
        stmt = select(ResearchExperimentSnapshot).where(ResearchExperimentSnapshot.id == snapshot_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def create_review(
        db: AsyncSession,
        snapshot_id: uuid.UUID,
        reviewer_id: uuid.UUID,
        review_status: str,
        comments: str,
        changes_payload: Dict[str, Any] = {}
    ) -> ResearchReview:
        review = ResearchReview(
            snapshot_id=snapshot_id,
            reviewer_id=reviewer_id,
            review_status=review_status,
            comments=comments,
            changes_payload=changes_payload
        )
        db.add(review)
        
        # Update snapshot status if review includes decision
        if review_status in ["APPROVED", "CHANGES_REQUESTED"]:
            stmt = select(ResearchExperimentSnapshot).where(ResearchExperimentSnapshot.id == snapshot_id)
            res = await db.execute(stmt)
            snap = res.scalar_one_or_none()
            if snap:
                snap.review_status = review_status
                
        await db.commit()
        await db.refresh(review)
        return review

    @staticmethod
    async def compare_snapshots(db: AsyncSession, snapshot_ids: List[uuid.UUID]) -> List[Dict[str, Any]]:
        comparison = []
        for sid in snapshot_ids:
            snap = await ExperimentManagerService.get_snapshot(db, sid)
            if snap:
                comparison.append({
                    "snapshot_id": str(snap.id),
                    "model_version": snap.model_version,
                    "hypervalues": snap.hypervalues,
                    "accuracy": snap.validation_metrics.get("accuracy", 0.0),
                    "precision": snap.validation_metrics.get("precision", 0.0),
                    "recall": snap.validation_metrics.get("recall", 0.0),
                    "f1_score": snap.validation_metrics.get("f1_score", 0.0),
                    "sharpe_ratio": snap.backtest_metrics.get("sharpe_ratio", 0.0),
                    "sortino_ratio": snap.backtest_metrics.get("sortino_ratio", 0.0),
                    "max_drawdown": snap.backtest_metrics.get("max_drawdown", 0.0),
                    "latency_ms": snap.execution_environment.get("latency_ms", None),
                    "review_status": snap.review_status
                })
        return comparison
