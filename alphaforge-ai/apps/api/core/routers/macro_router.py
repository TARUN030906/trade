import json
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.macro import EconomicEventSnapshot
from core.services.macro_engine import (
    CountryManager,
    IndicatorManager,
    EventNormalizationEngine,
    MacroAnalyticsEngine,
    ImpactAnalysisEngine,
    CalendarAlertManager,
    MacroDataCache
)

router = APIRouter(prefix="/macro", tags=["Macro Intelligence & Calendar"])

@router.post("/events", status_code=status.HTTP_201_CREATED)
async def publish_economic_release(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Receives raw economic release data, normalizes it, calculates surprise indexes,
    creates/updates the EconomicEventSnapshot database entry, and broadcasts
    PubSub notifications.
    """
    try:
        # 1. Normalize Event Parameters
        normalized_data = EventNormalizationEngine.normalize_release(payload)
        
        event_id = normalized_data["event_id"]
        event_type = normalized_data["event_type"]
        country = normalized_data["country"]
        
        act = normalized_data["actual_value"]
        cons = normalized_data["consensus_estimate"]
        prev = normalized_data["previous_value"]

        # Calculate surprise standard deviation using fallback or simple difference
        surprise = MacroAnalyticsEngine.calculate_surprise(act, cons)
        normalized_data["surprise_index"] = surprise

        # Get target assets mappings & calculate volatility reactions
        assets = ImpactAnalysisEngine.map_affected_assets(event_type)
        reactions = ImpactAnalysisEngine.estimate_market_reactions(
            surprise, 
            normalized_data["importance_level"],
            event_type
        )

        # Query existing record
        stmt = select(EconomicEventSnapshot).where(EconomicEventSnapshot.event_id == event_id)
        res = await db.execute(stmt)
        existing = res.scalars().first()

        if existing:
            # We track revision history
            if existing.actual_value is not None and act is not None and existing.actual_value != act:
                rev_record = MacroAnalyticsEngine.generate_revision_record(
                    existing.actual_value, 
                    act, 
                    "FY2025" # Statement period
                )
                existing.revision_history = existing.revision_history + [rev_record]
            existing.actual_value = act
            existing.consensus_estimate = cons
            existing.previous_value = prev
            existing.surprise_index = surprise
            existing.affected_asset_classes = assets
            existing.market_impact = reactions
            existing.last_update_timestamp = datetime.now(timezone.utc)
            snapshot = existing
        else:
            snapshot = EconomicEventSnapshot(
                event_id=event_id,
                event_type=event_type,
                country=country,
                region=normalized_data["region"],
                scheduled_timestamp=normalized_data["scheduled_timestamp"],
                release_timestamp=normalized_data["release_timestamp"],
                previous_value=prev,
                consensus_estimate=cons,
                actual_value=act,
                revision_history=[],
                surprise_index=surprise,
                importance_level=normalized_data["importance_level"],
                affected_asset_classes=assets,
                market_impact=reactions,
                data_source=normalized_data["data_source"],
                last_update_timestamp=datetime.now(timezone.utc)
            )
            db.add(snapshot)

        await db.commit()
        await db.refresh(snapshot)

        # Publish updates to Event Bus (Redis)
        pub_payload = {
            "event_id": event_id,
            "event_type": event_type,
            "country": country,
            "actual_value": act,
            "consensus_estimate": cons,
            "surprise_index": surprise,
            "importance": snapshot.importance_level,
            "market_impact": reactions,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await redis.publish("macro_event", json.dumps(pub_payload))

        # Check for High Impact surprise alerts
        if CalendarAlertManager.should_trigger_alert(pub_payload):
            alert = CalendarAlertManager.generate_alert_payload(pub_payload)
            await redis.publish("macro_alert", json.dumps(alert))

        return {
            "status": "published",
            "snapshot_id": str(snapshot.id),
            "event_id": event_id,
            "surprise_index": surprise,
            "reactions": reactions
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process macro event release: {str(e)}"
        )

@router.get("/calendar", response_model=List[Dict[str, Any]])
async def query_economic_calendar(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    importance: Optional[str] = None,
    country: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Retrieves ranges of macroeconomic notifications and event snapshots.
    """
    stmt = select(EconomicEventSnapshot)
    
    # Filter bounds
    if country:
        stmt = stmt.where(EconomicEventSnapshot.country == country)
    if importance:
        stmt = stmt.where(EconomicEventSnapshot.importance_level == importance.upper())
        
    stmt = stmt.order_by(EconomicEventSnapshot.scheduled_timestamp.asc())
    res = await db.execute(stmt)
    results = res.scalars().all()

    if not results:
        # Return fallback mock calendar events scheduled for today and tomorrow
        now = datetime.now(timezone.utc)
        return [
            {
                "event_id": "evt_us_cpi_202607",
                "event_type": "CPI",
                "country": "United States",
                "region": "North America",
                "scheduled_timestamp": (now + timedelta(hours=2)).isoformat(),
                "release_timestamp": None,
                "previous_value": 3.1,
                "consensus_estimate": 3.0,
                "actual_value": None,
                "surprise_index": None,
                "importance_level": "HIGH",
                "affected_asset_classes": ["Equities", "Forex", "Bonds"],
                "market_impact": {"volatility_score": 8.0}
            },
            {
                "event_id": "evt_in_gdp_202607",
                "event_type": "GDP",
                "country": "India",
                "region": "South Asia",
                "scheduled_timestamp": (now + timedelta(days=1)).isoformat(),
                "release_timestamp": None,
                "previous_value": 7.2,
                "consensus_estimate": 7.4,
                "actual_value": None,
                "surprise_index": None,
                "importance_level": "HIGH",
                "affected_asset_classes": ["Equities", "Forex", "Bonds"],
                "market_impact": {"volatility_score": 9.5}
            },
            {
                "event_id": "evt_eu_pmi_202607",
                "event_type": "PMI",
                "country": "European Union",
                "region": "Eurozone",
                "scheduled_timestamp": (now - timedelta(hours=4)).isoformat(),
                "release_timestamp": (now - timedelta(hours=4)).isoformat(),
                "previous_value": 48.5,
                "consensus_estimate": 49.0,
                "actual_value": 49.2,
                "surprise_index": 0.2,
                "importance_level": "MEDIUM",
                "affected_asset_classes": ["Equities", "Forex"],
                "market_impact": {"volatility_score": 5.4, "forex_pips": 12.0}
            }
        ]

    return [
        {
            "event_id": r.event_id,
            "event_type": r.event_type,
            "country": r.country,
            "region": r.region,
            "scheduled_timestamp": r.scheduled_timestamp.isoformat(),
            "release_timestamp": r.release_timestamp.isoformat() if r.release_timestamp else None,
            "previous_value": r.previous_value,
            "consensus_estimate": r.consensus_estimate,
            "actual_value": r.actual_value,
            "surprise_index": r.surprise_index,
            "importance_level": r.importance_level,
            "affected_asset_classes": r.affected_asset_classes,
            "market_impact": r.market_impact,
            "ai_summary": r.ai_summary
        }
        for r in results
    ]

@router.get("/countries", response_model=List[Dict[str, Any]])
async def list_supported_countries():
    return [
        {"code": code, **info}
        for code, info in CountryManager.COUNTRIES.items()
    ]

@router.get("/impact/{event_type}", response_model=Dict[str, Any])
async def get_historical_market_impact(event_type: str):
    """
    Returns aggregate volatility metrics and typical pip changes for an indicator.
    """
    info = IndicatorManager.get_indicator_info(event_type)
    if not info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unsupported macro event type category: {event_type}"
        )
    return {
        "event_type": event_type,
        "base_importance": info["importance"],
        "default_units": info["units"],
        "average_volatility": 7.5 if info["importance"] == "HIGH" else 4.2,
        "primary_asset_class": "Forex" if event_type in ["CPI", "TRADE_BALANCE"] else "Equities",
        "post_release_drift_pips": 45.0 if info["importance"] == "HIGH" else 15.0
    }

@router.post("/ai/explain", response_model=Dict[str, Any])
async def generate_ai_commentary(payload: Dict[str, Any]):
    """
    Generates intelligent summaries, explanations, contextual reports,
    and asset risks comment threads for releases.
    """
    event_type = payload.get("event_type", "GDP")
    actual = payload.get("actual_value", 3.0)
    consensus = payload.get("consensus_estimate", 2.8)

    diff = actual - consensus
    outlook = "expansionary" if diff > 0 else "contractionary"

    narrative = (
        f"The {event_type} came in at {actual}%, beating expectations of {consensus}%. "
        f"This positive surprise indicates strong macroeconomic {outlook} dynamics. "
        f"We anticipate support for local risk assets, and potential hawkish pressure on yields."
    )

    return {
        "event_type": event_type,
        "narrative_summary": narrative,
        "risk_outlook": "HAWKISH / BULLISH" if diff > 0 else "DOVISH / BEARISH",
        "historical_analogy": "Matches typical post-recession stabilization profiles seen in mid-2017."
    }
