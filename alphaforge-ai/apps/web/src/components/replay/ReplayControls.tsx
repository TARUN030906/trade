'use client';

import React from 'react';
import { Play, Pause, Square, SkipForward, SkipBack } from 'lucide-react';

interface ReplayControlsProps {
    status: string;
    onPlay: () => void;
    onPause: () => void;
    onStepForward: () => void;
    onStepBackward: () => void;
    onReset?: () => void;
}

export function ReplayControls({
    status,
    onPlay,
    onPause,
    onStepForward,
    onStepBackward,
    onReset
}: ReplayControlsProps) {
    const isPlaying = status === 'playing';

    return (
        <div className="flex items-center justify-center gap-3 p-4 bg-slate-950/40 border border-slate-900/80 rounded-xl backdrop-blur-md">
            <button
                type="button"
                onClick={onStepBackward}
                title="Step Backward (5s)"
                className="p-2 sm:p-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition border border-slate-800 border-slate-700/30 cursor-pointer"
            >
                <SkipBack className="w-4 h-4" />
            </button>

            {isPlaying ? (
                <button
                    type="button"
                    onClick={onPause}
                    title="Pause"
                    className="p-3 rounded-full bg-amber-500/10 hover:bg-amber-500/20 text-amber-500 hover:text-amber-400 transition border border-amber-500/30 cursor-pointer shadow-lg shadow-amber-500/5 animate-pulse"
                >
                    <Pause className="w-5 h-5 fill-current" />
                </button>
            ) : (
                <button
                    type="button"
                    onClick={onPlay}
                    title="Play"
                    className="p-3 rounded-full bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-500 hover:text-emerald-400 transition border border-emerald-500/30 cursor-pointer shadow-lg shadow-emerald-500/5"
                >
                    <Play className="w-5 h-5 fill-current" />
                </button>
            )}

            <button
                type="button"
                onClick={onStepForward}
                title="Step Forward (5s)"
                className="p-2 sm:p-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition border border-slate-800 border-slate-700/30 cursor-pointer"
            >
                <SkipForward className="w-4 h-4" />
            </button>

            {onReset && (
                <button
                    type="button"
                    onClick={onReset}
                    title="Reset to start time"
                    className="p-2 sm:p-2.5 rounded-lg bg-slate-900 hover:bg-rose-500/10 text-slate-400 hover:text-rose-400 transition border border-slate-800 hover:border-rose-500/20 cursor-pointer animate-none"
                >
                    <Square className="w-4 h-4 fill-current" />
                </button>
            )}
        </div>
    );
}
