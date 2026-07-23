'use client';

import React, { useState, useEffect } from 'react';
import {
    Activity,
    Brain,
    CheckCircle,
    Target,
    BookOpen,
    Award,
    TrendingUp,
    AlertTriangle,
    Layers,
    Smile,
    Plus,
    Send,
    Camera,
    RefreshCw,
    Flame,
    Zap
} from 'lucide-react';

interface Snapshot {
    trading_discipline_score: number;
    risk_management_score: number;
    entry_quality_score: number;
    exit_quality_score: number;
    position_sizing_score: number;
    emotional_stability_score: number;
    behavioral_patterns_detected: string[];
    top_strengths: string[];
    improvement_opportunities: string[];
    recommended_learning_topics: string[];
    coaching_summary: string;
    progress_trend: string;
}

interface Journal {
    id: string;
    created_at: string;
    reason_for_entry: string;
    reason_for_exit: string;
    emotional_state: string;
    lessons_learned: string;
    ai_commentary: string;
}

interface Habit {
    id: string;
    habit_name: string;
    frequency: string;
    current_streak: number;
    last_completed: string | null;
}

interface Goal {
    id: string;
    goal_name: string;
    category: string;
    target_value: number;
    current_value: number;
    timeframe: string;
    status: string;
}

export default function CoachPage() {
    const [userId] = useState<string>("00000000-0000-0000-0000-000000000001");
    const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
    const [journals, setJournals] = useState<Journal[]>([]);
    const [habits, setHabits] = useState<Habit[]>([]);
    const [goals, setGoals] = useState<Goal[]>([]);
    const [loading, setLoading] = useState<boolean>(true);
    const [recalculating, setRecalculating] = useState<boolean>(false);
    const [tab, setTab] = useState<'overview' | 'journal' | 'habits' | 'goals' | 'learning'>('overview');

    // Journal form state
    const [entryReason, setEntryReason] = useState("");
    const [exitReason, setExitReason] = useState("");
    const [emotion, setEmotion] = useState("Greed");
    const [lessons, setLessons] = useState("");
    const [notes, setNotes] = useState("");
    const [submittingJournal, setSubmittingJournal] = useState(false);

    // New goal state
    const [goalName, setGoalName] = useState("");
    const [goalCategory, setGoalCategory] = useState("RISK");
    const [goalTarget, setGoalTarget] = useState(100);

    useEffect(() => {
        fetchSnapshot();
        fetchSecondaryData();
        connectWebSocket();
    }, []);

    const fetchSnapshot = async () => {
        try {
            const res = await fetch(`/api/coach/snapshot?user_id=${userId}`);
            if (res.ok) {
                const data = await res.json();
                setSnapshot(data);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const fetchSecondaryData = async () => {
        try {
            const resJ = await fetch(`/api/coach/journal?user_id=${userId}`);
            if (resJ.ok) setJournals(await resJ.json());

            const resH = await fetch(`/api/coach/habits?user_id=${userId}`);
            if (resH.ok) setHabits(await resH.json());

            const resG = await fetch(`/api/coach/goals?user_id=${userId}`);
            if (resG.ok) setGoals(await resG.json());
        } catch (e) {
            console.error(e);
        }
    };

    const connectWebSocket = () => {
        const wsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/api/dashboard/ws/${userId}`;
        const ws = new WebSocket(wsUrl);
        ws.onmessage = (event) => {
            try {
                const payload = JSON.parse(event.data);
                if (payload.event === "COACH_SNAPSHOT_UPDATED") {
                    setSnapshot(payload.data);
                    // Auto refresh other elements
                    fetchSecondaryData();
                }
            } catch (e) {
                console.error("Error parsing WS message:", e);
            }
        };
        return () => ws.close();
    };

    const triggerRecalc = async () => {
        setRecalculating(true);
        try {
            const res = await fetch(`/api/coach/snapshot/trigger`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_id: userId, period: "DAILY" })
            });
            if (res.ok) {
                const data = await res.json();
                setSnapshot(data.snapshot);
                fetchSecondaryData();
            }
        } catch (e) {
            console.error(e);
        } finally {
            setRecalculating(false);
        }
    };

    const submitJournal = async (e: React.FormEvent) => {
        e.preventDefault();
        setSubmittingJournal(true);
        try {
            const res = await fetch(`/api/coach/journal`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: userId,
                    reason_for_entry: entryReason,
                    reason_for_exit: exitReason,
                    emotional_state: emotion,
                    lessons_learned: lessons,
                    daily_notes: notes
                })
            });
            if (res.ok) {
                setEntryReason("");
                setExitReason("");
                setLessons("");
                setNotes("");
                fetchSecondaryData();
                triggerRecalc();
            }
        } catch (e) {
            console.error(e);
        } finally {
            setSubmittingJournal(false);
        }
    };

    const completeHabit = async (habitId: string) => {
        try {
            const res = await fetch(`/api/coach/habits/${habitId}/complete`, {
                method: 'POST'
            });
            if (res.ok) {
                fetchSecondaryData();
            }
        } catch (e) {
            console.error(e);
        }
    };

    const createGoal = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            const res = await fetch(`/api/coach/goals`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: userId,
                    goal_name: goalName,
                    category: goalCategory,
                    target_value: goalTarget
                })
            });
            if (res.ok) {
                setGoalName("");
                fetchSecondaryData();
            }
        } catch (e) {
            console.error(e);
        }
    };

    if (loading) {
        return (
            <div className="flex h-screen items-center justify-center bg-slate-950 text-white">
                <div className="flex flex-col items-center gap-3">
                    <RefreshCw className="h-8 w-8 animate-spin text-emerald-500" />
                    <p className="text-slate-400 font-medium">Assembling behavioral blueprints...</p>
                </div>
            </div>
        );
    }

    const scores = [
        { name: 'Discipline', val: snapshot?.trading_discipline_score ?? 75, color: 'from-emerald-500 to-teal-400' },
        { name: 'Risk Control', val: snapshot?.risk_management_score ?? 80, color: 'from-blue-500 to-indigo-400' },
        { name: 'Entry Quality', val: snapshot?.entry_quality_score ?? 78, color: 'from-purple-500 to-violet-400' },
        { name: 'Exit Quality', val: snapshot?.exit_quality_score ?? 72, color: 'from-fuchsia-500 to-pink-400' },
        { name: 'Sizing Accuracy', val: snapshot?.position_sizing_score ?? 85, color: 'from-orange-500 to-amber-400' },
        { name: 'Emotional Stability', val: snapshot?.emotional_stability_score ?? 82, color: 'from-rose-500 to-red-400' },
    ];

    return (
        <div className="min-h-screen bg-slate-950 text-slate-100 p-8 font-sans">
            {/* Header */}
            <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center justify-between border-b border-slate-900 pb-6 mb-8 gap-4">
                <div>
                    <h1 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-400">
                        Personal AI Coach & Behavioral Control
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Continuous behavioral inspection, psychological profiling, and progress optimization.
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={triggerRecalc}
                        disabled={recalculating}
                        className="flex items-center gap-2 bg-slate-900 hover:bg-slate-800 text-sm py-2 px-4 rounded-lg font-semibold border border-slate-850 hover:border-slate-800 transition active:scale-95"
                    >
                        <RefreshCw className={`h-4 w-4 ${recalculating ? 'animate-spin text-emerald-500' : ''}`} />
                        Re-Analyze Trades
                    </button>
                    <div className="flex bg-slate-900 p-1 rounded-lg border border-slate-850">
                        {(['overview', 'journal', 'habits', 'goals', 'learning'] as const).map((t) => (
                            <button
                                key={t}
                                onClick={() => setTab(t)}
                                className={`text-xs py-1.5 px-3 rounded-md font-semibold transition capitalize ${tab === t ? 'bg-gradient-to-r from-emerald-500 to-teal-500 text-white shadow-md shadow-emerald-500/20' : 'text-slate-400 hover:text-white'
                                    }`}
                            >
                                {t}
                            </button>
                        ))}
                    </div>
                </div>
            </div>

            <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-8">

                {/* LEFT COLUMN: Overview */}
                {tab === 'overview' && (
                    <>
                        {/* Dashboard Snapshot Metrics Grid */}
                        <div className="lg:col-span-12 grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                            {scores.map((s, idx) => (
                                <div key={idx} className="bg-slate-900/50 rounded-xl p-4 border border-slate-900 hover:border-slate-850 hover:shadow-lg transition relative overflow-hidden group">
                                    <div className={`absolute top-0 left-0 w-2 h-full bg-gradient-to-b ${s.color}`} />
                                    <p className="text-xs font-semibold text-slate-400 group-hover:text-slate-200 transition">{s.name}</p>
                                    <p className="text-2xl font-black mt-2 tracking-tight">{s.val}%</p>
                                    <div className="w-full bg-slate-950 h-1 rounded-full mt-3 overflow-hidden">
                                        <div className={`h-full bg-gradient-to-r ${s.color}`} style={{ width: `${s.val}%` }} />
                                    </div>
                                </div>
                            ))}
                        </div>

                        {/* AI Coaching Panel */}
                        <div className="lg:col-span-8 flex flex-col gap-6">
                            {/* Daily AI commentary card */}
                            <div className="bg-gradient-to-br from-slate-900 to-slate-925 rounded-2xl p-6 border border-slate-850 shadow-xl relative overflow-hidden">
                                <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/5 blur-[120px] rounded-full pointer-events-none" />
                                <div className="flex items-center gap-3 border-b border-slate-850/60 pb-3 mb-4">
                                    <Brain className="h-6 w-6 text-emerald-400 animate-pulse" />
                                    <h3 className="font-extrabold text-lg">AI Performance Commentary</h3>
                                </div>
                                <p className="text-slate-300 text-sm leading-relaxed italic">
                                    "{snapshot?.coaching_summary}"
                                </p>
                                <div className="mt-4 flex items-center gap-2 bg-slate-950/60 rounded-lg p-3 border border-slate-900 text-xs">
                                    <TrendingUp className="h-4 w-4 text-emerald-400 shrink-0" />
                                    <span className="text-slate-400 font-bold uppercase tracking-wider mr-1">Trend:</span>
                                    <span className="text-slate-300">{snapshot?.progress_trend}</span>
                                </div>
                            </div>

                            {/* Behavioral Patterns Card */}
                            <div className="bg-slate-900/40 rounded-2xl p-6 border border-slate-900">
                                <h3 className="font-extrabold text-md flex items-center gap-2 mb-4">
                                    <Layers className="h-4 w-4 text-cyan-400" />
                                    Active Psychological Pitfalls & Patterns
                                </h3>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                    {snapshot?.behavioral_patterns_detected.map((pattern, idx) => (
                                        <div key={idx} className="flex items-start gap-2.5 bg-slate-950/40 p-3 rounded-xl border border-slate-900/80 text-xs">
                                            {pattern.includes("Mistake") || pattern.includes("Overtrading") ? (
                                                <AlertTriangle className="h-4 w-4 text-rose-500 shrink-0" />
                                            ) : (
                                                <Award className="h-4 w-4 text-emerald-500 shrink-0" />
                                            )}
                                            <span className="text-slate-300 font-medium leading-relaxed">{pattern}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* Strengths and Opportunities */}
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="bg-slate-900/60 rounded-xl p-5 border border-slate-900">
                                    <h4 className="font-bold text-sm text-emerald-400 mb-3 flex items-center gap-2">
                                        <CheckCircle className="h-4 w-4" /> Top Strengths
                                    </h4>
                                    <ul className="space-y-2">
                                        {snapshot?.top_strengths.map((str, idx) => (
                                            <li key={idx} className="text-xs text-slate-350 list-disc list-inside leading-relaxed">{str}</li>
                                        ))}
                                    </ul>
                                </div>

                                <div className="bg-slate-900/60 rounded-xl p-5 border border-slate-900">
                                    <h4 className="font-bold text-sm text-rose-450 mb-3 flex items-center gap-2">
                                        <Zap className="h-4 w-4 text-orange-400" /> Opportunities to Improve
                                    </h4>
                                    <ul className="space-y-2">
                                        {snapshot?.improvement_opportunities.map((opp, idx) => (
                                            <li key={idx} className="text-xs text-slate-350 list-disc list-inside leading-relaxed">{opp}</li>
                                        ))}
                                    </ul>
                                </div>
                            </div>
                        </div>

                        {/* RIGHT COLUMN: Sidebar Quick Widgets */}
                        <div className="lg:col-span-4 flex flex-col gap-6">

                            {/* Daily Habit Streak checklist */}
                            <div className="bg-slate-900/60 rounded-2xl p-5 border border-slate-900">
                                <div className="flex items-center justify-between mb-4 border-b border-slate-850 pb-2">
                                    <h4 className="font-extrabold text-sm flex items-center gap-2">
                                        <Flame className="h-4 w-4 text-orange-500" /> Tracked Habits
                                    </h4>
                                    <span className="text-[10px] text-slate-450 font-bold bg-slate-950 px-2 py-0.5 rounded-full uppercase">Streak Mode</span>
                                </div>
                                <div className="space-y-3">
                                    {habits.slice(0, 3).map((h) => (
                                        <div key={h.id} className="flex items-center justify-between bg-slate-950/40 p-2.5 rounded-lg border border-slate-900">
                                            <div className="flex flex-col">
                                                <span className="text-xs font-semibold text-slate-200">{h.habit_name}</span>
                                                <span className="text-[9px] text-slate-500">Streak: {h.current_streak} days</span>
                                            </div>
                                            <button
                                                onClick={() => completeHabit(h.id)}
                                                className="bg-emerald-500/10 hover:bg-emerald-500/25 border border-emerald-500/20 text-emerald-400 hover:text-white transition p-1.5 rounded-md hover:scale-105 active:scale-95"
                                            >
                                                <CheckCircle className="h-3.5 w-3.5" />
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* Goal Progress checklist */}
                            <div className="bg-slate-900/60 rounded-2xl p-5 border border-slate-900">
                                <h4 className="font-extrabold text-sm flex items-center gap-2 mb-4 border-b border-slate-850 pb-2">
                                    <Target className="h-4 w-4 text-blue-500" /> Active Goals
                                </h4>
                                <div className="space-y-4">
                                    {goals.slice(0, 2).map((g) => {
                                        const pct = Math.min(100, Math.round((g.current_value / g.target_value) * 100));
                                        return (
                                            <div key={g.id} className="flex flex-col bg-slate-950/30 p-2.5 rounded-xl border border-slate-900">
                                                <div className="flex justify-between items-center text-xs">
                                                    <span className="font-semibold text-slate-350 limit-text">{g.goal_name}</span>
                                                    <span className="text-[10px] text-slate-500">{pct}%</span>
                                                </div>
                                                <div className="w-full bg-slate-950 h-1.5 rounded-full mt-2 overflow-hidden border border-slate-900">
                                                    <div className="h-full bg-gradient-to-r from-blue-500 to-indigo-500" style={{ width: `${pct}%` }} />
                                                </div>
                                            </div>
                                        );
                                    })}
                                </div>
                            </div>
                        </div>
                    </>
                )}

                {/* JOURNAL TAB */}
                {tab === 'journal' && (
                    <div className="lg:col-span-12 grid grid-cols-1 lg:grid-cols-12 gap-8">
                        <div className="lg:col-span-5 bg-slate-900/40 p-6 rounded-2xl border border-slate-900">
                            <h3 className="font-extrabold text-lg flex items-center gap-2 mb-4 border-b border-slate-850 pb-3">
                                <Smile className="h-5 w-5 text-indigo-400" /> Log Qualitative Journal
                            </h3>
                            <form onSubmit={submitJournal} className="space-y-4">
                                <div>
                                    <label className="text-xs text-slate-400 font-bold block mb-1">Reason for Entry</label>
                                    <textarea
                                        rows={2}
                                        value={entryReason}
                                        onChange={(e) => setEntryReason(e.target.value)}
                                        placeholder="e.g. Price broke past key 88 SMA resistance with volume confirmation"
                                        className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2.5 text-xs text-slate-205 focus:outline-none focus:border-indigo-500"
                                    />
                                </div>
                                <div>
                                    <label className="text-xs text-slate-400 font-bold block mb-1">Reason for Exit</label>
                                    <textarea
                                        rows={2}
                                        value={exitReason}
                                        onChange={(e) => setExitReason(e.target.value)}
                                        placeholder="e.g. Trailing stop-loss hitting near peak resistance zone"
                                        className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2.5 text-xs text-slate-205 focus:outline-none focus:border-indigo-500"
                                    />
                                </div>
                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label className="text-xs text-slate-400 font-bold block mb-1">Emotional State</label>
                                        <select
                                            value={emotion}
                                            onChange={(e) => setEmotion(e.target.value)}
                                            className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2 text-xs text-slate-205 focus:outline-none focus:border-indigo-500"
                                        >
                                            <option value="Fear">Fear</option>
                                            <option value="Greed">Greed</option>
                                            <option value="FOMO">FOMO</option>
                                            <option value="Revenge Trading">Revenge Trading</option>
                                            <option value="Overconfidence">Overconfidence</option>
                                            <option value="Loss Aversion">Loss Aversion</option>
                                            <option value="Confirmation Bias">Confirmation Bias</option>
                                            <option value="Emotional Trading">Emotional Trading</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label className="text-xs text-slate-400 font-bold block mb-1">Attach Screenshot</label>
                                        <button
                                            type="button"
                                            className="w-full flex items-center justify-center gap-2 bg-slate-950 hover:bg-slate-900 border border-slate-850 hover:border-slate-800 rounded-lg p-2 text-xs text-slate-400 transition"
                                        >
                                            <Camera className="h-4 w-4" /> Mock Upload
                                        </button>
                                    </div>
                                </div>
                                <div>
                                    <label className="text-xs text-slate-400 font-bold block mb-1">Lessons Learned</label>
                                    <textarea
                                        rows={2}
                                        value={lessons}
                                        onChange={(e) => setLessons(e.target.value)}
                                        placeholder="e.g. Don't chase early spikes, wait for candle closure..."
                                        className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2.5 text-xs text-slate-205 focus:outline-none focus:border-indigo-500"
                                    />
                                </div>
                                <button
                                    type="submit"
                                    disabled={submittingJournal}
                                    className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-bold py-2.5 px-4 rounded-lg button shadow hover:shadow-lg transition active:scale-98"
                                >
                                    <Send className="h-4 w-4" /> Save Entry
                                </button>
                            </form>
                        </div>

                        <div className="lg:col-span-7 flex flex-col gap-4">
                            <h3 className="font-extrabold text-lg">Historical Trading Journals</h3>
                            <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
                                {journals.map((journal) => (
                                    <div key={journal.id} className="bg-slate-900/40 rounded-xl p-5 border border-slate-900 relative shadow-sm">
                                        <div className="flex justify-between items-center border-b border-slate-850 pb-2 mb-2">
                                            <span className="text-xs font-bold text-emerald-450 bg-emerald-500/10 px-2 py-0.5 rounded-full">{journal.emotional_state}</span>
                                            <span className="text-[10px] text-slate-500">{new Date(journal.created_at).toLocaleDateString()}</span>
                                        </div>
                                        <div className="grid grid-cols-2 gap-4 text-xs text-slate-300">
                                            <div>
                                                <span className="font-bold text-slate-400">Entry Setup:</span>
                                                <p className="mt-1 leading-normal">{journal.reason_for_entry || "N/A"}</p>
                                            </div>
                                            <div>
                                                <span className="font-bold text-slate-400">Exit Setup:</span>
                                                <p className="mt-1 leading-normal">{journal.reason_for_exit || "N/A"}</p>
                                            </div>
                                        </div>
                                        {journal.lessons_learned && (
                                            <div className="mt-3 bg-slate-950/50 p-2 border border-slate-900/40 rounded-lg text-xs">
                                                <span className="font-bold text-slate-450">Lessons learned:</span>
                                                <p className="mt-0.5 text-slate-350">{journal.lessons_learned}</p>
                                            </div>
                                        )}
                                        <div className="mt-3 border-t border-slate-850/50 pt-2.5 flex items-start gap-2 text-xs">
                                            <Brain className="h-4 w-4 text-purple-400 shrink-0 mt-0.5" />
                                            <div>
                                                <span className="font-bold text-purple-400 uppercase tracking-widest text-[9px]">AI Commentary</span>
                                                <p className="text-slate-350 italic mt-0.5">"{journal.ai_commentary || 'No advice generated.'}"</p>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                {/* HABITS TAB */}
                {tab === 'habits' && (
                    <div className="lg:col-span-12 space-y-6">
                        <div className="flex justify-between items-center border-b border-slate-900 pb-2">
                            <h3 className="font-extrabold text-lg">Habit Tracker & Streak Checklist</h3>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                            {habits.map((h) => (
                                <div key={h.id} className="bg-slate-900/40 border border-slate-900 rounded-xl p-5 flex flex-col justify-between shadow">
                                    <div>
                                        <div className="flex justify-between items-start">
                                            <span className="text-[10px] text-slate-500 font-bold bg-slate-950 px-2 py-0.5 rounded-full">{h.frequency}</span>
                                            <div className="flex items-center gap-1 text-orange-400">
                                                <Flame className="h-4 w-4" />
                                                <span className="text-xs font-black">{h.current_streak}</span>
                                            </div>
                                        </div>
                                        <h4 className="font-bold text-sm text-slate-200 mt-3">{h.habit_name}</h4>
                                    </div>
                                    <button
                                        onClick={() => completeHabit(h.id)}
                                        className="w-full flex items-center justify-center gap-1.5 bg-emerald-500/10 hover:bg-emerald-500 text-emerald-450 hover:text-white font-bold py-2 mt-4 px-3 rounded-lg border border-emerald-500/10 hover:border-emerald-500 transition text-xs active:scale-95"
                                    >
                                        <CheckCircle className="h-4 w-4" /> Record Completion
                                    </button>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* GOALS TAB */}
                {tab === 'goals' && (
                    <div className="lg:col-span-12 grid grid-cols-1 lg:grid-cols-12 gap-8">
                        <div className="lg:col-span-4 bg-slate-900/40 p-6 rounded-2xl border border-slate-900">
                            <h3 className="font-extrabold text-md border-b border-slate-850 pb-2 mb-4">Set Behavioral Goal</h3>
                            <form onSubmit={createGoal} className="space-y-4">
                                <div>
                                    <label className="text-xs text-slate-400 font-bold block mb-1">Goal Name</label>
                                    <input
                                        type="text"
                                        value={goalName}
                                        onChange={(e) => setGoalName(e.target.value)}
                                        placeholder="e.g. Set stop orders on all trades"
                                        className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2.5 text-xs focus:outline-none"
                                        required
                                    />
                                </div>
                                <div>
                                    <label className="text-xs text-slate-400 font-bold block mb-1">Goal Category</label>
                                    <select
                                        value={goalCategory}
                                        onChange={(e) => setGoalCategory(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2 focus:outline-none text-xs"
                                    >
                                        <option value="PROFIT">PROFIT</option>
                                        <option value="RISK">RISK</option>
                                        <option value="CONSISTENCY">CONSISTENCY</option>
                                        <option value="LEARNING">LEARNING</option>
                                        <option value="HABIT">HABIT</option>
                                    </select>
                                </div>
                                <div>
                                    <label className="text-xs text-slate-400 font-bold block mb-1">Target Value</label>
                                    <input
                                        type="number"
                                        value={goalTarget}
                                        onChange={(e) => setGoalTarget(Number(e.target.value))}
                                        className="w-full bg-slate-950 border border-slate-850 rounded-lg p-2 text-xs focus:outline-none"
                                        required
                                    />
                                </div>
                                <button
                                    type="submit"
                                    className="w-full flex items-center justify-center gap-1.5 bg-gradient-to-r from-emerald-500 to-indigo-500 text-white font-bold py-2 px-4 rounded-lg button shadow hover:shadow-lg transition transition-all"
                                >
                                    <Plus className="h-4 w-4" /> Add Goal
                                </button>
                            </form>
                        </div>

                        <div className="lg:col-span-8 space-y-4">
                            <h3 className="font-extrabold text-lg">Goal Checklist</h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {goals.map((g) => {
                                    const pct = Math.min(100, Math.round((g.current_value / g.target_value) * 100));
                                    return (
                                        <div key={g.id} className="bg-slate-900/40 border border-slate-900 rounded-xl p-5 shadow flex flex-col justify-between">
                                            <div>
                                                <div className="flex justify-between items-center text-xs">
                                                    <span className="text-[10px] text-slate-500 font-bold bg-slate-950 px-2 py-0.5 rounded-full">{g.category}</span>
                                                    <span className="text-emerald-450 font-bold text-xs">{g.status}</span>
                                                </div>
                                                <h4 className="font-bold text-sm mt-3 text-slate-205">{g.goal_name}</h4>
                                                <span className="text-[11px] text-slate-450 block mt-1">Target: {g.target_value} ({g.timeframe})</span>
                                            </div>
                                            <div className="mt-4">
                                                <div className="flex justify-between text-xs text-slate-400 mb-1">
                                                    <span>Complete: {g.current_value}</span>
                                                    <span>{pct}%</span>
                                                </div>
                                                <div className="w-full bg-slate-950 h-2 rounded-full overflow-hidden border border-slate-900">
                                                    <div className="h-full bg-gradient-to-r from-emerald-400 to-blue-500" style={{ width: `${pct}%` }} />
                                                </div>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    </div>
                )}

                {/* LEARNING TAB */}
                {tab === 'learning' && (
                    <div className="lg:col-span-12 space-y-6">
                        <h3 className="font-extrabold text-lg">Personalized Course Recommendations</h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                            {snapshot?.recommended_learning_topics.map((topic, idx) => (
                                <div key={idx} className="bg-slate-900/40 border border-slate-900 rounded-xl p-5 hover:border-slate-800 transition flex flex-col justify-between shadow relative overflow-hidden group">
                                    <div className="absolute top-0 right-0 w-24 h-24 bg-indigo-500/5 blur-[50px] rounded-full pointer-events-none" />
                                    <div>
                                        <span className="text-[9px] text-cyan-400 bg-cyan-950 px-2 py-0.5 rounded-full font-bold uppercase">Learning Resource</span>
                                        <h4 className="font-bold text-sm tracking-tight text-slate-200 mt-3 group-hover:text-cyan-400 transition">{topic}</h4>
                                        <p className="text-xs text-slate-400 mt-2 leading-relaxed">
                                            Custom suggested topic matching your recent scores in risk management and discipline quality parameters.
                                        </p>
                                    </div>
                                    <button className="w-full flex items-center justify-center gap-2 bg-slate-950 hover:bg-slate-900 border border-slate-850 hover:border-slate-800 text-slate-300 font-bold py-2 mt-5 px-4 rounded-lg button text-xs transition active:scale-95">
                                        <BookOpen className="h-4 w-4" /> Start Reading
                                    </button>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
