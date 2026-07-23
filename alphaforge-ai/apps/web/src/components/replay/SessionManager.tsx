'use client';

import React, { useState } from 'react';
import { Layers, Plus, RotateCcw, Calendar, Play } from 'lucide-react';

interface ReplaySession {
    id: string;
    name: string;
    workspace_id: string;
    start_time: string;
    end_time: string;
    speed: number;
    status: string;
    virtual_time?: string;
}

interface SessionManagerProps {
    sessions: ReplaySession[];
    activeSessionId: string | null;
    onCreateSession: (name: string, symbol: string, startTime: string, endTime: string) => Promise<void>;
    onSwitchSession: (id: string) => void;
}

export function SessionManager({
    sessions,
    activeSessionId,
    onCreateSession,
    onSwitchSession
}: SessionManagerProps) {
    const [name, setName] = useState('');
    const [symbol, setSymbol] = useState('NIFTY');
    const [start, setStart] = useState('2026-07-21T09:00:00');
    const [end, setEnd] = useState('2026-07-21T15:30:00');
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [loadingCreate, setLoadingCreate] = useState(false);

    const handleCreate = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!name.trim()) return;
        setLoadingCreate(true);
        try {
            // Convert simple local input times to ISO strings including timezones
            const startISO = new Date(start).toISOString();
            const endISO = new Date(end).toISOString();
            await onCreateSession(name, symbol, startISO, endISO);
            setName('');
            setIsCreateOpen(false);
        } finally {
            setLoadingCreate(false);
        }
    };

    return (
        <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl space-y-4">
            <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                    <Layers className="w-4 h-4 text-indigo-400" />
                    Market Replay Sessions
                </h3>
                <button
                    onClick={() => setIsCreateOpen(!isCreateOpen)}
                    className="flex items-center gap-1 text-xs px-2.5 py-1.5 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-400 font-medium rounded-lg transition border border-indigo-500/20 cursor-pointer"
                >
                    <Plus className="w-3.5 h-3.5" />
                    New Session Template
                </button>
            </div>

            {isCreateOpen && (
                <form onSubmit={handleCreate} className="p-4 bg-slate-950/60 border border-slate-800/60 rounded-xl space-y-4">
                    <div className="grid grid-cols-2 gap-3">
                        <div className="space-y-1.5">
                            <label className="text-[10px] font-semibold text-slate-400">Session Name</label>
                            <input
                                type="text"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                                placeholder="E.g., RELIANCE Earnings Replay"
                                required
                                className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-250 placeholder-slate-700 outline-none text-xs"
                            />
                        </div>
                        <div className="space-y-1.5">
                            <label className="text-[10px] font-semibold text-slate-400">Asset Symbol</label>
                            <input
                                type="text"
                                value={symbol}
                                onChange={(e) => setSymbol(e.target.value)}
                                placeholder="E.g., RELIANCE"
                                required
                                className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-250 placeholder-slate-700 outline-none text-xs"
                            />
                        </div>
                        <div className="space-y-1.5">
                            <label className="text-[10px] font-semibold text-slate-400">Start Time</label>
                            <input
                                type="datetime-local"
                                value={start}
                                onChange={(e) => setStart(e.target.value)}
                                required
                                className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-250 outline-none text-xs"
                            />
                        </div>
                        <div className="space-y-1.5">
                            <label className="text-[10px] font-semibold text-slate-400">End Time</label>
                            <input
                                type="datetime-local"
                                value={end}
                                onChange={(e) => setEnd(e.target.value)}
                                required
                                className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-250 outline-none text-xs"
                            />
                        </div>
                    </div>

                    <div className="flex gap-2 justify-end">
                        <button
                            type="button"
                            onClick={() => setIsCreateOpen(false)}
                            className="px-3 py-1.5 text-xs text-slate-400 hover:text-slate-200 cursor-pointer"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={loadingCreate}
                            className="px-4 py-1.5 bg-indigo-650 hover:bg-indigo-650 text-white rounded-lg text-xs font-semibold cursor-pointer disabled:opacity-50"
                        >
                            Create Session
                        </button>
                    </div>
                </form>
            )}

            <div className="space-y-2">
                {sessions.map((sess) => {
                    const isActive = activeSessionId === sess.id;
                    return (
                        <div
                            key={sess.id}
                            className={`p-4 rounded-xl border transition flex justify-between items-center ${isActive
                                ? 'bg-gradient-to-r from-indigo-950/30 to-slate-900 border-indigo-500/40'
                                : 'bg-slate-950/20 border-slate-850 hover:bg-slate-900/30'
                                }`}
                        >
                            <div className="space-y-1 text-slate-350">
                                <div className="text-xs font-bold flex items-center gap-1.5">
                                    {sess.name}
                                    <span className={`px-1.5 py-0.5 rounded text-[8px] font-bold uppercase ${sess.status === 'playing'
                                        ? 'bg-emerald-500/10 text-emerald-450 border border-emerald-500/20'
                                        : 'bg-slate-800/80 text-slate-500 border border-slate-700/50'
                                        }`}>
                                        {sess.status}
                                    </span>
                                </div>
                                <div className="text-[10px] text-slate-500 flex items-center gap-1 font-mono">
                                    <Calendar className="w-3 h-3 text-slate-500" />
                                    {new Date(sess.start_time).toLocaleDateString()} {"to"} {sess.speed}x speed
                                </div>
                            </div>

                            {!isActive && (
                                <button
                                    onClick={() => onSwitchSession(sess.id)}
                                    className="text-[10px] font-bold px-2.5 py-1.5 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-400 rounded-lg transition border border-indigo-500/10 hover:border-indigo-500/20 flex items-center gap-1 cursor-pointer"
                                >
                                    <Play className="w-3 h-3" />
                                    Launch Replay
                                </button>
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
