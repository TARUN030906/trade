"use client";

import React, { useState, useEffect } from "react";
import { Hammer, Sparkles, RefreshCw } from "lucide-react";
import { PortfolioOptimizer } from "@/components/optimization/PortfolioOptimizer";
import { AllocationVisualizer } from "@/components/optimization/AllocationVisualizer";
import { EfficientFrontierViewer } from "@/components/optimization/EfficientFrontierViewer";
import { ConstraintEditor } from "@/components/optimization/ConstraintEditor";
import { RebalancingDashboard } from "@/components/optimization/RebalancingDashboard";
import { BenchmarkComparison } from "@/components/optimization/BenchmarkComparison";

const MOCK_WORKSPACE_ID = "2b30193e-83b3-c392-1192-9cad0e1f2031";
const MOCK_PORTFOLIO_ID = "5301828f-72fc-4b5b-80a5-f823a0c102a1";

export default function OptimizerPage() {
    const [proposal, setProposal] = useState<any>(null);
    const [constraint, setConstraint] = useState<any>(null);

    const [isOptimizing, setIsOptimizing] = useState(false);
    const [isProcessing, setIsProcessing] = useState(false);

    // Fetch initial Constraint settings
    const fetchConstraints = async () => {
        try {
            const res = await fetch(`/api/optimization/constraints?portfolio_id=${MOCK_PORTFOLIO_ID}`);
            if (res.ok) {
                const data = await res.json();
                setConstraint(data);
            }
        } catch (e) {
            console.warn("REST constraints fetch failed. Initializing client fallback.", e);
            setConstraint({
                id: crypto.randomUUID(),
                portfolio_id: MOCK_PORTFOLIO_ID,
                workspace_id: MOCK_WORKSPACE_ID,
                min_weight: 0.0,
                max_weight: 0.40,
                sector_limits: { Technology: 0.40, "Financial Services": 0.30 },
                asset_class_limits: { Equity: 0.80, Cash: 1.00 },
                leverage_limit: 1.2,
                max_turnover: 0.30,
                max_transaction_cost: 300.0,
                is_active: true
            });
        }
    };

    useEffect(() => {
        fetchConstraints();
    }, []);

    // Run Optimization Proposal
    const handleOptimize = async (config: any) => {
        setIsOptimizing(true);
        try {
            // Mock portfolio positions
            const payload = {
                portfolio_id: MOCK_PORTFOLIO_ID,
                workspace_id: MOCK_WORKSPACE_ID,
                cash: 120000.0,
                positions: [
                    { symbol: "AAPL", market_value: 35000.0, is_long: true, margin_required: 7000.0 },
                    { symbol: "MSFT", market_value: 48000.0, is_long: true, margin_required: 9600.0 },
                    { symbol: "TSLA", market_value: 20000.0, is_long: true, margin_required: 5000.0 },
                    { symbol: "NIFTY", market_value: 15000.0, is_long: false, margin_required: 4500.0 }
                ],
                portfolio_returns: [0.012, -0.005, 0.003, -0.015, 0.008, 0.024, -0.011, 0.005],
                symbol_returns: {
                    AAPL: [0.015, -0.008, 0.002, -0.020, 0.010, 0.025],
                    MSFT: [0.009, -0.003, 0.005, -0.012, 0.007, 0.020],
                    TSLA: [0.022, -0.015, -0.008, -0.035, 0.018, 0.045],
                    NIFTY: [-0.004, 0.008, 0.001, 0.012, -0.005, -0.010]
                },
                benchmark_returns: [0.008, -0.003, 0.001, -0.010, 0.005, 0.015],
                objective_function: config.objective_function,
                optimization_model: config.optimization_model,
                min_weight: config.min_weight,
                max_weight: config.max_weight,
                leverage_limit: config.leverage_limit,
                max_turnover: config.max_turnover,
                win_rate: config.win_rate,
                win_loss_ratio: config.win_loss_ratio
            };

            const res = await fetch("/api/optimization/proposals", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            if (res.ok) {
                const newProposal = await res.json();
                setProposal(newProposal);
            }
        } catch (e) {
            console.warn("Proposals endpoint failed. Triggering client simulation.", e);
            // Fallback proposal mockup
            const mockProp = {
                id: crypto.randomUUID(),
                portfolio_id: MOCK_PORTFOLIO_ID,
                workspace_id: MOCK_WORKSPACE_ID,
                objective_function: config.objective_function,
                optimization_model: config.optimization_model,
                constraints_applied: [
                    { rule: "min_weight", value: config.min_weight },
                    { rule: "max_weight", value: config.max_weight }
                ],
                current_allocation: { AAPL: 0.30, MSFT: 0.15, TSLA: 0.10, Cash: 0.45 },
                recommended_allocation: { AAPL: 0.25, MSFT: 0.35, TSLA: 0.20, Cash: 0.20 },
                suggested_trades: [
                    { symbol: "MSFT", side: "buy", qty: 85, target_weight: 0.35, estimated_value: 23800 },
                    { symbol: "TSLA", side: "buy", qty: 50, target_weight: 0.20, estimated_value: 10000 },
                    { symbol: "AAPL", side: "sell", qty: 25, target_weight: 0.25, estimated_value: 4300 }
                ],
                expected_return: 0.145,
                expected_volatility: 0.122,
                sharpe_ratio: 1.18,
                diversification_score: 0.85,
                tracking_error: 0.045,
                confidence_score: 0.91,
                status: "pending",
                created_at: new Date().toISOString()
            };
            setProposal(mockProp);
        } finally {
            setIsOptimizing(false);
        }
    };

    // Approve Proposal
    const handleApproveProposal = async (id: string) => {
        setIsProcessing(true);
        try {
            const res = await fetch(`/api/optimization/proposals/${id}/approve`, { method: "POST" });
            if (res.ok) {
                const approved = await res.json();
                setProposal(approved);
            }
        } catch (e) {
            console.warn("Approval endpoint failure. Triggering client-side status simulation.", e);
            setProposal((prev: any) => ({ ...prev, status: "approved" }));
        } finally {
            setIsProcessing(false);
        }
    };

    // Reject Proposal
    const handleRejectProposal = async (id: string) => {
        setIsProcessing(true);
        try {
            const res = await fetch(`/api/optimization/proposals/${id}/reject`, { method: "POST" });
            if (res.ok) {
                const rejected = await res.json();
                setProposal(rejected);
            }
        } catch (e) {
            console.warn("Rejection endpoint failure. Triggering client-side status simulation.", e);
            setProposal((prev: any) => ({ ...prev, status: "rejected" }));
        } finally {
            setIsProcessing(false);
        }
    };

    // Update Constraint limits
    const handleUpdateConstraint = async (newConstraint: any) => {
        try {
            const res = await fetch("/api/optimization/constraints", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newConstraint)
            });
            if (res.ok) {
                const updated = await res.json();
                setConstraint(updated);
            }
        } catch (e) {
            console.warn("Constraints endpoint failure. Simulating client saved state.", e);
            setConstraint({
                ...newConstraint,
                id: crypto.randomUUID(),
                is_active: true
            });
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 p-6 text-zinc-100 font-sans selection:bg-purple-500/30 selection:text-purple-300">
            {/* Header */}
            <header className="flex flex-col gap-4 border-b border-zinc-900 pb-6 sm:flex-row sm:items-center sm:justify-between">
                <div>
                    <div className="flex items-center gap-2">
                        <Sparkles className="h-5 w-5 text-purple-400 animate-pulse" />
                        <h1 className="text-xl font-bold tracking-tight text-zinc-100">Portfolio Target Optimization Platform</h1>
                    </div>
                    <p className="text-xs text-zinc-500 mt-1">
                        Build optimal target weighting recommendations respecting asset boundaries and capital buffers.
                    </p>
                </div>
            </header>

            {/* Main Grid Panels */}
            <main className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-3">
                {/* Left Side Col - Controls Form & Constraints */}
                <div className="lg:col-span-1 space-y-6">
                    <PortfolioOptimizer onOptimize={handleOptimize} isOptimizing={isOptimizing} />
                    <ConstraintEditor constraint={constraint} onUpdate={handleUpdateConstraint} />
                </div>

                {/* Center/Right Side Cols - Visualizers & Dashboards */}
                <div className="lg:col-span-2 space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <AllocationVisualizer
                            currentAllocation={proposal?.current_allocation}
                            recommendedAllocation={proposal?.recommended_allocation}
                        />
                        <EfficientFrontierViewer
                            expectedReturn={proposal?.expected_return}
                            expectedVolatility={proposal?.expected_volatility}
                        />
                    </div>

                    <BenchmarkComparison proposal={proposal} />

                    <RebalancingDashboard
                        proposal={proposal}
                        onApprove={handleApproveProposal}
                        onReject={handleRejectProposal}
                        isProcessing={isProcessing}
                    />
                </div>
            </main>
        </div>
    );
}
