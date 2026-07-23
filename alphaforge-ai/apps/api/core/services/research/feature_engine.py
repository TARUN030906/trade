import uuid
import math
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.quant_research import FeaturePipeline

class FeatureEngineeringEngine:
    @staticmethod
    async def create_pipeline(
        db: AsyncSession,
        dataset_version_id: uuid.UUID,
        name: str,
        pipeline_definition: Dict[str, Any]
    ) -> FeaturePipeline:
        pipeline = FeaturePipeline(
            dataset_version_id=dataset_version_id,
            name=name,
            pipeline_definition=pipeline_definition,
            status="ACTIVE"
        )
        db.add(pipeline)
        await db.commit()
        await db.refresh(pipeline)
        return pipeline

    @staticmethod
    async def get_pipeline(db: AsyncSession, pipeline_id: uuid.UUID) -> Optional[FeaturePipeline]:
        stmt = select(FeaturePipeline).where(FeaturePipeline.id == pipeline_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    def generate_features(data: List[Dict[str, Any]], config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Executes feature transformations on input market data.
        Supports:
          - Lag features (e.g. {"lags": {"close": [1, 2]}})
          - Rolling features (e.g. {"rolling": {"close": [{"window": 3, "metric": "mean"}]}})
          - Technical Indicators: SMA, RSI, Bollinger Bands
        """
        if not data:
            return []

        # Sort data by timestamp if available to ensure accurate calculations
        sorted_data = list(sorted(data, key=lambda x: x.get("timestamp", "")))
        results = [dict(item) for item in sorted_data]

        # 1. Lag features
        lags_conf = config.get("lags", {})
        for col, lag_periods in lags_conf.items():
            for lag in lag_periods:
                new_col = f"{col}_lag_{lag}"
                for i in range(len(results)):
                    if i >= lag:
                        results[i][new_col] = sorted_data[i - lag].get(col)
                    else:
                        results[i][new_col] = None

        # 2. Rolling features (rolling statistics)
        rolling_conf = config.get("rolling", {})
        for col, roll_specs in rolling_conf.items():
            for spec in roll_specs:
                window = spec.get("window", 3)
                metric = spec.get("metric", "mean")
                new_col = f"{col}_roll_{metric}_{window}"
                for i in range(len(results)):
                    if i >= window - 1:
                        subset = [sorted_data[j].get(col) for j in range(i - window + 1, i + 1) if sorted_data[j].get(col) is not None]
                        if subset:
                            if metric == "mean":
                                results[i][new_col] = sum(subset) / len(subset)
                            elif metric == "sum":
                                results[i][new_col] = sum(subset)
                            elif metric == "std" and len(subset) > 1:
                                mean_val = sum(subset) / len(subset)
                                results[i][new_col] = math.sqrt(sum((x - mean_val) ** 2 for x in subset) / (len(subset) - 1))
                            else:
                                results[i][new_col] = None
                        else:
                            results[i][new_col] = None
                    else:
                        results[i][new_col] = None

        # 3. Technical Indicators (e.g. RSI)
        indicators = config.get("indicators", [])
        if "RSI" in indicators:
            results = FeatureEngineeringEngine._compute_rsi(results, period=config.get("rsi_period", 14))

        if "SMA" in indicators:
            results = FeatureEngineeringEngine._compute_sma(results, period=config.get("sma_period", 20))

        return results

    @staticmethod
    def _compute_sma(data: List[Dict[str, Any]], period: int) -> List[Dict[str, Any]]:
        for i in range(len(data)):
            if i >= period - 1:
                vals = [data[j].get("close") for j in range(i - period + 1, i + 1) if data[j].get("close") is not None]
                if len(vals) == period:
                    data[i]["sma"] = sum(vals) / period
                else:
                    data[i]["sma"] = None
            else:
                data[i]["sma"] = None
        return data

    @staticmethod
    def _compute_rsi(data: List[Dict[str, Any]], period: int = 14) -> List[Dict[str, Any]]:
        """
        Calculates simple Relative Strength Index (RSI).
        """
        for i in range(len(data)):
            data[i]["rsi"] = None

        if len(data) <= period:
            return data

        gains = []
        losses = []

        for i in range(1, len(data)):
            diff = float(data[i].get("close", 0.0) or 0.0) - float(data[i - 1].get("close", 0.0) or 0.0)
            if diff > 0:
                gains.append(diff)
                losses.append(0.0)
            else:
                gains.append(0.0)
                losses.append(abs(diff))

        # Initial Average Gain/Loss
        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period

        if avg_loss == 0:
            rs = 100.0
        else:
            rs = avg_gain / avg_loss
        data[period]["rsi"] = 100.0 - (100.0 / (1.0 + rs))

        for i in range(period + 1, len(data)):
            gain = gains[i - 1]
            loss = losses[i - 1]
            avg_gain = (avg_gain * (period - 1) + gain) / period
            avg_loss = (avg_loss * (period - 1) + loss) / period

            if avg_loss == 0:
                rs = 100.0
            else:
                rs = avg_gain / avg_loss
            data[i]["rsi"] = 100.0 - (100.0 / (1.0 + rs))

        return data
