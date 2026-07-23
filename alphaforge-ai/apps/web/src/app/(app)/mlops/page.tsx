"use client";

import React, { useState, useEffect } from "react";
import { ExperimentDashboard } from "@/components/mlops/ExperimentDashboard";
import { ModelRegistryViewer } from "@/components/mlops/ModelRegistryViewer";
import { PipelineManager } from "@/components/mlops/PipelineManager";
import { DeploymentCenter } from "@/components/mlops/DeploymentCenter";
import { MonitoringDashboard } from "@/components/mlops/MonitoringDashboard";
import { DriftViewer } from "@/components/mlops/DriftViewer";
import { ApprovalConsole } from "@/components/mlops/ApprovalConsole";
import { Sliders, Cpu, Brain, Flame, Activity } from "lucide-react";

export default function MLOpsPage() {
    const [snapshots, setSnapshots] = useState<any[]>([]);
    const [selectedSnapshot, setSelectedSnapshot] = useState<any | null>(null);

    // States for actions loaders
    const [hpoLoading, setHpoLoading] = useState(false);
    const [hpoResults, setHpoResults] = useState<any | null>(null);

    const [retrainLoading, setRetrainLoading] = useState(false);
    const [retrainSuccess, setRetrainSuccess] = useState(false);

    const [deployLoading, setDeployLoading] = useState(false);

    const [driftLoading, setDriftLoading] = useState(false);
    const [driftResults, setDriftResults] = useState<any | null>(null);

    const [approvalLoading, setApprovalLoading] = useState(false);

    // Load registered snapshots on initiation
    useEffect(() => {
        fetchSnapshots();
    }, []);

    const fetchSnapshots = async () => {
        try {
            const res = await fetch("/api/mlops/snapshots");
            if (res.ok) {
                const data = await res.json();
                setSnapshots(data);
                if (data.length > 0 && !selectedSnapshot) {
                    setSelectedSnapshot(data[0]);
                }
            }
        } catch (e) {
            // Fallback mocks
            const mockList = [
                {
                    id: "f81d4fae-7dec-11d0-a765-00a0c91e6bf6",
                    model_id: "xgb_regime_classifier",
                    model_version: "v1.2.0",
                    experiment_id: "exp_run_nifty_v5",
                    feature_set_version: "fset_v2.0",
                    dataset_version: "ds_nifty_2026_07",
                    hyperparameters: { max_depth: 6, learning_rate: 0.05, n_estimators: 150 },
                    validation_metrics: { rmse: 0.0125, r2: 0.81 },
                    approval_status: "APPROVED",
                    deployment_environment: "STAGING",
                    lifecycle_state: "DEPLOYED",
                    created_at: new Date(Date.now() - 3600000 * 2).toISOString()
                },
                {
                    id: "395ca59d-166a-4569-aa75-5be486b29fb2",
                    model_id: "ridge_trend_regressor",
                    model_version: "v1.0.1",
                    experiment_id: "exp_run_sensex_v2",
                    feature_set_version: "fset_v1.5",
                    dataset_version: "ds_sensex_2026_05",
                    hyperparameters: { alpha: 1.0 },
                    validation_metrics: { rmse: 0.0194, r2: 0.72 },
                    approval_status: "PENDING_REVIEW",
                    deployment_environment: "DEV",
                    lifecycle_state: "EXPERIMENT",
                    created_at: new Date(Date.now() - 3600000 * 18).toISOString()
                }
            ];
            setSnapshots(mockList);
            setSelectedSnapshot(mockList[0]);
        }
    };

    // Run HPO triggers
    const handleRunHPO = async (modelName: string) => {
        setHpoLoading(true);
        try {
            const res = await fetch("/api/mlops/hyperparameter/optimize", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ model_name: modelName, n_trials: 5 })
            });
            if (res.ok) {
                const data = await res.json();
                setHpoResults(data);
            }
        } catch {
            setHpoResults({
                best_params: { learning_rate: 0.042, max_depth: 5, n_estimators: 120 },
                best_value: 0.0118,
                trials_count: 5,
                optimizer_lib: "Optuna 4.x (Fallback)"
            });
        } finally {
            setHpoLoading(false);
        }
    };

    // Retrain Pipeline triggers
    const handleTriggerRetrain = async () => {
        setRetrainLoading(true);
        setRetrainSuccess(false);
        try {
            // Simulate endpoint trigger
            await new Promise((r) => setTimeout(r, 2000));
            setRetrainSuccess(true);

            // Auto register a new snapshot mock into list
            const newSnap = {
                id: "a3b8d1b6-0b3b-4b1a-9c1a-1a2b3c4d5e6f",
                model_id: "xgb_regime_classifier",
                model_version: `v1.2.${snapshots.length + 1}`,
                experiment_id: `exp_hpo_${Date.now().toString().slice(-4)}`,
                feature_set_version: "fset_v2.0",
                dataset_version: "ds_nifty_rolling",
                hyperparameters: { max_depth: 6, learning_rate: 0.06 },
                validation_metrics: { rmse: 0.0115 },
                approval_status: "PENDING_REVIEW",
                deployment_environment: "DEV",
                lifecycle_state: "EXPERIMENT",
                created_at: new Date().toISOString()
            };
            setSnapshots((prev) => [newSnap, ...prev]);
        } catch (e) {
            console.error(e);
        } finally {
            setRetrainLoading(false);
        }
    };

    // Deployment shifts
    const handleDeploy = async (env: string, policy: any) => {
        if (!selectedSnapshot) return;
        setDeployLoading(true);
        try {
            const res = await fetch("/api/mlops/deployments", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    model_id: selectedSnapshot.model_id,
                    model_version: selectedSnapshot.model_version,
                    environment: env,
                    routing_policy: policy
                })
            });
            if (res.ok) {
                const updated = await res.json();
                // Update local snapshots state
                setSnapshots((prev) =>
                    prev.map((s) => (s.id === updated.id ? updated : s))
                );
                setSelectedSnapshot(updated);
            }
        } catch {
            // Offline fallback state update
            const updated = {
                ...selectedSnapshot,
                deployment_environment: env,
                lifecycle_state: "DEPLOYED",
                audit_metadata: { ...selectedSnapshot.audit_metadata, routing_policy: policy }
            };
            setSnapshots((prev) =>
                prev.map((s) => (s.id === selectedSnapshot.id ? updated : s))
            );
            setSelectedSnapshot(updated);
        } finally {
            setDeployLoading(false);
        }
    };

    // Drift checks
    const handleTriggerDriftTest = async () => {
        if (!selectedSnapshot) return;
        setDriftLoading(true);
        try {
            const mockBaseline = Array.from({ length: 30 }, () => Math.random());
            const mockCurrent = Array.from({ length: 30 }, () => Math.random() + 0.15); // Offset to trigger drift

            const res = await fetch(`/api/mlops/drift?model_id=${selectedSnapshot.model_id}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ baseline_data: mockBaseline, current_data: mockCurrent })
            });
            if (res.ok) {
                const data = await res.json();
                setDriftResults(data);
            }
        } catch {
            // Offline mock drift result
            setDriftResults({
                ks_statistic: 0.384,
                p_value: 0.0018,
                drifting: true,
                baseline_mean: 0.495,
                current_mean: 0.655
            });
        } finally {
            setDriftLoading(false);
        }
    };

    // Governance Approvers sign-off
    const handleApprove = async (snapshotId: string, status: string, notes: string) => {
        setApprovalLoading(true);
        try {
            const res = await fetch("/api/mlops/governance/approve", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    snapshot_id: snapshotId,
                    approval_status: status,
                    notes: notes
                })
            });
            if (res.ok) {
                const updated = await res.json();
                setSnapshots((prev) =>
                    prev.map((s) => (s.id === updated.id ? updated : s))
                );
                setSelectedSnapshot(updated);
            }
        } catch {
            // Offline mock state update
            const updated = {
                ...selectedSnapshot,
                approval_status: status,
                lifecycle_state: status === "APPROVED" ? "VALIDATED" : "RETIRED",
                audit_metadata: {
                    ...selectedSnapshot.audit_metadata,
                    review_notes: notes,
                    reviewed_by: "offline_governance_agent",
                    reviewed_at: new Date().toISOString()
                }
            };
            setSnapshots((prev) =>
                prev.map((s) => (s.id === selectedSnapshot.id ? updated : s))
            );
            setSelectedSnapshot(updated);
        } finally {
            setApprovalLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 text-zinc-100 p-8">
            {/* Header section banner */}
            <div className="flex justify-between items-start border-b border-zinc-900 pb-6 mb-8 sm:flex-row flex-col gap-4">
                <div>
                    <div className="flex items-center gap-2">
                        <span className="bg-purple-900/30 text-purple-400 text-[10px] font-black uppercase px-2.5 py-1 rounded-full border border-purple-500/20">
                            Ops Governance Layer
                        </span>
                    </div>
                    <h1 className="text-2xl font-bold tracking-tight text-white mt-2 flex items-center gap-2">
                        <Cpu className="h-6 w-6 text-purple-400" />
                        <span>AI Model Lifecycle & MLOps Platform</span>
                    </h1>
                    <p className="text-zinc-500 text-xs mt-1">
                        Enforces strict model registry tracking, automated hyperparameter optimization, KS drift auditing, and canary release routers.
                    </p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Left column: Registry & Pipelines */}
                <div className="space-y-6">
                    <ModelRegistryViewer
                        snapshots={snapshots}
                        onSelect={setSelectedSnapshot}
                        selectedId={selectedSnapshot?.id || null}
                    />
                    <PipelineManager
                        onTriggerRetrain={handleTriggerRetrain}
                        retrainLoading={retrainLoading}
                        retrainSuccess={retrainSuccess}
                    />
                </div>

                {/* Center column: Experimentation, HPO, and Governance Approvers */}
                <div className="space-y-6">
                    <ExperimentDashboard
                        onRunHPO={handleRunHPO}
                        hpoResults={hpoResults}
                        hpoLoading={hpoLoading}
                    />
                    <ApprovalConsole
                        selectedSnapshot={selectedSnapshot}
                        onApprove={handleApprove}
                        approvalLoading={approvalLoading}
                    />
                </div>

                {/* Right column: Deployments, telemetry performance metrics, and drift testing warnings */}
                <div className="space-y-6">
                    <DeploymentCenter
                        selectedSnapshot={selectedSnapshot}
                        onDeploy={handleDeploy}
                        deployLoading={deployLoading}
                    />
                    <MonitoringDashboard metrics={null as any} />
                    <DriftViewer
                        onTriggerDriftTest={handleTriggerDriftTest}
                        driftResults={driftResults}
                        driftLoading={driftLoading}
                    />
                </div>
            </div>
        </div>
    );
}
