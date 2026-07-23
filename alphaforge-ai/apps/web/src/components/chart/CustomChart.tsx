"use client";

import React, { useEffect, useRef, useState } from "react";
import { useWorkspaceStore, DrawingTool } from "../../store/workspace-store";
import { marketClient, TickData, CandleData } from "../../lib/market-client";
import { authClient } from "../../lib/auth-client";
import {
    DrawingItem,
    DrawingPoint,
    Candle,
    drawElement,
    getMagnetSnapPrice,
} from "./drawing-engine";
import {
    calculateSMA,
    calculateEMA,
    calculateWMA,
    calculateHMA,
    calculatePSAR,
    calculateSuperTrend,
    calculateBollingerBands,
    calculateDonchianChannels,
    calculateKeltnerChannels,
    calculatePivots,
    calculateOptionLevels,
    calculateAIInsights,
    AIInsightMarker,
    OptionLevel,
} from "./overlay-framework";
import { toast } from "sonner";
import { drawPatternOverlays } from "./PatternOverlay";

interface CustomChartProps {
    paneIndex: number;
    symbol: string;
    exchange: string;
    timeframe: string;
    chartType: string;
    overlays: string[];
}

export default function CustomChart({
    paneIndex,
    symbol,
    exchange,
    timeframe,
    chartType,
    overlays,
}: CustomChartProps) {
    const containerRef = useRef<HTMLDivElement>(null);
    const canvasRef = useRef<HTMLCanvasElement>(null);

    // Chart state
    const [candles, setCandles] = useState<Candle[]>([]);
    const [drawings, setDrawings] = useState<DrawingItem[]>([]);
    const [detectedPatterns, setDetectedPatterns] = useState<any[]>([]);
    const [instrumentId, setInstrumentId] = useState<string | null>(null);
    const [hoverCrosshair, setHoverCrosshair] = useState<{ x: number; y: number } | null>(null);

    // Zoom/Pan variables (represented as visible index range)
    const [startIndex, setStartIndex] = useState(0);
    const [endIndex, setEndIndex] = useState(100);

    // Active drawing in-progress
    const [activeDrawing, setActiveDrawing] = useState<DrawingItem | null>(null);

    // Zustand bindings
    const drawingTool = useWorkspaceStore((s) => s.drawingTool);
    const magnetMode = useWorkspaceStore((s) => s.magnetMode);
    const setDrawingTool = useWorkspaceStore((s) => s.setDrawingTool);
    const layoutId = useWorkspaceStore((s) => s.layoutId);
    const workspaceId = useWorkspaceStore((s) => s.workspaceId);
    const sharedCrosshair = useWorkspaceStore((s) => s.sharedCrosshair);
    const updateSharedCrosshair = useWorkspaceStore((s) => s.updateSharedCrosshair);
    const syncCrosshair = useWorkspaceStore((s) => s.syncCrosshair);

    // Drag pan flags
    const isPanning = useRef(false);
    const panStart = useRef({ x: 0, indexOffset: 0 });

    // 1. Fetch search details on update
    useEffect(() => {
        async function loadInstrument() {
            try {
                const response = await authClient.get("/market-data/instruments", {
                    params: { q: symbol },
                });
                const match = response.data.find(
                    (inst: any) =>
                        inst.symbol.toUpperCase() === symbol.toUpperCase() &&
                        inst.exchange.toUpperCase() === exchange.toUpperCase()
                );
                if (match) {
                    setInstrumentId(match.id);
                }
            } catch (err) {
                logger.error("Failed to query instrument catalog for", symbol);
            }
        }
        loadInstrument();
    }, [symbol, exchange]);

    // 2. Fetch history and start websocket listener
    useEffect(() => {
        if (!instrumentId) return;

        let isSubscribed = true;

        async function loadHistory() {
            try {
                const now = new Date();
                const start = new Date(now.getTime() - 24 * 60 * 60 * 1000); // Past 24 hours
                const response = await authClient.get("/market-data/history", {
                    params: {
                        instrument_id: instrumentId,
                        timeframe: timeframe,
                        start_time: start.toISOString(),
                        end_time: now.toISOString(),
                        limit: 500,
                    },
                });

                if (isSubscribed) {
                    const historicalCandles = response.data.map((c: any) => ({
                        timestamp: c.timestamp,
                        open: c.open,
                        high: c.high,
                        low: c.low,
                        close: c.close,
                        volume: c.volume,
                    }));
                    setCandles(historicalCandles);
                    setStartIndex(Math.max(0, historicalCandles.length - 100));
                    setEndIndex(historicalCandles.length);

                    try {
                        const patRes = await authClient.get("/patterns/latest", {
                            params: { symbol, timeframe }
                        });
                        setDetectedPatterns(patRes.data || []);
                    } catch {
                        // Safe ignore
                    }
                }
            } catch {
                toast.error("Failed to load historical values.");
            }
        }

        loadHistory();

        // Setup active ticks tracking
        const targetKey = `${exchange}:${symbol}`.toUpperCase();

        // Subscribe websocket symbols
        marketClient.subscribe([targetKey]);

        const unsubscribeTick = marketClient.addTickListener((tick) => {
            if (
                tick.symbol.toUpperCase() !== symbol.toUpperCase() ||
                tick.exchange.toUpperCase() !== exchange.toUpperCase()
            ) {
                return;
            }

            setCandles((prev) => {
                if (prev.length === 0) return prev;
                const updated = [...prev];
                const lastIndex = updated.length - 1;

                // Simple tick integration logic (updates last price on terminal candle index)
                const active = updated[lastIndex];
                active.close = tick.last_price;
                active.high = Math.max(active.high, tick.last_price);
                active.low = Math.min(active.low, tick.last_price);
                active.volume = tick.volume;

                return updated;
            });
        });

        const unsubscribeCandle = marketClient.addCandleListener((c) => {
            if (
                c.symbol.toUpperCase() !== symbol.toUpperCase() ||
                c.exchange.toUpperCase() !== exchange.toUpperCase() ||
                c.timeframe !== timeframe
            ) {
                return;
            }

            setCandles((prev) => {
                const item = {
                    timestamp: c.timestamp,
                    open: c.open,
                    high: c.high,
                    low: c.low,
                    close: c.close,
                    volume: c.volume,
                };

                if (prev.length === 0) return [item];
                const last = prev[prev.length - 1];

                // Check if fits inside current candle timestamp bucket boundary
                if (c.timestamp === last.timestamp) {
                    const copy = [...prev];
                    copy[copy.length - 1] = item;
                    return copy;
                } else if (new Date(c.timestamp) > new Date(last.timestamp)) {
                    // Append new candle bucket
                    return [...prev, item];
                }
                return prev;
            });
        });

        return () => {
            isSubscribed = false;
            marketClient.unsubscribe([targetKey]);
            unsubscribeTick();
            unsubscribeCandle();
        };
    }, [instrumentId, symbol, exchange, timeframe]);

    // Load existing drawings
    useEffect(() => {
        if (!layoutId) return;
        async function fetchDrawings() {
            try {
                const response = await authClient.get("/workspace/drawings", {
                    params: { layout_id: layoutId, symbol, exchange },
                });
                setDrawings(
                    response.data.map((d: any) => ({
                        id: d.id,
                        type: d.drawing_type,
                        points: d.element_data.points,
                        color: d.element_data.color,
                        thickness: d.element_data.thickness || 2,
                        text: d.element_data.text,
                    }))
                );
            } catch {
                logger.error("Failed to load drawings.");
            }
        }
        fetchDrawings();
    }, [layoutId, symbol, exchange]);

    // Redraw canvas loop on state changes
    useEffect(() => {
        renderChart();
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [candles, drawings, hoverCrosshair, startIndex, endIndex, activeDrawing, overlays, sharedCrosshair]);

    const mapIndexToX = (index: number, width: number) => {
        const totalVisible = Math.max(1, endIndex - startIndex);
        const step = width / totalVisible;
        return (index - startIndex) * step + step / 2;
    };

    const mapXToIndex = (x: number, width: number) => {
        const totalVisible = Math.max(1, endIndex - startIndex);
        const step = width / totalVisible;
        return Math.floor(x / step) + startIndex;
    };

    const getPriceRange = (visibleCandles: Candle[]) => {
        let minPrice = Infinity;
        let maxPrice = -Infinity;
        visibleCandles.forEach((c) => {
            minPrice = Math.min(minPrice, c.low);
            maxPrice = Math.max(maxPrice, c.high);
        });

        // Add 10% margins to top and bottom
        const delta = maxPrice - minPrice;
        const margin = delta * 0.1 || 1.0;
        return { min: Math.max(0.01, minPrice - margin), max: maxPrice + margin };
    };

    const mapPriceToY = (price: number, yRange: { min: number; max: number }, height: number) => {
        const scale = height / (yRange.max - yRange.min);
        return height - (price - yRange.min) * scale;
    };

    const mapYToPrice = (y: number, yRange: { min: number; max: number }, height: number) => {
        const scale = (yRange.max - yRange.min) / height;
        return yRange.max - y * scale;
    };

    // Main Canvas Rendering Engine
    const renderChart = () => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        // Handle high DPI retina screens
        const dpr = typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1;
        const width = canvas.clientWidth;
        const height = canvas.clientHeight;

        if (canvas.width !== width * dpr || canvas.height !== height * dpr) {
            canvas.width = width * dpr;
            canvas.height = height * dpr;
            ctx.scale(dpr, dpr);
        }

        // Clear frame
        ctx.clearRect(0, 0, width, height);

        // Dotted Grid backdrop
        ctx.save();
        ctx.strokeStyle = "#e2e8f015"; // Very light grey grid lines for sleek dark mode
        ctx.lineWidth = 1;
        ctx.setLineDash([2, 5]);

        // Draw horizontal grid lines
        for (let i = 1; i < 6; i++) {
            const y = (height / 6) * i;
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.stroke();
        }
        // Draw vertical grid lines
        for (let i = 1; i < 8; i++) {
            const x = (width / 8) * i;
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, height);
            ctx.stroke();
        }
        ctx.restore();

        if (candles.length === 0) {
            ctx.fillStyle = "#888888";
            ctx.font = "12px sans-serif";
            ctx.fillText("Loading market feed telemetry...", width / 2 - 80, height / 2);
            return;
        }

        // Identify visible slice bounds
        const visibleCandles = candles.slice(startIndex, endIndex);
        if (visibleCandles.length === 0) return;

        const yRange = getPriceRange(visibleCandles);
        const visibleWidth = width - 60; // 60px margin on right for price axis labels
        const chartHeight = height - 30; // 30px margin on bottom for timeline dates

        // 1. Draw Option level lines (if enabled)
        if (overlays.includes("options")) {
            const activeClose = candles[candles.length - 1]?.close || 100;
            const levels = calculateOptionLevels(activeClose);
            levels.forEach((l) => {
                const y = mapPriceToY(l.price, yRange, chartHeight);
                if (y >= 0 && y <= chartHeight) {
                    ctx.save();
                    ctx.strokeStyle = l.type === "call_wall" ? "#ef444425" : l.type === "put_wall" ? "#3b82f625" : "#eab30825";
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(0, y);
                    ctx.lineTo(visibleWidth, y);
                    ctx.stroke();

                    ctx.fillStyle = l.type === "call_wall" ? "#ef444490" : l.type === "put_wall" ? "#3b82f690" : "#eab30890";
                    ctx.font = "8px sans-serif";
                    ctx.fillText(` ${l.type.toUpperCase()} strike ${l.price}`, 5, y - 3);
                    ctx.restore();
                }
            });
        }

        // 2. Draw Moving Averages
        if (overlays.includes("ema20") || overlays.includes("ema")) {
            const emaPoints = calculateEMA(candles, 20);
            drawTrendLineOverlay(ctx, emaPoints, yRange, chartHeight, visibleWidth, "#f59e0b");
        }
        if (overlays.includes("sma50") || overlays.includes("sma_slow")) {
            const smaPoints = calculateSMA(candles, 50);
            drawTrendLineOverlay(ctx, smaPoints, yRange, chartHeight, visibleWidth, "#8b5cf6");
        }
        if (overlays.includes("sma_fast")) {
            const smaPoints = calculateSMA(candles, 14);
            drawTrendLineOverlay(ctx, smaPoints, yRange, chartHeight, visibleWidth, "#6366f1");
        }
        if (overlays.includes("wma")) {
            const wmaPoints = calculateWMA(candles, 20);
            drawTrendLineOverlay(ctx, wmaPoints, yRange, chartHeight, visibleWidth, "#10b981");
        }
        if (overlays.includes("hma")) {
            const hmaPoints = calculateHMA(candles, 20);
            drawTrendLineOverlay(ctx, hmaPoints, yRange, chartHeight, visibleWidth, "#ec4899");
        }

        // 2b. Draw Bands & Closures
        if (overlays.includes("bollinger") || overlays.includes("bb")) {
            const bands = calculateBollingerBands(candles, 20, 2);
            ctx.save();
            ctx.fillStyle = "rgba(99, 102, 241, 0.05)";
            ctx.beginPath();
            let started = false;
            bands.forEach((b) => {
                if (b.index >= startIndex && b.index < endIndex) {
                    const x = mapIndexToX(b.index, visibleWidth);
                    const y = mapPriceToY(b.upper, yRange, chartHeight);
                    if (!started) {
                        ctx.moveTo(x, y);
                        started = true;
                    } else {
                        ctx.lineTo(x, y);
                    }
                }
            });
            const visibleBands = bands.filter((b) => b.index >= startIndex && b.index < endIndex);
            for (let i = visibleBands.length - 1; i >= 0; i--) {
                const b = visibleBands[i];
                const x = mapIndexToX(b.index, visibleWidth);
                const y = mapPriceToY(b.lower, yRange, chartHeight);
                ctx.lineTo(x, y);
            }
            ctx.closePath();
            ctx.fill();

            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.upper })), yRange, chartHeight, visibleWidth, "rgba(99, 102, 241, 0.5)");
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.middle })), yRange, chartHeight, visibleWidth, "rgba(99, 102, 241, 0.25)");
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.lower })), yRange, chartHeight, visibleWidth, "rgba(99, 102, 241, 0.5)");
            ctx.restore();
        }

        if (overlays.includes("donchian") || overlays.includes("dc")) {
            const bands = calculateDonchianChannels(candles, 20);
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.upper })), yRange, chartHeight, visibleWidth, "rgba(14, 165, 233, 0.4)");
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.middle })), yRange, chartHeight, visibleWidth, "rgba(14, 165, 233, 0.2)");
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.lower })), yRange, chartHeight, visibleWidth, "rgba(14, 165, 233, 0.4)");
        }

        if (overlays.includes("keltner") || overlays.includes("kc")) {
            const bands = calculateKeltnerChannels(candles, 20, 2);
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.upper })), yRange, chartHeight, visibleWidth, "rgba(244, 63, 94, 0.4)");
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.middle })), yRange, chartHeight, visibleWidth, "rgba(244, 63, 94, 0.2)");
            drawTrendLineOverlay(ctx, bands.map(b => ({ index: b.index, value: b.lower })), yRange, chartHeight, visibleWidth, "rgba(244, 63, 94, 0.4)");
        }

        if (overlays.includes("supertrend")) {
            const supertrendPoints = calculateSuperTrend(candles, 10, 3);
            supertrendPoints.forEach((p, idx) => {
                if (p.index >= startIndex && p.index < endIndex && idx > 0) {
                    const prev = supertrendPoints[idx - 1];
                    if (prev && prev.index >= startIndex) {
                        ctx.save();
                        ctx.strokeStyle = p.trend === 1 ? "rgba(16, 185, 129, 0.85)" : "rgba(239, 68, 68, 0.85)";
                        ctx.lineWidth = 2;
                        ctx.beginPath();
                        ctx.moveTo(mapIndexToX(prev.index, visibleWidth), mapPriceToY(prev.value, yRange, chartHeight));
                        ctx.lineTo(mapIndexToX(p.index, visibleWidth), mapPriceToY(p.value, yRange, chartHeight));
                        ctx.stroke();
                        ctx.restore();
                    }
                }
            });
        }

        if (overlays.includes("psar")) {
            const psarPoints = calculatePSAR(candles);
            psarPoints.forEach((p) => {
                if (p.index >= startIndex && p.index < endIndex) {
                    const x = mapIndexToX(p.index, visibleWidth);
                    const y = mapPriceToY(p.value, yRange, chartHeight);
                    ctx.save();
                    ctx.fillStyle = "#eab308";
                    ctx.beginPath();
                    ctx.arc(x, y, 1.8, 0, Math.PI * 2);
                    ctx.fill();
                    ctx.restore();
                }
            });
        }

        // Draw Technical Pattern Overlays
        drawPatternOverlays(
            ctx,
            detectedPatterns,
            (idx) => mapIndexToX(idx, visibleWidth),
            (prc) => mapPriceToY(prc, yRange, chartHeight),
            startIndex,
            endIndex
        );

        // 3. Draw Candles & Volume
        const totalVisible = Math.max(1, endIndex - startIndex);
        const candleWidth = (visibleWidth / totalVisible) * 0.75;
        const bodyMargin = (visibleWidth / totalVisible) * 0.125;

        visibleCandles.forEach((c, idx) => {
            const absoluteIdx = startIndex + idx;
            const x = mapIndexToX(absoluteIdx, visibleWidth);
            const openY = mapPriceToY(c.open, yRange, chartHeight);
            const closeY = mapPriceToY(c.close, yRange, chartHeight);
            const highY = mapPriceToY(c.high, yRange, chartHeight);
            const lowY = mapPriceToY(c.low, yRange, chartHeight);

            const isBullish = c.close >= c.open;
            const color = isBullish ? "#10b981" : "#ef4444";

            // Draw wicks
            ctx.strokeStyle = color;
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.moveTo(x, highY);
            ctx.lineTo(x, lowY);
            ctx.stroke();

            // Draw body
            ctx.fillStyle = color;
            const bodyH = Math.max(1.5, Math.abs(closeY - openY));
            ctx.fillRect(x - candleWidth / 2, Math.min(openY, closeY), candleWidth, bodyH);

            // Volume bar at bottom (15% height bounds)
            const volMax = Math.max(...visibleCandles.map((vc) => vc.volume), 1);
            const volH = (c.volume / volMax) * (chartHeight * 0.15);
            ctx.fillStyle = isBullish ? "#10b98125" : "#ef444425";
            ctx.fillRect(x - candleWidth / 2, chartHeight - volH, candleWidth, volH);
        });

        // 5. Draw Support & Resistance levels
        if (overlays.includes("sr")) {
            const pivots = calculatePivots(candles);

            pivots.resistanceUrl.forEach((res) => {
                const y = mapPriceToY(res, yRange, chartHeight);
                ctx.save();
                ctx.strokeStyle = "#f43f5e50";
                ctx.setLineDash([4, 4]);
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(visibleWidth, y);
                ctx.stroke();
                ctx.restore();
            });

            pivots.supportUrl.forEach((sup) => {
                const y = mapPriceToY(sup, yRange, chartHeight);
                ctx.save();
                ctx.strokeStyle = "#10b98150";
                ctx.setLineDash([4, 4]);
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(visibleWidth, y);
                ctx.stroke();
                ctx.restore();
            });
        }

        // 6. Draw AI Action Insight Markers
        if (overlays.includes("ai")) {
            const aiMarkers = calculateAIInsights(candles);
            aiMarkers.forEach((mark) => {
                if (mark.index >= startIndex && mark.index < endIndex) {
                    const x = mapIndexToX(mark.index, visibleWidth);
                    const c = candles[mark.index];
                    const y = mark.type === "buy"
                        ? mapPriceToY(c.low, yRange, chartHeight) + 15
                        : mapPriceToY(c.high, yRange, chartHeight) - 15;

                    ctx.save();
                    ctx.beginPath();
                    ctx.arc(x, y, 5, 0, Math.PI * 2);
                    ctx.fillStyle = mark.type === "buy" ? "#10b981" : "#ef4444";
                    ctx.fill();

                    // Outer glowing shadow ring
                    ctx.strokeStyle = "#ffffff";
                    ctx.lineWidth = 1;
                    ctx.stroke();
                    ctx.restore();
                }
            });
        }

        // 7. Draw Saved User Drawings
        drawings.forEach((draw) => {
            const coords = draw.points.map((p) => ({
                x: mapIndexToX(p.index, visibleWidth),
                y: mapPriceToY(p.price, yRange, chartHeight),
            }));
            drawElement(ctx, draw, coords, false);
        });

        // 8. Draw Active Tracing shape
        if (activeDrawing) {
            const coords = activeDrawing.points.map((p) => ({
                x: mapIndexToX(p.index, visibleWidth),
                y: mapPriceToY(p.price, yRange, chartHeight),
            }));
            drawElement(ctx, activeDrawing, coords, true);
        }

        // 9. Draw Axis Bars & Labels
        ctx.fillStyle = "#0f172a"; // Dark panel background
        ctx.fillRect(visibleWidth, 0, width - visibleWidth, chartHeight);
        ctx.fillRect(0, chartHeight, width, height - chartHeight);

        // Vertical Y price ticks
        ctx.fillStyle = "#64748b";
        ctx.font = "9px sans-serif";
        ctx.textAlign = "left";
        for (let i = 0; i < 6; i++) {
            const y = (chartHeight / 6) * i + 10;
            const priceVal = mapYToPrice(y, yRange, chartHeight);
            ctx.fillText(priceVal.toFixed(1), visibleWidth + 5, y + 3);
        }

        // Horizontal timeline ticks
        const dateInterval = Math.max(1, Math.floor(visibleCandles.length / 5));
        visibleCandles.forEach((c, idx) => {
            if (idx % dateInterval === 0) {
                const absoluteIdx = startIndex + idx;
                const x = mapIndexToX(absoluteIdx, visibleWidth);
                const dateStr = new Date(c.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
                ctx.fillText(dateStr, x - 15, chartHeight + 15);
            }
        });

        // 10. Check shared/synchronized Crosshair or local Hover Cursor
        let activeCrosshair = hoverCrosshair;
        if (syncCrosshair && sharedCrosshair && !hoverCrosshair) {
            // Compute synchronized crosshair coordinates in this panel viewport
            if (sharedCrosshair.timeIndex >= startIndex && sharedCrosshair.timeIndex < endIndex) {
                activeCrosshair = {
                    x: mapIndexToX(sharedCrosshair.timeIndex, visibleWidth),
                    y: sharedCrosshair.price ? mapPriceToY(sharedCrosshair.price, yRange, chartHeight) : chartHeight / 2
                };
            }
        }

        if (activeCrosshair && activeCrosshair.x >= 0 && activeCrosshair.x <= visibleWidth) {
            ctx.save();
            ctx.strokeStyle = "#64748b70";
            ctx.lineWidth = 1;
            ctx.setLineDash([4, 4]);

            // Vertical crosshair intersection line
            ctx.beginPath();
            ctx.moveTo(activeCrosshair.x, 0);
            ctx.lineTo(activeCrosshair.x, chartHeight);
            ctx.stroke();

            // Horizontal crosshair intersection line
            ctx.beginPath();
            ctx.moveTo(0, activeCrosshair.y);
            ctx.lineTo(visibleWidth, activeCrosshair.y);
            ctx.stroke();

            // Price Tag indicator block on Y axis
            const crossPrice = mapYToPrice(activeCrosshair.y, yRange, chartHeight);
            ctx.fillStyle = "#8b5cf6";
            ctx.fillRect(visibleWidth, activeCrosshair.y - 8, width - visibleWidth, 16);
            ctx.fillStyle = "#ffffff";
            ctx.font = "9px sans-serif";
            ctx.fillText(crossPrice.toFixed(2), visibleWidth + 5, activeCrosshair.y + 3);

            // Date Tag indicator block on X axis
            const crossIndex = mapXToIndex(activeCrosshair.x, visibleWidth);
            const crossCandle = candles[crossIndex];
            if (crossCandle) {
                const dateStr = new Date(crossCandle.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
                ctx.fillStyle = "#475569";
                ctx.fillRect(activeCrosshair.x - 30, chartHeight, 60, 18);
                ctx.fillStyle = "#ffffff";
                ctx.font = "9px sans-serif";
                ctx.textAlign = "center";
                ctx.fillText(dateStr, activeCrosshair.x, chartHeight + 11);
            }
            ctx.restore();
        }
    };

    const drawTrendLineOverlay = (
        ctx: CanvasRenderingContext2D,
        points: { index: number; value: number }[],
        yRange: { min: number; max: number },
        chartHeight: number,
        visibleWidth: number,
        color: string
    ) => {
        ctx.save();
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        let started = false;

        points.forEach((p) => {
            if (p.index >= startIndex && p.index < endIndex) {
                const x = mapIndexToX(p.index, visibleWidth);
                const y = mapPriceToY(p.value, yRange, chartHeight);
                if (!started) {
                    ctx.moveTo(x, y);
                    started = true;
                } else {
                    ctx.lineTo(x, y);
                }
            }
        });

        ctx.stroke();
        ctx.restore();
    };

    // Mouse Interaction Handles
    const handleMouseDown = (e: React.MouseEvent) => {
        if (candles.length === 0) return;
        const canvas = canvasRef.current;
        if (!canvas) return;

        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const visibleWidth = canvas.clientWidth - 60;

        if (x > visibleWidth) return;

        // Check drawing trigger
        if (drawingTool !== "select") {
            const idx = mapXToIndex(x, visibleWidth);
            let price = mapYToPrice(y, getPriceRange(candles.slice(startIndex, endIndex)), canvas.clientHeight - 30);

            // Snapping magnet coordinates logic
            if (magnetMode && candles[idx]) {
                const range = getPriceRange(candles.slice(startIndex, endIndex)).max - getPriceRange(candles.slice(startIndex, endIndex)).min;
                price = getMagnetSnapPrice(price, candles[idx], range);
            }

            const point: DrawingPoint = { index: idx, price };

            const newDrawing: DrawingItem = {
                id: Math.random().toString(),
                type: drawingTool,
                points: [point, point],
                color: "#8b5cf6", // Default violet color
                thickness: 2,
            };

            setActiveDrawing(newDrawing);
        } else {
            // Panning active
            isPanning.current = true;
            panStart.current = { x: e.clientX, indexOffset: startIndex };
        }
    };

    const handleMouseMove = (e: React.MouseEvent) => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const visibleWidth = canvas.clientWidth - 60;

        if (x < 0 || x > visibleWidth || y < 0 || y > canvas.clientHeight - 30) {
            setHoverCrosshair(null);
            if (syncCrosshair) updateSharedCrosshair(null);
            return;
        }

        setHoverCrosshair({ x, y });

        // Propagate crosshair info to workspace store if synchronizing enabled
        if (syncCrosshair) {
            const totalIdx = mapXToIndex(x, visibleWidth);
            const yRange = getPriceRange(candles.slice(startIndex, endIndex));
            const priceVal = mapYToPrice(y, yRange, canvas.clientHeight - 30);
            const candleMatch = candles[totalIdx];

            updateSharedCrosshair({
                timeIndex: totalIdx,
                price: priceVal,
                timestamp: candleMatch ? candleMatch.timestamp : null
            });
        }

        if (activeDrawing) {
            // Update intermediate second target point coordinates
            const idx = mapXToIndex(x, visibleWidth);
            let price = mapYToPrice(y, getPriceRange(candles.slice(startIndex, endIndex)), canvas.clientHeight - 30);

            if (magnetMode && candles[idx]) {
                const range = getPriceRange(candles.slice(startIndex, endIndex)).max - getPriceRange(candles.slice(startIndex, endIndex)).min;
                price = getMagnetSnapPrice(price, candles[idx], range);
            }

            setActiveDrawing((prev) => {
                if (!prev) return null;
                return {
                    ...prev,
                    points: [prev.points[0], { index: idx, price }],
                };
            });
        } else if (isPanning.current) {
            // Drag horizontal scale updates
            const deltaX = e.clientX - panStart.current.x;
            const count = endIndex - startIndex;
            const totalWidth = visibleWidth;
            const indexDelta = Math.round((deltaX / totalWidth) * count);

            let newStart = panStart.current.indexOffset - indexDelta;
            newStart = Math.max(0, Math.min(candles.length - count, newStart));

            setStartIndex(newStart);
            setEndIndex(newStart + count);
        }
    };

    const handleMouseUp = async (e: React.MouseEvent) => {
        isPanning.current = false;

        if (activeDrawing) {
            const finishedDrawing = { ...activeDrawing };

            // Triggers text comments popup for text element
            if (finishedDrawing.type === "text") {
                const textVal = prompt("Enter text annotation for location:");
                if (textVal) {
                    finishedDrawing.text = textVal;
                } else {
                    setActiveDrawing(null);
                    return;
                }
            }

            // Add to local state list
            setDrawings((prev) => [...prev, finishedDrawing]);
            setActiveDrawing(null);
            setDrawingTool("select"); // Reset to select cursor

            // Persist to backend database layout drawings list
            if (layoutId) {
                try {
                    await authClient.post("/workspace/drawings", {
                        workspace_layout_id: layoutId,
                        symbol: symbol,
                        exchange: exchange,
                        drawing_type: finishedDrawing.type,
                        element_data: {
                            points: finishedDrawing.points,
                            color: finishedDrawing.color,
                            thickness: finishedDrawing.thickness,
                            text: finishedDrawing.text,
                        },
                    });
                } catch {
                    logger.error("Failed to commit drawing metadata.");
                }
            }
        }
    };

    const handleWheel = (e: React.WheelEvent) => {
        e.preventDefault();
        if (candles.length === 0) return;

        // Mouse zoom scaling
        const factor = e.deltaY > 0 ? 1.05 : 0.95;
        const currentCount = endIndex - startIndex;
        const nextCount = Math.max(10, Math.min(candles.length, Math.round(currentCount * factor)));

        const diff = nextCount - currentCount;
        // Distribute delta equally to both left and right directions
        let newStart = startIndex - Math.floor(diff / 2);
        let newEnd = endIndex + Math.ceil(diff / 2);

        if (newStart < 0) {
            newEnd = Math.min(candles.length, newEnd - newStart);
            newStart = 0;
        }
        if (newEnd > candles.length) {
            newStart = Math.max(0, newStart - (newEnd - candles.length));
            newEnd = candles.length;
        }

        setStartIndex(newStart);
        setEndIndex(newEnd);
    };

    const handleMouseLeave = () => {
        setHoverCrosshair(null);
        if (syncCrosshair) updateSharedCrosshair(null);
        isPanning.current = false;
    };

    const clearAllDrawings = async () => {
        setDrawings([]);
        toast.success("Drawings cleared locally.");
    };

    return (
        <div ref={containerRef} className="relative w-full h-full bg-slate-950 flex flex-col select-none">
            {/* HUD Info panel overlay */}
            <div className="absolute top-2 left-3 z-10 flex items-center gap-1.5 bg-slate-900/80 backdrop-blur-xs px-2.5 py-1.5 rounded-lg border border-slate-800 text-[10px] text-slate-350">
                <span className="font-bold text-white text-xs">{symbol}</span>
                <span className="bg-slate-800 text-slate-400 px-1 rounded-sm">{timeframe}</span>
                <span className="text-slate-500">Vol:</span>
                <span className="text-slate-200">
                    {candles[candles.length - 1]?.volume.toLocaleString() || 0}
                </span>
                <button
                    onClick={clearAllDrawings}
                    className="ml-2 px-1.5 py-0.5 bg-rose-950/20 text-rose-400 rounded-md hover:bg-rose-500 hover:text-white transition-colors"
                >
                    Clear Grid
                </button>
            </div>

            <canvas
                ref={canvasRef}
                className="w-full flex-1 cursor-crosshair bg-slate-950"
                onMouseDown={handleMouseDown}
                onMouseMove={handleMouseMove}
                onMouseUp={handleMouseUp}
                onMouseLeave={handleMouseLeave}
                onWheel={handleWheel}
            />
        </div>
    );
}

const logger = {
    error: (...args: any[]) => console.error("[Chart] Error:", ...args)
};
