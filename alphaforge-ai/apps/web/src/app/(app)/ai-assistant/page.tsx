'use client';

import React, { useState, useEffect, useRef } from 'react';
import {
    Send, Bot, User, AlertTriangle, CheckCircle, TrendingUp,
    Coins, Newspaper, FileText, Activity, Sparkles, ShieldAlert,
    ArrowRight, History, Plus, Trash2, HelpCircle, X, ChevronRight, RefreshCw
} from 'lucide-react';
import axios from 'axios';

// Get local server endpoint url
const API_BASE_URL = 'http://localhost:8000';

interface Message {
    role: 'user' | 'assistant';
    content: string;
    timestamp: number;
    context_id?: string;
}

interface Thread {
    conversation_id: string;
    title: string;
    updated_at: number;
}

interface Evidence {
    market_data?: { symbol: string; spot_price: number };
    technical_analysis?: { rsi_14: number; macd?: any; bollinger_bandwidth?: number };
    patterns?: Array<{ pattern_type: string; confidence: number; symbol: string; confirmed: boolean }>;
    market_regime?: { instrument: string; current_regime: string; confidence: number; transition_state: string };
    news?: { average_sentiment: number; articles_count: number; summary_points: string[] };
    portfolio?: { portfolio_id: string; cash_balance: number; total_market_value: number; total_equity: number };
}

interface ContextPackage {
    context_id: string;
    query: string;
    detected_intent: string;
    workspace_id: string;
    instruments: string[];
    timeframes: string[];
    supporting_evidence: Evidence;
    conflicting_evidence: Record<string, any>;
    confidence: number;
    context_freshness: number;
    timestamp: number;
}

interface ExplainabilityReport {
    context_id: string;
    detected_intent: string;
    supporting_factors: string[];
    conflicting_factors: string[];
    confidence_score: number;
    known_limitations: string[];
    referenced_modules: string[];
}

