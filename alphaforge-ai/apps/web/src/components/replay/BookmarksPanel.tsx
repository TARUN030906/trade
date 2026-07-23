'use client';

import React, { useState } from 'react';
import { Bookmark as BookmarkIcon, Plus, ShieldAlert, GitBranch, RefreshCw, Layers } from 'lucide-react';

interface Bookmark {
    id: string;
    name: string;
    description?: string;
    timestamp: string;
}

interface Checkpoint {
    checkpoint_id: string;
    virtual_timestamp: string;
    playback_speed: number;
}

interface BookmarksPanelProps {
    bookmarks: Bookmark[];
    checkpoints: Checkpoint[];
    currentTime: string;
    onCreateBookmark: (name: string, description: string) => Promise<void>;
    onSeekBookmark: (timestamp: string) => void;
    onCreateCheckpoint: () => Promise<void>;
    onRestoreCheckpoint: (checkpointId: string) => Promise<void>;
    onBranchSession: (checkpointId: string, branchName: string) => Promise<void>;
}

export function BookmarksPanel({
    bookmarks,
    checkpoints,
    currentTime,
    onCreateBookmark,
    onSeekBookmark,
    onCreateCheckpoint,
    onRestoreCheckpoint,
    onBranchSession
}: BookmarksPanelProps) {
    const [name, setName] = useState('');
    const [desc, setDesc] = useState('');
    const [branchName, setBranchName] = useState('');
    const [selectedCpForBranch, setSelectedCpForBranch] = useState<string | null>(null);

    const [loadingBookmark, setLoadingBookmark] = useState(false);
    const [loadingCp, setLoadingCp] = useState(false);
    const [loadingRestore, setLoadingRestore] = useState<string | null>(null);
    const [loadingBranch, setLoadingBranch] = useState<string | null>(null);

    const handleCreateBookmark = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!name.trim()) return;
        setLoadingBookmark(true);
        try {
            await onCreateBookmark(name, desc);
            setName('');
            setDesc('');
        } finally {
            setLoadingBookmark(false);
        }
    };

    const handleCreateCheckpoint = async () => {
        setLoadingCp(true);
        try {
            await onCreateCheckpoint();
        } finally {
            setLoadingCp(false);
        }
    };

    const handleRestoreCheckpoint = async (id: string) => {
        setLoadingRestore(id);
        try {
            await onRestoreCheckpoint(id);
        } finally {
            setLoadingRestore(null);
        }
    };

    const handleBranch = async (id: string) => {
        if (!branchName.trim()) return;
        setLoadingBranch(id);
        try {
            await onBranchSession(id, branchName);
            setBranchName('');
            setSelectedCpForBranch(null);
        } finally {
            setLoadingBranch(null);
        }
    };

    return (
        <div className="space-y-6">
            {/* Bookmarks Section */}
            <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl">
                <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2 mb-4">
                    <BookmarkIcon className="w-4 h-4 text-indigo-400" />
                    Timeline Bookmarks
                </h3>

                <form onSubmit={handleCreateBookmark} className="mb-4 space-y-2 p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
                    <input
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="Bookmark name..."
                        required
                        className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-205 placeholder-slate-700 outline-none text-xs"
                    />
                    <input
                        type="text"
                        value={desc}
                        onChange={(e) => setDesc(e.target.value)}
                        placeholder="Short description (optional)..."
                        className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-205 placeholder-slate-700 outline-none text-xs"
                    />
                    <button
                        type="submit"
                        disabled={loadingBookmark}
                        className="w-full py-1.5 bg-indigo-650 hover:bg-indigo-650 text-white rounded-lg text-xs font-semibold flex items-center justify-center gap-1 cursor-pointer disabled:opacity-50"
                    >
                        <Plus className="w-3.5 h-3.5" />
                        Add Bookmark at Current Time
                    </button>
                </form>

                <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
                    {bookmarks.length === 0 ? (
                        <div className="text-[10px] text-slate-500 text-center py-4">No bookmarks added yet.</div>
                    ) : (
                        bookmarks.map((bm) => (
                            <div
                                key={bm.id}
                                onClick={() => onSeekBookmark(bm.timestamp)}
                                className="p-2 border border-slate-800/40 hover:border-indigo-500/30 bg-slate-950/10 hover:bg-slate-900/30 rounded-lg cursor-pointer flex justify-between items-start transition"
                            >
                                <div className="space-y-0.5">
                                    <div className="text-xs font-semibold text-slate-300">{bm.name}</div>
                                    {bm.description && <div className="text-[10px] text-slate-500">{bm.description}</div>}
                                </div>
                                <span className="text-[9px] font-mono text-slate-450 bg-slate-900 px-1.5 py-0.5 rounded border border-slate-800/60">
                                    {new Date(bm.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                                </span>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Checkpoints & Branches Section */}
            <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl space-y-4">
                <div className="flex items-center justify-between">
                    <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                        <Layers className="w-4 h-4 text-emerald-400" />
                        Simulation Checkpoints
                    </h3>
                    <button
                        onClick={handleCreateCheckpoint}
                        disabled={loadingCp}
                        className="text-xs px-2.5 py-1.5 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 font-medium rounded-lg transition border border-emerald-500/20 cursor-pointer disabled:opacity-50"
                    >
                        Save Snapshot
                    </button>
                </div>

                <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                    {checkpoints.length === 0 ? (
                        <div className="text-[10px] text-slate-500 text-center py-4">No checkpoints captured yet.</div>
                    ) : (
                        checkpoints.map((cp) => (
                            <div
                                key={cp.checkpoint_id}
                                className="p-3 bg-slate-950/30 border border-slate-850 rounded-xl space-y-2"
                            >
                                <div className="flex justify-between items-start">
                                    <div className="space-y-0.5">
                                        <div className="text-xs font-bold text-slate-350">Checkpoint snapshot</div>
                                        <div className="text-[9px] font-mono text-slate-500">
                                            Time: {new Date(cp.virtual_timestamp).toLocaleString()}
                                        </div>
                                    </div>
                                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700/65 font-mono">
                                        {cp.playback_speed}x
                                    </span>
                                </div>

                                <div className="flex gap-2 justify-end">
                                    <button
                                        onClick={() => handleRestoreCheckpoint(cp.checkpoint_id)}
                                        disabled={loadingRestore === cp.checkpoint_id}
                                        className="px-2 py-1 text-[10px] font-semibold bg-slate-800 hover:bg-slate-750 text-slate-350 rounded border border-slate-700/40 flex items-center gap-1 cursor-pointer disabled:opacity-50"
                                    >
                                        {loadingRestore === cp.checkpoint_id ? (
                                            <RefreshCw className="w-2.5 h-2.5 animate-spin" />
                                        ) : (
                                            <ShieldAlert className="w-2.5 h-2.5" />
                                        )}
                                        Restore (rewind)
                                    </button>

                                    <button
                                        onClick={() => setSelectedCpForBranch(selectedCpForBranch === cp.checkpoint_id ? null : cp.checkpoint_id)}
                                        className="px-2 py-1 text-[10px] font-semibold bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-400 border border-indigo-500/20 rounded flex items-center gap-1 cursor-pointer"
                                    >
                                        <GitBranch className="w-2.5 h-2.5" />
                                        Branch Session
                                    </button>
                                </div>

                                {selectedCpForBranch === cp.checkpoint_id && (
                                    <div className="p-2.5 bg-slate-950 border border-slate-900 rounded-lg space-y-2 mt-2">
                                        <input
                                            type="text"
                                            value={branchName}
                                            onChange={(e) => setBranchName(e.target.value)}
                                            placeholder="Branched session name..."
                                            required
                                            className="w-full px-2 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded text-slate-205 placeholder-slate-700 outline-none text-xs"
                                        />
                                        <div className="flex gap-2 justify-end">
                                            <button
                                                type="button"
                                                onClick={() => setSelectedCpForBranch(null)}
                                                className="px-2 py-1 text-[10px] text-slate-400 hover:text-slate-250 cursor-pointer"
                                            >
                                                Cancel
                                            </button>
                                            <button
                                                type="button"
                                                onClick={() => handleBranch(cp.checkpoint_id)}
                                                disabled={loadingBranch === cp.checkpoint_id || !branchName.trim()}
                                                className="px-2.5 py-1 bg-indigo-650 text-white rounded text-[10px] font-bold flex items-center gap-1 cursor-pointer disabled:opacity-50"
                                            >
                                                {loadingBranch === cp.checkpoint_id ? (
                                                    <RefreshCw className="w-2.5 h-2.5 animate-spin" />
                                                ) : (
                                                    <GitBranch className="w-2.5 h-2.5" />
                                                )}
                                                Create Branch
                                            </button>
                                        </div>
                                    </div>
                                )}
                            </div>
                        ))
                    )}
                </div>
            </div>
        </div>
    );
}
