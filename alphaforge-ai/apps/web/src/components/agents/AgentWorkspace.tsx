'use client';

import React, { useState } from 'react';
import {
    Cpu,
    Play,
    RotateCw,
    CheckCircle,
    AlertTriangle,
    FolderOpen,
    User,
    Shield,
    Activity,
    Maximize2,
    Lock,
    FileText,
    Clock,
    Eye,
    Check,
    X,
    Compass,
    Database
} from 'lucide-react';

interface AgentRecord {
    agent_id: string;
    agent_name: string;
    version: string;
    capabilities: string[];
    status: 'active' | 'deprecated' | 'paused';
    performance: {
        latency_ms: number;
        accuracy: number;
        tokens: number;
    };
}

interface DAGStep {
    task_id: string;
    objective: string;
    status: 'pending' | 'running' | 'completed' | 'failed';
    assigned_agent_id: string;
    dependencies: string[];
    output_result: any;
}

interface ApprovalRequest {
    id: string;
    snapshot_id: string;
    escalated_by_agent_id: string;
    action_type: string;
    action_details: any;
    risk_level: 'low' | 'medium' | 'high' | 'critical';
    status: 'pending' | 'approved' | 'rejected';
}

export default function AgentWorkspace() {
    const [activeTab, setActiveTab] = useState<'agents' | 'dag' | 'approvals' | 'knowledge'>('agents');
    const [selectedAgentId, setSelectedAgentId] = useState<string>('market_analyst');
    const [objectiveInput, setObjectiveInput] = useState('Optimize portfolio weight distributions under high volatility');
    const [orchestrating, setOrchestrating] = useState(false);
    const [steps, setSteps] = useState<DAGStep[]>([]);
    const [selectedStepId, setSelectedStepId] = useState<string | null>(null);

    // Registry definitions
    const [agents, setAgents] = useState<AgentRecord[]>([
        { agent_id: 'market_analyst', agent_name: 'Market Analyst Agent', version: '1.0.0', capabilities: ['task_planning', 'tool_invocation'], status: 'active', performance: { latency_ms: 120, accuracy: 0.98, tokens: 420 } },
        { agent_id: 'technical_analyst', agent_name: 'Technical Analyst Agent', version: '1.0.0', capabilities: ['tool_invocation', 'memory_retrieval'], status: 'active', performance: { latency_ms: 180, accuracy: 0.94, tokens: 680 } },
        { agent_id: 'fundamental_analyst', agent_name: 'Fundamental Analyst Agent', version: '1.0.0', capabilities: ['task_planning', 'memory_retrieval'], status: 'active', performance: { latency_ms: 220, accuracy: 0.96, tokens: 850 } },
        { agent_id: 'macro_economist', agent_name: 'Macro Economist Agent', version: '1.0.0', capabilities: ['tool_invocation'], status: 'active', performance: { latency_ms: 290, accuracy: 0.91, tokens: 530 } },
        { agent_id: 'options_strategist', agent_name: 'Options Strategist Agent', version: '1.0.0', capabilities: ['task_planning', 'tool_invocation'], status: 'active', performance: { latency_ms: 310, accuracy: 0.93, tokens: 910 } },
        { agent_id: 'portfolio_strategist', agent_name: 'Portfolio Strategist Agent', version: '1.0.0', capabilities: ['task_planning', 'tool_invocation'], status: 'active', performance: { latency_ms: 240, accuracy: 0.95, tokens: 740 } },
        { agent_id: 'risk_manager', agent_name: 'Risk Manager Agent', version: '1.0.0', capabilities: ['tool_invocation', 'memory_retrieval'], status: 'active', performance: { latency_ms: 155, accuracy: 0.99, tokens: 410 } },
        { agent_id: 'execution_advisor', agent_name: 'Execution Advisor Agent', version: '1.0.0', capabilities: ['tool_invocation'], status: 'active', performance: { latency_ms: 140, accuracy: 0.97, tokens: 320 } },
        { agent_id: 'news_intelligence', agent_name: 'News Intelligence Agent', version: '1.0.0', capabilities: ['tool_invocation'], status: 'active', performance: { latency_ms: 450, accuracy: 0.89, tokens: 1200 } },
        { agent_id: 'sentiment_analyst', agent_name: 'Sentiment Analyst Agent', version: '1.0.0', capabilities: ['tool_invocation', 'memory_retrieval'], status: 'active', performance: { latency_ms: 190, accuracy: 0.92, tokens: 620 } },
        { agent_id: 'quant_research', agent_name: 'Quant Research Agent', version: '1.0.0', capabilities: ['task_planning', 'tool_invocation'], status: 'active', performance: { latency_ms: 340, accuracy: 0.96, tokens: 1040 } },
        { agent_id: 'screening', agent_name: 'Screening Agent', version: '1.0.0', capabilities: ['tool_invocation'], status: 'active', performance: { latency_ms: 110, accuracy: 0.95, tokens: 280 } },
        { agent_id: 'corporate_events', agent_name: 'Corporate Events Agent', version: '1.0.0', capabilities: ['tool_invocation'], status: 'active', performance: { latency_ms: 175, accuracy: 0.97, tokens: 360 } },
        { agent_id: 'compliance_advisor', agent_name: 'Compliance Advisor Agent', version: '1.0.0', capabilities: ['tool_invocation', 'memory_retrieval'], status: 'active', performance: { latency_ms: 150, accuracy: 1.0, tokens: 490 } }
    ]);

    // Approvals queue
    const [approvals, setApprovals] = useState<ApprovalRequest[]>([
        {
            id: 'req-101',
            snapshot_id: 'snap-4512',
            escalated_by_agent_id: 'risk_manager',
            action_type: 'execute_trade',
            action_details: { asset: 'BETA_TECH', allocation_pct: 35.0, var_dollars: 125000 },
            risk_level: 'high',
            status: 'pending'
        }
    ]);

    // Memories & Knowledge cache
    const [memories] = useState<any[]>([
        { type: 'short_term', tag: 'session', content: 'Capped core index exposures to 40% margin limits.' },
        { type: 'user_preferred', tag: 'setting', content: 'Target portfolio objective: beta-neutral dynamic hedge.' },
        { type: 'shared', tag: 'consensus', content: 'SEC rule compliance constraint: leverage index <= 2.0x.' }
    ]);

    const [knowledges] = useState<any[]>([
        { source: 'SEC 10-Q filing', author: 'Apple Ir', details: 'Operating Revenues breakdown, Q3.' },
        { source: 'FOMC press release', author: 'Federal Reserve', details: 'Interest rate projections calendar 2026.' }
    ]);

    const handleActionApproval = (id: string, approve: boolean) => {
        setApprovals(prev =>
            prev.map(a => (a.id === id ? { ...a, status: approve ? 'approved' : 'rejected' } : a))
        );
    };

    const handleLaunchOrchestrator = () => {
        setOrchestrating(true);
        setSteps([
            { task_id: 't-1', objective: 'Collect asset price structures and market volumes', status: 'running', assigned_agent_id: 'market_analyst', dependencies: [], output_result: null },
            { task_id: 't-2', objective: 'Calculate Value-at-Risk limits and drawdown risk', status: 'pending', assigned_agent_id: 'risk_manager', dependencies: ['t-1'], output_result: null },
            { task_id: 't-3', objective: 'Design target covariance weight distributions', status: 'pending', assigned_agent_id: 'portfolio_strategist', dependencies: ['t-2'], output_result: null }
        ]);

        setTimeout(() => {
            setSteps(prev => [
                { ...prev[0], status: 'completed', output_result: { summary: 'VWAP 152.4. support lines verified.', metrics: { vwap: 152.4, deviation: 1.2 }, confidence_score: 0.95 } },
                { ...prev[1], status: 'running', output_result: null },
                prev[2]
            ]);
        }, 2000);

        setTimeout(() => {
            setSteps(prev => [
                prev[0],
                { ...prev[1], status: 'completed', output_result: { summary: 'Calculated VaR limit of $125k.', metrics: { var: 125000, risk_ratio: 0.18 }, confidence_score: 0.98 } },
                { ...prev[2], status: 'running', output_result: null }
            ]);
        }, 4000);

        setTimeout(() => {
            setSteps(prev => [
                prev[0],
                prev[1],
                { ...prev[2], status: 'completed', output_result: { summary: 'Optimized minimum covariance weight weights.', metrics: { sharpe: 2.3, beta: 1.05 }, confidence_score: 0.91 } }
            ]);
            setOrchestrating(false);
        }, 6000);
    };

    const selectedStep = steps.find(s => s.task_id === selectedStepId);

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #0b111e 0%, #03060a 100%)' }}>

            {/* Platform Title Banner */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-red-400 to-rose-350 bg-clip-text text-transparent">
                        AI Agent Collaboration Workspace
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Coordinate specialized financial intelligence agents, view reasoning traces, audit compliance checks, and authorise gated operations.
                    </p>
                </div>

                <div className="mt-4 md:mt-0 flex items-center space-x-3 bg-red-500/10 border border-red-500/25 px-4 py-2 rounded-xl">
                    <Activity className="text-red-400 h-5 w-5 animate-pulse" />
                    <div>
                        <div className="text-xs text-slate-450 uppercase font-semibold">Agent Core Registry</div>
                        <div className="text-sm font-bold text-red-200">{agents.length} Nodes Registered</div>
                    </div>
                </div>
            </div>

            {/* Tabs Menu */}
            <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-px">
                <button
                    onClick={() => setActiveTab('agents')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'agents' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Agents Health Registry
                </button>
                <button
                    onClick={() => setActiveTab('dag')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'dag' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Coordinated DAG Execution
                </button>
                <button
                    onClick={() => setActiveTab('approvals')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'approvals' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Review Approval Queue
                </button>
                <button
                    onClick={() => setActiveTab('knowledge')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'knowledge' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    MemoryExplorer & Knowledge indices
                </button>
            </div>

            {/* Dashboard Screens */}
            <div className="space-y-6">

                {/* Tab 1: Agent Registry */}
                {activeTab === 'agents' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* List Grid */}
                        <div className="lg:col-span-2 border border-slate-800 bg-slate-950/60 rounded-2xl p-5 space-y-4">
                            <h2 className="text-lg font-bold">Active Financial Agents Registry</h2>
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-h-[500px] overflow-y-auto pr-1">
                                {agents.map(a => (
                                    <div
                                        key={a.agent_id}
                                        onClick={() => setSelectedAgentId(a.agent_id)}
                                        className={`p-4 rounded-xl border transition cursor-pointer ${selectedAgentId === a.agent_id ? 'bg-red-500/10 border-red-550' : 'bg-slate-900/30 border-slate-900 hover:border-slate-800'}`}
                                    >
                                        <div className="flex justify-between items-center">
                                            <div className="flex items-center gap-2">
                                                <Cpu className={`h-4 w-4 ${selectedAgentId === a.agent_id ? 'text-red-400' : 'text-slate-450'}`} />
                                                <span className="text-sm font-bold text-slate-200">{a.agent_name}</span>
                                            </div>
                                            <span className="text-[10px] bg-emerald-500/20 text-emerald-400 border border-emerald-500/35 px-1.5 py-0.5 rounded font-mono uppercase">
                                                {a.status}
                                            </span>
                                        </div>
                                        <div className="text-[10px] text-slate-500 mt-2 font-mono">ID: {a.agent_id} | Version: {a.version}</div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Selected Agent Details */}
                        {selectedAgentId && (
                            <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-5">
                                {(() => {
                                    const item = agents.find(x => x.agent_id === selectedAgentId);
                                    if (!item) return null;
                                    return (
                                        <>
                                            <div>
                                                <span className="text-[10px] uppercase font-bold text-red-400">Agent Details Profile</span>
                                                <h3 className="text-xl font-bold mt-1 text-slate-205">{item.agent_name}</h3>
                                                <p className="text-xs text-slate-450 font-mono mt-1">Version {item.version}</p>
                                            </div>

                                            <div className="space-y-3">
                                                <h4 className="text-xs font-bold text-slate-450 uppercase tracking-wider">Registered Capabilities</h4>
                                                <div className="flex flex-wrap gap-2">
                                                    {item.capabilities.map(cap => (
                                                        <span key={cap} className="text-xs bg-slate-900 border border-slate-800 text-slate-300 px-2 py-0.5 rounded-lg font-mono">
                                                            {cap}
                                                        </span>
                                                    ))}
                                                </div>
                                            </div>

                                            <div className="space-y-3 border-t border-slate-900 pt-4">
                                                <h4 className="text-xs font-bold text-slate-450 uppercase tracking-wider">Execution performance statistics</h4>
                                                <div className="grid grid-cols-3 gap-4 text-center">
                                                    <div className="bg-slate-900/40 p-2.5 rounded-xl border border-slate-900">
                                                        <div className="text-xs text-slate-450">Latency</div>
                                                        <div className="text-sm font-bold text-slate-200 mt-1">{item.performance.latency_ms}ms</div>
                                                    </div>
                                                    <div className="bg-slate-900/40 p-2.5 rounded-xl border border-slate-900">
                                                        <div className="text-xs text-slate-450">Accuracy</div>
                                                        <div className="text-sm font-bold text-slate-200 mt-1">{(item.performance.accuracy * 100).toFixed(0)}%</div>
                                                    </div>
                                                    <div className="bg-slate-900/40 p-2.5 rounded-xl border border-slate-900">
                                                        <div className="text-xs text-slate-450">Tokens</div>
                                                        <div className="text-sm font-bold text-slate-200 mt-1">{item.performance.tokens}</div>
                                                    </div>
                                                </div>
                                            </div>
                                        </>
                                    );
                                })()}
                            </div>
                        )}
                    </div>
                )}

                {/* Tab 2: Coordinated DAG Execution */}
                {activeTab === 'dag' && (
                    <div className="space-y-6">

                        {/* Input Objective Trigger */}
                        <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                            <span className="text-xs font-bold text-red-400 uppercase">Task Orchestration Launcher</span>
                            <div className="flex flex-col md:flex-row gap-3">
                                <input
                                    type="text"
                                    value={objectiveInput}
                                    onChange={e => setObjectiveInput(e.target.value)}
                                    className="flex-1 bg-slate-900 border border-slate-850 px-4 py-2 text-sm rounded-xl text-slate-200 focus:outline-none focus:border-red-500/50"
                                    placeholder="Input higher level objective..."
                                />

                                <button
                                    disabled={orchestrating}
                                    onClick={handleLaunchOrchestrator}
                                    className="bg-red-550 hover:bg-red-600 disabled:bg-red-950 px-5 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0"
                                >
                                    {orchestrating ? (
                                        <>
                                            <RotateCw className="h-4 w-4 animate-spin text-slate-200" /> Orchestrating...
                                        </>
                                    ) : (
                                        <>
                                            <Play className="h-4 w-4" /> Run Collaborator Flow
                                        </>
                                    )}
                                </button>
                            </div>
                        </div>

                        {steps.length > 0 && (
                            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                                {/* DAG visual list */}
                                <div className="lg:col-span-2 border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                                    <h3 className="text-sm font-bold text-slate-450 uppercase font-semibold">Generated Tasks dependency DAG</h3>

                                    <div className="space-y-3 relative">
                                        {steps.map((st, idx) => (
                                            <div
                                                key={st.task_id}
                                                onClick={() => setSelectedStepId(st.task_id)}
                                                className={`p-4 rounded-xl border transition cursor-pointer flex justify-between items-center ${selectedStepId === st.task_id ? 'bg-red-500/10 border-red-500/40' : 'bg-slate-900/30 border-slate-900 hover:border-slate-850'}`}
                                            >
                                                <div className="space-y-1">
                                                    <div className="flex items-center gap-2">
                                                        <span className="text-[10px] font-mono bg-slate-800 px-1.5 py-0.5 rounded text-slate-400">Step {idx + 1}</span>
                                                        <span className="text-sm font-bold text-slate-250">{st.objective}</span>
                                                    </div>
                                                    <div className="text-[11px] text-slate-500 font-mono">Assigned Agent: {st.assigned_agent_id}</div>
                                                </div>

                                                <div className="flex items-center gap-2 shrink-0">
                                                    {st.status === 'completed' && <CheckCircle className="text-emerald-450 h-4 w-4" />}
                                                    {st.status === 'running' && <RotateCw className="text-red-400 h-4 w-4 animate-spin" />}
                                                    {st.status === 'pending' && <Clock className="text-slate-600 h-4 w-4" />}
                                                    <span className="text-[10px] uppercase font-bold tracking-wider font-mono text-slate-450">
                                                        {st.status}
                                                    </span>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>

                                {/* Step Trace Details */}
                                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-5">
                                    {selectedStep ? (
                                        <>
                                            <div>
                                                <span className="text-[10px] uppercase font-bold text-red-400">Reasoning trace log</span>
                                                <h3 className="text-lg font-bold text-slate-200 mt-1">{selectedStep.objective}</h3>
                                                <div className="text-xs text-slate-500 mt-1 font-mono">Agent: {selectedStep.assigned_agent_id}</div>
                                            </div>

                                            {selectedStep.output_result ? (
                                                <div className="space-y-4">
                                                    <div className="bg-slate-900/45 p-4 rounded-xl border border-slate-900 space-y-2 text-xs">
                                                        <div className="text-slate-400 uppercase font-semibold text-[10px]">Findings Outcome</div>
                                                        <p className="text-slate-300 leading-relaxed font-mono">{selectedStep.output_result.summary}</p>
                                                    </div>

                                                    <div className="grid grid-cols-2 gap-4">
                                                        <div className="bg-slate-900/35 p-3 rounded-lg border border-slate-900 text-center">
                                                            <div className="text-[10px] text-slate-450 uppercase">Confidence Score</div>
                                                            <div className="text-sm font-bold text-slate-200 mt-1">{(selectedStep.output_result.confidence_score * 100).toFixed(0)}%</div>
                                                        </div>
                                                        <div className="bg-slate-900/35 p-3 rounded-lg border border-slate-900 text-center">
                                                            <div className="text-[10px] text-slate-450 uppercase">Safety Policy</div>
                                                            <div className="text-sm font-bold text-emerald-450 mt-1 flex items-center justify-center gap-1">
                                                                <Shield className="h-3.5 w-3.5" /> Checked
                                                            </div>
                                                        </div>
                                                    </div>
                                                </div>
                                            ) : (
                                                <div className="text-center p-8 border border-dashed border-slate-800 rounded-xl text-slate-550 text-xs">
                                                    Waiting for execution outcome logs.
                                                </div>
                                            )}
                                        </>
                                    ) : (
                                        <div className="text-center py-16 text-slate-500 text-xs">
                                            Select steps from list to inspect reasoning outcome profiles.
                                        </div>
                                    )}
                                </div>

                            </div>
                        )}

                    </div>
                )}

                {/* Tab 3: Review Decider Action Queue */}
                {activeTab === 'approvals' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <div>
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Shield className="text-red-400" />
                                Human Oversight pending requests
                            </h2>
                            <p className="text-xs text-slate-400 mt-1">
                                Authorise trade allocations, configuration updates, or risk compliance override exceptions triggered by system models.
                            </p>
                        </div>

                        <div className="space-y-4">
                            {approvals.map(app => (
                                <div key={app.id} className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl flex flex-col md:flex-row md:items-center justify-between gap-4">

                                    <div className="space-y-1">
                                        <div className="flex items-center gap-2 flex-wrap">
                                            <span className="text-[10px] font-mono bg-red-500/20 text-red-400 px-1.5 py-0.5 rounded font-extrabold uppercase">
                                                {app.risk_level} risk
                                            </span>
                                            <span className="text-sm font-bold text-slate-200">
                                                {app.action_type === 'execute_trade' ? 'Execute Trade Allocation' : 'System configurations change'}
                                            </span>
                                            <span className="text-xs text-slate-450 font-mono">(Escalated by {app.escalated_by_agent_id})</span>
                                        </div>
                                        <div className="text-xs text-slate-400 font-mono mt-2">
                                            Details: Asset {app.action_details.asset} | Allocation {app.action_details.allocation_pct}% | VaR ${app.action_details.var_dollars}
                                        </div>
                                    </div>

                                    <div className="flex items-center gap-2 shrink-0">
                                        {app.status === 'pending' ? (
                                            <>
                                                <button
                                                    onClick={() => handleActionApproval(app.id, true)}
                                                    className="bg-emerald-500 hover:bg-emerald-600 px-3 py-1.5 rounded-lg text-xs font-semibold text-white flex items-center gap-1 transition"
                                                >
                                                    <Check className="h-3.5 w-3.5" /> Approve
                                                </button>
                                                <button
                                                    onClick={() => handleActionApproval(app.id, false)}
                                                    className="bg-slate-800 hover:bg-slate-700 border border-slate-700 px-3 py-1.5 rounded-lg text-xs font-semibold text-red-450 flex items-center gap-1 transition"
                                                >
                                                    <X className="h-3.5 w-3.5" /> Decline
                                                </button>
                                            </>
                                        ) : (
                                            <span className={`text-xs font-bold uppercase font-mono px-2 py-0.5 rounded border ${app.status === 'approved' ? 'bg-emerald-500/10 text-emerald-450 border-emerald-555' : 'bg-red-500/10 text-red-450 border-red-555'}`}>
                                                {app.status}
                                            </span>
                                        )}
                                    </div>

                                </div>
                            ))}
                        </div>

                    </div>
                )}

                {/* Tab 4: Memory Explorer */}
                {activeTab === 'knowledge' && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                        {/* Memory browser */}
                        <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                            <h3 className="text-lg font-bold flex items-center gap-2">
                                <Compass className="text-red-450" /> Short-Term, Long-Term & Shared Memories
                            </h3>

                            <div className="space-y-3">
                                {memories.map((m, idx) => (
                                    <div key={idx} className="bg-slate-900/35 border border-slate-900 p-4 rounded-xl space-y-1">
                                        <div className="flex justify-between items-center text-[10px] font-mono text-slate-500 uppercase">
                                            <span>Type: {m.type}</span>
                                            <span className="bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded">{m.tag}</span>
                                        </div>
                                        <p className="text-xs text-slate-200 mt-2 font-mono leading-relaxed">{m.content}</p>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Knowledge browser */}
                        <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                            <h3 className="text-lg font-bold flex items-center gap-2">
                                <Database className="text-red-450" /> SEC Financial Reports & Policy index
                            </h3>

                            <div className="space-y-3">
                                {knowledges.map((k, idx) => (
                                    <div key={idx} className="bg-slate-900/35 border border-slate-900 p-4 rounded-xl space-y-2">
                                        <div className="text-sm font-bold text-slate-200">{k.source}</div>
                                        <div className="text-[10px] font-mono text-slate-500">Author: {k.author}</div>
                                        <p className="text-xs text-slate-400 font-mono leading-relaxed mt-1">{k.details}</p>
                                    </div>
                                ))}
                            </div>
                        </div>

                    </div>
                )}

            </div>

        </div>
    );
}
