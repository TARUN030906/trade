import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.quant_research import ResearchReport, ResearchExperimentSnapshot

class PublishingEngineService:
    @staticmethod
    async def generate_report(
        db: AsyncSession,
        workspace_id: uuid.UUID,
        name: str,
        author_id: uuid.UUID,
        snapshot_ids: List[uuid.UUID]
    ) -> ResearchReport:
        """
        Synthesizes research experiment statistics and metrics comparison logs
        into an institutional PDF/Markdown report reference.
        """
        # Fetch snapshots
        snapshots_data = []
        for sid in snapshot_ids:
            stmt = select(ResearchExperimentSnapshot).where(ResearchExperimentSnapshot.id == sid)
            res = await db.execute(stmt)
            snap = res.scalar_one_or_none()
            if snap:
                snapshots_data.append(snap)
                # Update snapshot with published status
                snap.publication_status = "PUBLISHED"

        # Construct Report metadata
        metadata_payload = {
            "snapshots_counted": len(snapshots_data),
            "snapshot_ids": [str(s.id) for s in snapshots_data],
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "models_compared": [s.model_version for s in snapshots_data],
            "metrics_summary": [
                {
                    "snapshot_id": str(s.id),
                    "f1_score": s.validation_metrics.get("f1_score", 0.0),
                    "sharpe_ratio": s.backtest_metrics.get("sharpe_ratio", 0.0),
                    "max_drawdown": s.backtest_metrics.get("max_drawdown", 0.0)
                }
                for s in snapshots_data
            ]
        }

        # Safe Mock PDF Storage path
        doc_path = f"/artifacts/reports/report_{uuid.uuid4().hex[:8]}.pdf"

        report = ResearchReport(
            workspace_id=workspace_id,
            name=name,
            doc_path=doc_path,
            author_id=author_id,
            metadata_payload=metadata_payload
        )
        db.add(report)
        await db.commit()
        await db.refresh(report)
        return report

    @staticmethod
    async def get_report(db: AsyncSession, report_id: uuid.UUID) -> Optional[ResearchReport]:
        stmt = select(ResearchReport).where(ResearchReport.id == report_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()
