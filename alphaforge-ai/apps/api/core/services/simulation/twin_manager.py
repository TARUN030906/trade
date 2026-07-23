from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.digital_twin import DigitalTwin

class TwinSynchronizationManager:
    """Manages the creation, retrieval, and synchronization of isolated Digital Twins."""

    @staticmethod
    async def get_or_create_twin(
        db: AsyncSession,
        name: str,
        twin_type: str,
        description: Optional[str] = None
    ) -> DigitalTwin:
        stmt = select(DigitalTwin).where(
            DigitalTwin.name == name,
            DigitalTwin.twin_type == twin_type
        )
        res = await db.execute(stmt)
        twin = res.scalar_one_or_none()

        if not twin:
            # Default mock production state data, mapping stack parameters
            default_states = {
                "PORTFOLIO": {
                    "holdings": {"AAPL": 1000, "MSFT": 800, "TSLA": 500},
                    "cash_usd": 250000.0,
                    "last_updated": datetime.utcnow().isoformat()
                },
                "MARKET": {
                    "volatility_index": 18.5,
                    "rates": {"USD_EUR": 0.92, "USD_GBP": 0.77},
                    "sp500_level": 5100.0
                },
                "WORKFLOW": {
                    "active_pipelines": 12,
                    "throughput_per_sec": 4.5,
                    "queue_backlog": 0
                },
                "INFRASTRUCTURE": {
                    "cpu_utilization": 42.5,
                    "memory_utilization": 60.2,
                    "active_pods": 8
                },
                "AI_MODEL": {
                    "sentiment_classifier_accuracy": 0.89,
                    "returns_predictor_r2": 0.68,
                    "last_train_run": "2026-07-21T00:00:00Z"
                },
                "ORGANIZATION": {
                    "active_seats": 140,
                    "daily_operations_cost_usd": 12500.0
                }
            }

            state = default_states.get(twin_type.upper(), {"custom": True, "created_at": datetime.utcnow().isoformat()})
            twin = DigitalTwin(
                name=name,
                twin_type=twin_type.upper(),
                description=description,
                state_data=state,
                version="1.0.0"
            )
            db.add(twin)
            await db.commit()
            await db.refresh(twin)
        
        return twin

    @staticmethod
    async def sync_twin(
        db: AsyncSession,
        twin_id: str,
        live_production_data: Dict[str, Any]
    ) -> DigitalTwin:
        """Syncs the digital twin state repository with live production values."""
        stmt = select(DigitalTwin).where(DigitalTwin.id == twin_id)
        res = await db.execute(stmt)
        twin = res.scalar_one_or_none()
        if not twin:
            raise ValueError(f"Digital Twin with ID {twin_id} not found")

        # Isolated sync without touching live production writes
        twin.state_data = {
            **twin.state_data,
            **live_production_data,
            "last_synced": datetime.utcnow().isoformat()
        }
        twin.version = f"1.0.{int(twin.version.split('.')[-1]) + 1}"
        db.add(twin)
        await db.commit()
        await db.refresh(twin)
        return twin
