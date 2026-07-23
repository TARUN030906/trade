"use client";

import React from "react";
import { TrendingUp, Landmark, BarChart2 } from "lucide-react";

interface ForecastViewerProps {
    prediction: any;
}

export function ForecastViewer({ prediction }: ForecastViewerProps) {
    if (!prediction) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-500 text-center text-xs flex items-center justify-center h-48">
                Run prediction to compile visualization forecast timeline.
            </div>
        );
    }

    // Draw simulated forecasting curve points
    const currentPriceVal = 145.0;
    const changePct = prediction.prediction_value ?? 0.015;
    const isUp = changePct >= 0;

    const stepCount = 5;
    const points = [];

    // Starting point (historical index)
    points.push({ x: 10, y: 110, price: currentPriceVal });

    let accumulated = currentPriceVal;
    for (let i = 1; i <= stepCount; i++) {
        const stepDiff = (changePct / stepCount) * i;
        const priceVal = currentPriceVal * (1.0 + stepDiff);

        // SVG view calculations: X from 10 to 190, Y from 110 to 30 based on direction
        const x = 10 + (180 / stepCount) * i;
        const yVal = isUp ? (110 - (70 / stepCount) * i) : (110 + (70 / stepCount) * i);
        points.push({ x, y: yVal, price: priceVal });
    }

    // SVG dimensions
    const width = 200;
    const height = 140;

    // Render Path string
    const pathStr = points.map((p, idx) => `${idx === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ");

    // Interval fill polygon coordinates: from top upper bound to low lower bound
    const upperY = points[stepCount].y - 15;
    const lowerY = points[stepCount].y + 15;
    const polygonPoints = `
    ${points[0].x},${points[0].y}
    ${points[stepCount].x},${upperY}
    ${points[stepCount].x},${lowerY}
  `;

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-cyan-400 uppercase tracking-widest flex items-center gap-2">
                <BarChart2 className="h-4 w-4" />
                <span>Price Prediction Interval Forecast</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Interval limits: [{(prediction.prediction_interval_lower ?? (currentPriceVal * 0.98)).toFixed(2)} to {(prediction.prediction_interval_upper ?? (currentPriceVal * 1.02)).toFixed(2)}]
            </p>

            {/* SVG Canvas */}
            <div className="mt-6 flex justify-center bg-zinc-900/10 p-2 rounded-xl border border-zinc-900 border-dashed">
                <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-36">
                    {/* Background grid guides */}
                    <line x1="10" y1="30" x2="190" y2="30" stroke="#1f2937" strokeWidth="0.5" strokeDasharray="3" />
                    <line x1="10" y1="70" x2="190" y2="70" stroke="#1f2937" strokeWidth="0.5" strokeDasharray="3" />
                    <line x1="10" y1="110" x2="190" y2="110" stroke="#1f2937" strokeWidth="0.5" strokeDasharray="3" />

                    {/* Standard Deviation Horizon Fan */}
                    <polygon
                        points={polygonPoints}
                        fill={isUp ? "rgba(16, 185, 129, 0.05)" : "rgba(239, 68, 68, 0.05)"}
                        stroke={isUp ? "rgba(16, 185, 129, 0.15)" : "rgba(239, 68, 68, 0.15)"}
                        strokeWidth="0.5"
                        strokeDasharray="2"
                    />

                    {/* Main Forecast Line */}
                    <path
                        d={pathStr}
                        fill="none"
                        stroke={isUp ? "#10b981" : "#ef4444"}
                        strokeWidth="1.5"
                    />

                    {/* Highlight end nodes */}
                    <circle cx={points[stepCount].x} cy={points[stepCount].y} r="3.5" fill={isUp ? "#10b981" : "#ef4444"} />
                    <circle cx={points[0].x} cy={points[0].y} r="2.5" fill="#71717a" />
                </svg>
            </div>

            <div className="mt-4 flex justify-between text-[9px] text-zinc-500 font-mono">
                <span>Start (Val: ${currentPriceVal.toFixed(0)})</span>
                <span>Forecast Horizon ({prediction.prediction_horizon})</span>
            </div>
        </div>
    );
}
