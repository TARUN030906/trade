"use client";

import React, { useState, useEffect } from "react";
import { Sparkles, Brain, Cpu, RefreshCw, Layers } from "lucide-react";
import { PredictionDashboard } from "@/components/ml/PredictionDashboard";
import { ForecastViewer } from "@/components/ml/ForecastViewer";
import { FeatureExplorer } from "@/components/ml/FeatureExplorer";
import { ModelComparison } from "@/components/ml/ModelComparison";
import { ExplainabilityViewer } from "@/components/ml/ExplainabilityViewer";
import { InferenceHistory } from "@/components/ml/InferenceHistory";

const MOCK_WORKSPACE_ID = "2b30193e-83b3-c392-1192-9cad0e1f2031";

export default function MLPlatformPage() {
    const [prediction, setPrediction] = useState<any>(null);
    const [features, setFeatures] = useState<any[]>([]);
    const [history, setHistory] = useState<any[]>([]);

    const [symbol, setSymbol] = useState("AAPL");
    const [modelType, setModelType] = useState("XGBoost Classifier");
    const [horizon, setHorizon] = useState("1d");

    const [loading, setLoading] = useState(false);

    // Fetch Features Store Catalog
    const fetchFeatures = async () => {
        try {
            const res = await fetch(`/api/ml/features?symbol=${symbol}`);
            if (res.ok) {
                const data = await res.json();
                setFeatures(data);
            }
        } catch (e) {
            console.warn("Rest features fetch failed. Loading mock catalog fallback.", e);
            setFeatures([
                { name: "RSI_14", symbol: symbol, category: "momentum", formula_definition: "RSI(close, 14)", feature_version: "1.0" },
                { name: "Log_Returns_5D", symbol: symbol, category: "returns", formula_definition: "LogReturns(close, 5)", feature_version: "1.0" },
                { name: "Volatility_10D", symbol: symbol, category: "volatility", formula_definition: "Stdev(returns, 10)", feature_version: "1.0" },
                { name: "Global_Interest_Rate", symbol: symbol, category: "macro", formula_definition: "Broadcast(RBI_Repo)", feature_version: "1.0" },
                { name: "Sentiment_Weighted", symbol: symbol, category: "sentiment", formula_definition: "Vader(financial_news)", feature_version: "1.1" }
            ]);
        }
    };

    useEffect(() => {
        fetchFeatures();
    }, [symbol]);

    // Handle Predict Evaluation POST
    const handleEvaluate = async () => {
        setLoading(true);
        try {
            // Simulate historical prices
            const closePrices = Array.from({ length: 30 }, (_, i) => 140.0 + Math.sin(i * 0.3) * 5.0 + Math.random() * 2.0);
            const volumeHistory = Array.from({ length: 30 }, () => 10000.0 + Math.random() * 2000.0);

            const payload = {
                workspace_id: MOCK_WORKSPACE_ID,
                instrument_id: symbol,
                close_prices: closePrices,
                volume_history: volumeHistory,
                news_sentiment: 0.25,
                macro_indicators: { interest_rate: 6.5, inflation_rate: 5.1 },
                model_type: modelType,
                model_version: "v2.1",
                prediction_horizon: horizon,
                feature_set_version: "v1.0"
            };

            const res = await fetch("/api/ml/predictions/evaluate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            if (res.ok) {
                const snap = await res.json();
                setPrediction(snap);
                setHistory(prev => [snap, ...prev]);
            }
        } catch (e) {
            console.warn("Predictions evaluate failed. Splicing offline simulation fallback.", e);
            const mockSnap = {
                id: crypto.randomUUID(),
                model_id: modelType.toLowerCase().replace(" ", "_"),
                model_version: "v2.1",
                workspace_id: MOCK_WORKSPACE_ID,
                instrument_id: symbol,
                prediction_timestamp: new Date().toISOString(),
                prediction_horizon: horizon,
                feature_set_version: "v1.0",
                prediction_value: modelType.includes("Classifier") ? 1.0 : 0.0182,
                probability: modelType.includes("Classifier") ? 0.725 : null,
                confidence_score: 0.88,
                prediction_interval_lower: modelType.includes("Classifier") ? null : 144.15,
                prediction_interval_upper: modelType.includes("Classifier") ? null : 148.95,
                top_contributing_features: [
                    { feature: "RSI_14", importance: 0.405, influence: "positive" },
                    { feature: "Sentiment_Weighted", importance: 0.218, influence: "positive" },
                    { feature: "Log_Returns_5D", importance: 0.125, influence: "negative" }
                ],
                explainability_metadata: {},
                data_quality_score: 0.98,
                expires_at: new Date(Date.now() + 86400000).toISOString()
            };
            setPrediction(mockSnap);
            setHistory(prev => [mockSnap, ...prev]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 p-6 text-zinc-100 font-sans selection:bg-purple-500/30 selection:text-purple-300">
            {/* Header */}
            <header className="flex flex-col gap-4 border-b border-zinc-900 pb-6 sm:flex-row sm:items-center sm:justify-between">
                <div>
                    <div className="flex items-center gap-2">
                        <Brain className="h-5 w-5 text-purple-400 animate-pulse" />
                        <h1 className="text-xl font-bold tracking-tight text-zinc-100">Machine Learning Analytics & Prediction</h1>
                    </div>
                    <p className="text-xs text-zinc-500 mt-1">
                        Analyze time-series price directions, compute local SHAP feature contributions, and register metadata features.
                    </p>
                </div>
            </header>

            {/* Main Grid Layout Panels */}
            <main className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-3">
                {/* Left Col - Configure & Triggers & Features Store */}
                <div className="lg:col-span-1 space-y-6">
                    {/* Inference Control Form */}
                    <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
                        <h3 className="text-xs font-bold text-zinc-400 uppercase tracking-widest flex items-center gap-2">
                            <Layers className="h-4 w-4 text-purple-400" />
                            <span>Inference Engine Inputs</span>
                        </h3>

                        <div className="mt-6 space-y-4">
                            <div>
                                <label className="text-[10px] text-zinc-500 uppercase font-semibold">Instrument Symbol</label>
                                <select
                                    value={symbol}
                                    onChange={(e) => setSymbol(e.target.value)}
                                    className="w-full bg-zinc-900 border border-zinc-800 rounded-xl px-3 py-2 text-xs text-zinc-300 focus:outline-none focus:border-purple-500/50 mt-1.5"
                                >
                                    <option value="AAPL">Apple (AAPL)</option>
                                    <option value="MSFT">Microsoft (MSFT)</option>
                                    <option value="TSLA">Tesla (TSLA)</option>
                                    <option value="NIFTY">Nifty Index (NIFTY)</option>
                                </select>
                            </div>

                            <div>
                                <label className="text-[10px] text-zinc-500 uppercase font-semibold">Model Config Type</label>
                                <select
                                    value={modelType}
                                    onChange={(e) => setModelType(e.target.value)}
                                    className="w-full bg-zinc-900 border border-zinc-800 rounded-xl px-3 py-2 text-xs text-zinc-300 focus:outline-none focus:border-purple-500/50 mt-1.5"
                                >
                                    <option value="XGBoost Classifier">XGBoost Classifier (Directional)</option>
                                    <option value="Ridge Regressor">Ridge Regressor (Forecaster)</option>
                                </select>
                            </div>

                            <div>
                                <label className="text-[10px] text-zinc-500 uppercase font-semibold">Prediction Horizon</label>
                                <select
                                    value={horizon}
                                    onChange={(e) => setHorizon(e.target.value)}
                                    className="w-full bg-zinc-900 border border-zinc-800 rounded-xl px-3 py-2 text-xs text-zinc-300 focus:outline-none focus:border-purple-500/50 mt-1.5"
                                >
                                    <option value="1d">1 Day (1d)</option>
                                    <option value="5m">5 Minutes (5m)</option>
                                    <option value="1h">1 Hour (1h)</option>
                                </select>
                            </div>

                            <button
                                onClick={handleEvaluate}
                                disabled={loading}
                                className="w-full h-10 mt-2 bg-purple-500 hover:bg-purple-600 active:bg-purple-700 disabled:opacity-50 text-zinc-950 font-bold text-xs rounded-xl flex items-center justify-center gap-2 transition-all"
                            >
                                {loading ? (
                                    <>
                                        <RefreshCw className="h-4 w-4 animate-spin" />
                                        <span>Processing Inferences...</span>
                                    </>
                                ) : (
                                    <>
                                        <Cpu className="h-4 w-4" />
                                        <span>Run Model Inferences</span>
                                    </>
                                )}
                            </button>
                        </div>
                    </div>

                    <FeatureExplorer features={features} onRefresh={fetchFeatures} />
                </div>

                {/* Center / Right Cols - Outputs & History */}
                <div className="lg:col-span-2 space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <PredictionDashboard prediction={prediction} loading={loading} />
                        <ForecastViewer prediction={prediction} />
                    </div>

                    <ExplainabilityViewer prediction={prediction} />

                    <ModelComparison />

                    <InferenceHistory history={history} onSelect={setPrediction} />
                </div>
            </main>
        </div>
    );
}
