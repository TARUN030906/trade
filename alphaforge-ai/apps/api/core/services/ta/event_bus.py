"""
Technical Analysis Event Bus.
Subscribes to market stream channels, triggers calculation pipelines, and publishes TA updates/signals.
"""
import json
import asyncio
import logging
import pandas as pd
from typing import Dict, Any, Optional
from redis.asyncio import Redis
from redis_client import get_redis_pool

from core.services.ta.pipeline import TechnicalAnalysisPipeline

logger = logging.getLogger(__name__)

# Global Pipeline and Event Bus Instance
ta_pipeline_instance = TechnicalAnalysisPipeline()
event_bus_task: Optional[asyncio.Task] = None
is_running = False

async def start_ta_event_bus():
    """
    Subscribes to market candle updates channel and initiates the calculator pipeline.
    """
    global is_running, event_bus_task
    if is_running:
        return
        
    is_running = True
    event_bus_task = asyncio.create_task(_subscription_loop())
    logger.info("Technical Analysis Event Bus started successfully.")

async def stop_ta_event_bus():
    """
    Cancels the background execution task.
    """
    global is_running, event_bus_task
    if not is_running:
        return
        
    is_running = False
    if event_bus_task:
        event_bus_task.cancel()
        try:
            await event_bus_task
        except asyncio.CancelledError:
            pass
        event_bus_task = None
    logger.info("Technical Analysis Event Bus stopped.")

async def _subscription_loop():
    """
    Core Redis subscription loop listening to market candle feeds.
    """
    pool = get_redis_pool()
    redis_conn = Redis(connection_pool=pool)
    pubsub = redis_conn.pubsub()
    
    # Listen to both live feed candles and replay channels
    await pubsub.subscribe("market:channel:candles", "market:replay:candles")
    logger.info("Subscribed to market:channel:candles and market:replay:candles.")
    
    try:
        while is_running:
            try:
                # Read message with a short timeout to check loop flag
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message is None:
                    continue
                    
                data_str = message.get("data")
                if not data_str:
                    continue
                    
                data = json.loads(data_str)
                symbol = data.get("symbol")
                timeframe = data.get("timeframe")
                
                if not symbol or not timeframe:
                    continue
                    
                # Format into pandas row
                row = {
                    "timestamp": data.get("timestamp"),
                    "open": float(data.get("open", 0.0)),
                    "high": float(data.get("high", 0.0)),
                    "low": float(data.get("low", 0.0)),
                    "close": float(data.get("close", 0.0)),
                    "volume": float(data.get("volume", 0.0))
                }
                
                df = pd.DataFrame([row])
                
                # Ingest to central pipeline buffer
                ta_pipeline_instance.ingest_candles(symbol, timeframe, df)
                
                # Execute math calculations
                calc_results = ta_pipeline_instance.run_calculations(symbol, timeframe)
                
                if calc_results:
                    # Publish computed indicators snapshot
                    ind_channel = f"ta:indicators:{symbol.upper()}:{timeframe}"
                    await redis_conn.publish(ind_channel, json.dumps(calc_results))
                    await redis_conn.publish("ta:channel:indicators", json.dumps(calc_results))
                    
                    # Publish signal events if any trigger
                    signals = calc_results.get("signals", [])
                    if signals:
                        signal_payload = {
                            "symbol": symbol.upper(),
                            "timeframe": timeframe,
                            "timestamp": calc_results.get("timestamp"),
                            "close": calc_results["ohlc"]["close"],
                            "signals": signals
                        }
                        sig_channel = f"ta:signals:{symbol.upper()}"
                        await redis_conn.publish(sig_channel, json.dumps(signal_payload))
                        await redis_conn.publish("ta:channel:signals", json.dumps(signal_payload))
                        
            except asyncio.CancelledError:
                break
            except Exception as ex:
                logger.error(f"Error in TA event bus subscription processing: {ex}")
                await asyncio.sleep(0.5)
    finally:
        await pubsub.unsubscribe()
        await redis_conn.aclose()