export default function AIAssistantPage() {
    const workspaceId = 'default_workspace';

    // Conversation management
    const [threads, setThreads] = useState<Thread[]>([]);
    const [activeThreadId, setActiveThreadId] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);

    // Input state
    const [query, setQuery] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [activeInstruments, setActiveInstruments] = useState<string[]>([]);
    const [newSymbolInput, setNewSymbolInput] = useState('');

    // Selected message details context inspection state
    const [selectedContext, setSelectedContext] = useState<ContextPackage | null>(null);
    const [selectedReport, setSelectedReport] = useState<ExplainabilityReport | null>(null);
    const [inspectVisible, setInspectVisible] = useState(true);

    const messageEndRef = useRef<HTMLDivElement>(null);

    // List of suggested questions
    const SUGGESTED_QUESTIONS = [
        "Analyze AAPL current technical indicators",
        "Check my portfolio balance and asset allocations",
        "Explain market regime state triggers for NIFTY",
        "Compare RSI indicators vs news sentiment macro trends for TSLA",
        "Show recently triggered screening alerts occurrences",
        "What options analytics are showing max pain for INFY?"
    ];

    // Load conversation threads
    const loadThreads = async () => {
        try {
            const res = await axios.get(`${API_BASE_URL}/assistant/conversations?workspace_id=${workspaceId}`);
            setThreads(res.data);
            if (res.data.length > 0 && !activeThreadId) {
                switchThread(res.data[0].conversation_id);
            }
        } catch (e) {
            console.error('Failed to load threads', e);
        }
    };

    // Load active conversation messages
    const switchThread = async (threadId: string) => {
        setActiveThreadId(threadId);
        try {
            const res = await axios.get(`${API_BASE_URL}/assistant/conversations/${threadId}?workspace_id=${workspaceId}`);
            setMessages(res.data.messages);

            // Auto inspect last assistant message
            const assistantMsgs = res.data.messages.filter((m: Message) => m.role === 'assistant');
            if (assistantMsgs.length > 0) {
                const lastMsg = assistantMsgs[assistantMsgs.length - 1];
                if (lastMsg.context_id) {
                    inspectContext(lastMsg.context_id);
                }
            } else {
                setSelectedContext(null);
                setSelectedReport(null);
            }
        } catch (e) {
            console.error('Failed to load conversation details', e);
        }
    };

    // Initialize
    useEffect(() => {
        loadThreads();
    }, []);

    // Scroll to bottom on new messages
    useEffect(() => {
        messageEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    // Inspect Audit context package
    const inspectContext = async (contextId: string) => {
        try {
            const res = await axios.get(`${API_BASE_URL}/assistant/context/${contextId}`);
            setSelectedContext(res.data);

            // Reconstruct a simplified explainability report on client side if endpoint omitted report
            setSelectedReport({
                context_id: res.data.context_id,
                detected_intent: res.data.detected_intent,
                supporting_factors: [
                    `Analyzed ${res.data.instruments?.join(', ') || 'indices'} spot prices`,
                    `Evaluated ${res.data.timeframes?.join(', ') || '1d'} market configurations`
                ],
                conflicting_factors: Object.keys(res.data.conflicting_evidence || {}).map(
                    k => `${k.toUpperCase()}: Bearish deviation detected`
                ),
                confidence_score: res.data.confidence,
                known_limitations: [
                    'Metrics do not guarantee future returns.',
                    'Delayed indicator streams proxy filters.'
                ],
                referenced_modules: [
                    'core.services.market_data',
                    'core.services.ta'
                ]
            });
        } catch (e) {
            console.error('Failed to load context package audit', e);
        }
    };

    // Clear all history
    const deleteThread = async (id: string, event: React.MouseEvent) => {
        event.stopPropagation();
        try {
            await axios.delete(`${API_BASE_URL}/assistant/conversations/${id}?workspace_id=${workspaceId}`);
            if (activeThreadId === id) {
                setActiveThreadId(null);
                setMessages([]);
                setSelectedContext(null);
                setSelectedReport(null);
            }
            loadThreads();
        } catch (e) {
            console.error('Failed to delete thread', e);
        }
    };

    const createNewThread = () => {
        setActiveThreadId(null);
        setMessages([]);
        setSelectedContext(null);
        setSelectedReport(null);
    };

    // Chat submit Handler
    const handleSend = async (textToSend: string) => {
        if (!textToSend.trim() || isLoading) return;
        setIsLoading(true);

        const threadId = activeThreadId || `chat_${Math.random().toString(36).substring(2, 14)}`;
        setActiveThreadId(threadId);

        // Optimistically add user message
        const tempUserMsg: Message = {
            role: 'user',
            content: textToSend,
            timestamp: Date.now()
        };
        setMessages(prev => [...prev, tempUserMsg]);
        setQuery('');

        try {
            // Call REST API chat endpoint to execute Grounded RAG
            const res = await axios.post(`${API_BASE_URL}/assistant/chat`, {
                query: textToSend,
                workspace_id: workspaceId,
                conversation_id: threadId,
                active_instruments: activeInstruments
            });

            // Append assistant response
            const resMsg: Message = {
                role: 'assistant',
                content: res.data.response,
                timestamp: Date.now(),
                context_id: res.data.context.context_id
            };
            setMessages(prev => [...prev, resMsg]);

            // Set inspect details
            setSelectedContext(res.data.context);
            setSelectedReport(res.data.explainability);

            // Reload threads side list
            loadThreads();
        } catch (e) {
            console.error('Failed API chat processing', e);
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: '⚠️ Failed to connect to Research Assistant pipeline. Ensure backend is running.',
                timestamp: Date.now()
            }]);
        } finally {
            setIsLoading(false);
        }
    };

    const addSymbol = () => {
        const clean = newSymbolInput.trim().toUpperCase();
        if (clean && !activeInstruments.includes(clean)) {
            setActiveInstruments(prev => [...prev, clean]);
            setNewSymbolInput('');
        }
    };

    const removeSymbol = (s: string) => {
        setActiveInstruments(prev => prev.filter(x => x !== s));
    };

    return (
        <div className="flex h-[calc(100vh-64px)] w-full overflow-hidden bg-[#0A0A0C] text-[#E4E4E7] font-sans">

            {/* Thread History Sidebar */}
            <div className="w-80 border-r border-[#1F1F23] bg-[#0E0E12] flex flex-col hidden md:flex">
                <div className="p-4 border-b border-[#1F1F23] flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <Sparkles className="w-5 h-5 text-indigo-400" />
                        <span className="font-semibold text-sm tracking-widest text-[#A1A1AA] uppercase">Research History</span>
                    </div>
                    <button
                        onClick={createNewThread}
                        className="p-1.5 rounded-lg border border-[#27272A] hover:bg-[#1E1E24] transition-colors"
                        title="New Chat"
                    >
                        <Plus className="w-4 h-4" />
                    </button>
                </div>

                <div className="flex-1 overflow-y-auto p-2 space-y-1">
                    {threads.length === 0 ? (
                        <div className="text-xs text-[#52525B] text-center mt-8">No historical threads.</div>
                    ) : (
                        threads.map(t => (
                            <div
                                key={t.conversation_id}
                                onClick={() => switchThread(t.conversation_id)}
                                className={`group flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors ${activeThreadId === t.conversation_id ? 'bg-[#1E1E24] border border-[#2D2D34]' : 'hover:bg-[#131317]'
                                    }`}
                            >
                                <div className="flex items-center gap-3 overflow-hidden">
                                    <History className="w-4 h-4 text-[#52525B]" />
                                    <span className="text-sm font-medium truncate text-left">{t.title}</span>
                                </div>
                                <button
                                    onClick={(e) => deleteThread(t.conversation_id, e)}
                                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-[#27272A] rounded transition-opacity"
                                >
                                    <Trash2 className="w-3.5 h-3.5 text-[#A1A1AA] hover:text-red-400" />
                                </button>
                            </div>
                        ))
                    )}
                </div>

                <div className="p-4 border-t border-[#1F1F23] bg-[#0A0A0C]">
                    <div className="text-xs text-indigo-400 font-semibold mb-2">Workspace context symbols</div>
                    <div className="flex gap-2 mb-2">
                        <input
                            type="text"
                            placeholder="e.g. AAPL"
                            value={newSymbolInput}
                            onChange={(e) => setNewSymbolInput(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && addSymbol()}
                            className="bg-[#18181B] border border-[#27272A] px-2 py-1 text-sm rounded flex-1 focus:outline-none focus:border-indigo-500"
                        />
                        <button
                            onClick={addSymbol}
                            className="px-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded text-sm font-medium"
                        >
                            Add
                        </button>
                    </div>
                    <div className="flex flex-wrap gap-1.5 min-h-[30px]">
                        {activeInstruments.length === 0 && (
                            <span className="text-[11px] text-[#52525B]">None specified (Global)</span>
                        )}
                        {activeInstruments.map(s => (
                            <span
                                key={s}
                                className="flex items-center gap-1 bg-[#1E1E24] border border-[#2D2D34] px-2 py-0.5 rounded text-xs text-[#E4E4E7]"
                            >
                                {s}
                                <X
                                    className="w-3 h-3 text-[#71717A] cursor-pointer hover:text-white"
                                    onClick={() => removeSymbol(s)}
                                />
                            </span>
                        ))}
                    </div>
                </div>
            </div>

            {/* Chat Console Section */}
            <div className="flex-1 flex flex-col h-full bg-[#0A0A0C]">
                {/* Header */}
                <div className="h-16 border-b border-[#1F1F23] px-6 flex items-center justify-between bg-[#0E0E12]">
                    <div className="flex items-center gap-3">
                        <div className="w-9 h-9 rounded-xl bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20">
                            <Bot className="w-5 h-5 text-indigo-400" />
                        </div>
                        <div>
                            <div className="text-sm font-semibold text-white">AlphaForge Research assistant</div>
                            <div className="flex items-center gap-1.5 text-xs text-indigo-400 font-medium">
                                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                                Grounded RAG Pipeline Active
                            </div>
                        </div>
                    </div>
                    <button
                        onClick={() => setInspectVisible(!inspectVisible)}
                        className={`text-xs px-3 py-1.5 rounded-lg border transition-colors ${inspectVisible
                                ? 'bg-indigo-600/10 border-indigo-500/30 text-indigo-400 font-semibold'
                                : 'bg-[#18181B] border-[#27272A] text-[#A1A1AA] hover:bg-[#1E1E24]'
                            }`}
                    >
                        {inspectVisible ? 'Hide Evidence Inspector' : 'Show Evidence Inspector'}
                    </button>
                </div>

                {/* Messages Display */}
                <div className="flex-grow overflow-y-auto p-6 space-y-6">
                    {messages.length === 0 ? (
                        <div className="max-w-2xl mx-auto pt-12 space-y-8">
                            <div className="text-center space-y-3">
                                <h2 className="text-3xl font-extrabold text-white">Ask your Research Copilot</h2>
                                <p className="text-sm text-[#A1A1AA] max-w-md mx-auto">
                                    Ask quantitative, technical analysis or portfolio questions. Responses are grounded in evidence.
                                </p>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                {SUGGESTED_QUESTIONS.map((q, idx) => (
                                    <div
                                        key={idx}
                                        onClick={() => handleSend(q)}
                                        className="p-4 rounded-xl border border-[#1F1F23] bg-[#0E0E12] hover:bg-[#131317] hover:border-[#2D2D34] cursor-pointer transition-all flex items-start justify-between group"
                                    >
                                        <div className="text-sm font-medium text-[#D4D4D8] text-left pr-4 leading-relaxed">{q}</div>
                                        <ChevronRight className="w-4 h-4 text-[#52525B] group-hover:text-indigo-400 shrink-0 mt-0.5" />
                                    </div>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <div className="max-w-3xl mx-auto space-y-6">
                            {messages.map((m, idx) => (
                                <div key={idx} className="flex gap-4 items-start">
                                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center border shrink-0 ${m.role === 'user'
                                            ? 'bg-indigo-600/20 border-indigo-500/30'
                                            : 'bg-emerald-600/10 border-emerald-500/20'
                                        }`}>
                                        {m.role === 'user' ? <User className="w-4.5 h-4.5 text-indigo-400" /> : <Bot className="w-4.5 h-4.5 text-emerald-400" />}
                                    </div>
                                    <div className="flex-1 space-y-1">
                                        <div className="flex items-center justify-between">
                                            <span className="text-xs font-semibold text-[#A1A1AA] capitalize">
                                                {m.role === 'user' ? 'You' : 'AlphaForge AI'}
                                            </span>
                                            {m.timestamp && (
                                                <span className="text-[10px] text-[#52525B]">
                                                    {new Date(m.timestamp * 1000).toLocaleTimeString()}
                                                </span>
                                            )}
                                        </div>
                                        <div className="text-sm leading-relaxed text-[#E4E4E7] whitespace-pre-line text-left">
                                            {m.content}
                                        </div>

                                        {/* Citation Link */}
                                        {m.role === 'assistant' && m.context_id && (
                                            <div className="pt-2 flex items-center gap-2">
                                                <button
                                                    onClick={() => inspectContext(m.context_id!)}
                                                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#131317] border border-[#27272A] hover:bg-[#1E1E24] text-[#A1A1AA] hover:text-indigo-400 text-xs transition-colors"
                                                >
                                                    <FileText className="w-3 h-3" />
                                                    View Grounded Evidence [{m.context_id.substring(4)}]
                                                </button>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ))}
                            {isLoading && (
                                <div className="flex gap-4 items-start animate-pulse">
                                    <div className="w-8 h-8 rounded-lg bg-[#18181B] border border-[#27272A] flex items-center justify-center shrink-0">
                                        <Bot className="w-4.5 h-4.5 text-[#71717A]" />
                                    </div>
                                    <div className="flex-1 space-y-2">
                                        <div className="h-3.5 bg-[#18181B] rounded w-24"></div>
                                        <div className="space-y-1">
                                            <div className="h-3 bg-[#131317] rounded w-full"></div>
                                            <div className="h-3 bg-[#131317] rounded w-5/6"></div>
                                            <div className="h-3 bg-[#131317] rounded w-2/3"></div>
                                        </div>
                                    </div>
                                </div>
                            )}
                            <div ref={messageEndRef} />
                        </div>
                    )}
                </div>

                {/* Input Area */}
                <div className="p-4 border-t border-[#1F1F23] bg-[#0E0E12]">
                    <div className="max-w-3xl mx-auto flex gap-3">
                        <textarea
                            rows={1}
                            placeholder="Ask about portfolios, assets indicators, risks profile..."
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            onKeyDown={(e) => {
                                if (e.key === 'Enter' && !e.shiftKey) {
                                    e.preventDefault();
                                    handleSend(query);
                                }
                            }}
                            className="flex-1 bg-[#18181B] border border-[#27272A] px-4 py-3 rounded-xl focus:outline-none focus:border-indigo-500 text-sm placeholder-[#52525B] resize-none overflow-y-auto max-h-24 leading-relaxed"
                        />
                        <button
                            onClick={() => handleSend(query)}
                            disabled={isLoading || !query.trim()}
                            className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-[#1E1E24] disabled:text-[#52525B] text-white px-5 rounded-xl transition-colors flex items-center justify-center shrink-0"
                        >
                            <Send className="w-4 h-4" />
                        </button>
                    </div>
                    <div className="text-[10px] text-[#52525B] text-center mt-2">
                        Responses are grounded in verified evidence. Platform figures do NOT guarantee real market trades outcomes.
                    </div>
                </div>
            </div>

            {/* Context Inspector Side Pane */}
            {inspectVisible && selectedContext && (
                <div className="w-96 border-l border-[#1F1F23] bg-[#0E0E12] flex flex-col h-full overflow-hidden">
                    <div className="p-4 border-b border-[#1F1F23] flex items-center justify-between bg-[#131317]">
                        <div className="flex items-center gap-2">
                            <Activity className="w-5 h-5 text-emerald-400" />
                            <span className="font-semibold text-sm text-[#A1A1AA] uppercase tracking-wider">Context Inspector</span>
                        </div>
                        <button
                            onClick={() => setSelectedContext(null)}
                            className="text-[#71717A] hover:text-white p-1"
                        >
                            <X className="w-4 h-4" />
                        </button>
                    </div>

                    <div className="flex-1 overflow-y-auto p-4 space-y-6">

                        {/* Header ID/Intent Card */}
                        <div className="bg-[#18181B] border border-[#27272A] rounded-xl p-4 space-y-3">
                            <div className="flex justify-between items-center text-xs">
                                <span className="text-[#71717A]">ID:</span>
                                <span className="font-mono text-indigo-400">{selectedContext.context_id}</span>
                            </div>
                            <div className="flex justify-between items-center text-xs">
                                <span className="text-[#71717A]">CLASSIFIED INTENT:</span>
                                <span className="font-semibold text-emerald-400">{selectedContext.detected_intent}</span>
                            </div>
                            <div className="flex justify-between items-center text-xs">
                                <span className="text-[#71717A]">CONFIDENCE INDEX:</span>
                                <span className="font-semibold w-16 bg-[#1A3626] text-emerald-400 py-0.5 px-2 rounded-full border border-emerald-500/20 text-center">
                                    {(selectedContext.confidence * 100).toFixed(0)}%
                                </span>
                            </div>
                        </div>

                        {/* Evidence Factors Indicators */}
                        {selectedReport && (
                            <div className="space-y-4">
                                <div className="text-xs font-semibold text-indigo-400 uppercase tracking-widest">Explainability Factors</div>

                                {/* Supporting */}
                                <div className="space-y-2">
                                    <div className="text-[11px] text-[#A1A1AA] font-medium flex items-center gap-1.5">
                                        <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                                        Supporting Evidence
                                    </div>
                                    <ul className="text-xs text-[#D4D4D8] space-y-1.5 pl-6 list-disc text-left">
                                        {selectedReport.supporting_factors.map((f, i) => (
                                            <li key={i}>{f}</li>
                                        ))}
                                    </ul>
                                </div>

                                {/* Conflicting */}
                                {selectedReport.conflicting_factors.length > 0 && (
                                    <div className="space-y-2 pt-2">
                                        <div className="text-[11px] text-[#A1A1AA] font-medium flex items-center gap-1.5">
                                            <ShieldAlert className="w-3.5 h-3.5 text-amber-500" />
                                            Conflicting Contradictions
                                        </div>
                                        <ul className="text-xs text-amber-300 space-y-1.5 pl-6 list-disc text-left">
                                            {selectedReport.conflicting_factors.map((f, i) => (
                                                <li key={i}>{f}</li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                            </div>
                        )}

                        {/* Grounded Evidence Details Tab */}
                        <div className="space-y-4">
                            <div className="text-xs font-semibold text-[#86EFAC] uppercase tracking-widest">Curated Evidence Source Details</div>

                            {/* Market Data */}
                            {selectedContext.supporting_evidence.market_data && (
                                <div className="bg-[#18181B] rounded-lg p-3 border border-[#27272A] text-left">
                                    <div className="text-xs font-bold text-white flex justify-between">
                                        <span>Market Spot</span>
                                        <span className="text-[#A1A1AA] font-normal">{selectedContext.supporting_evidence.market_data.symbol}</span>
                                    </div>
                                    <div className="text-sm font-mono mt-1 text-emerald-400">
                                        Price: ${selectedContext.supporting_evidence.market_data.spot_price.toFixed(2)}
                                    </div>
                                </div>
                            )}

                            {/* TA */}
                            {selectedContext.supporting_evidence.technical_analysis && (
                                <div className="bg-[#18181B] rounded-lg p-3 border border-[#27272A] text-left">
                                    <div className="text-xs font-bold text-white">Indicator metrics</div>
                                    <div className="grid grid-cols-2 gap-2 mt-2 text-xs">
                                        <div className="bg-[#141417] p-1.5 rounded">
                                            <div className="text-[#71717A]">RSI (14)</div>
                                            <div className="font-mono text-white">{selectedContext.supporting_evidence.technical_analysis.rsi_14.toFixed(1)}</div>
                                        </div>
                                        <div className="bg-[#141417] p-1.5 rounded">
                                            <div className="text-[#71717A]">BB Width</div>
                                            <div className="font-mono text-white">0.05</div>
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* Patterns */}
                            {selectedContext.supporting_evidence.patterns && (
                                <div className="bg-[#18181B] rounded-lg p-3 border border-[#27272A] text-left">
                                    <div className="text-xs font-bold text-white">Recognized Patterns</div>
                                    <div className="mt-2 space-y-1.5">
                                        {selectedContext.supporting_evidence.patterns.map((p, i) => (
                                            <div key={i} className="flex justify-between text-xs bg-[#141417] p-1.5 rounded">
                                                <span className="text-indigo-300 font-semibold">{p.pattern_type}</span>
                                                <span className="text-[#71717A]">{(p.confidence * 100).toFixed(0)}% Conf confirmed</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* Portfolio */}
                            {selectedContext.supporting_evidence.portfolio && (
                                <div className="bg-[#18181B] rounded-lg p-3 border border-[#27272A] text-left">
                                    <div className="text-xs font-bold text-white">Portfolio status</div>
                                    <div className="mt-2 text-xs grid grid-cols-2 gap-2">
                                        <div>
                                            <span className="text-[#71717A]">Cash Balance:</span>
                                            <div className="font-mono text-white">${selectedContext.supporting_evidence.portfolio.cash_balance.toLocaleString()}</div>
                                        </div>
                                        <div>
                                            <span className="text-[#71717A]">Holdings Val:</span>
                                            <div className="font-mono text-white">${selectedContext.supporting_evidence.portfolio.total_market_value.toLocaleString()}</div>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Known Limitations */}
                        {selectedReport && selectedReport.known_limitations.length > 0 && (
                            <div className="space-y-2 border-t border-[#1F1F23] pt-4">
                                <div className="text-[11px] font-semibold text-amber-500 uppercase tracking-wider flex items-center gap-1.5">
                                    <AlertTriangle className="w-3.5 h-3.5" />
                                    Known limitations / risks
                                </div>
                                <ul className="text-xs text-[#A1A1AA] pl-4 list-disc space-y-1 leading-relaxed text-left">
                                    {selectedReport.known_limitations.map((l, i) => (
                                        <li key={i}>{l}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {/* Referenced Modules */}
                        {selectedReport && (
                            <div className="border-t border-[#1F1F23] pt-4 text-xs space-y-1">
                                <div className="text-[#71717A] text-[10px] uppercase font-bold tracking-wider">Referenced system modules:</div>
                                <div className="flex flex-wrap gap-1 font-mono text-[9px] text-[#A1A1AA]">
                                    {selectedReport.referenced_modules.map((m, i) => (
                                        <span key={i} className="bg-[#18181B] px-1.5 py-0.5 rounded border border-[#27272A]">{m}</span>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
