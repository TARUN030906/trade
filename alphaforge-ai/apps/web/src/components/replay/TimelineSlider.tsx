'use client';

import React from 'react';

interface Bookmark {
    id: string;
    name: string;
    timestamp: string;
}

interface TimelineSliderProps {
    startTime: string;
    endTime: string;
    currentTime: string;
    bookmarks: Bookmark[];
    onSeek: (timestamp: string) => void;
}

export function TimelineSlider({
    startTime,
    endTime,
    currentTime,
    bookmarks,
    onSeek
}: TimelineSliderProps) {
    const startMs = new Date(startTime).getTime();
    const endMs = new Date(endTime).getTime();
    const currentMs = new Date(currentTime).getTime();

    const range = endMs - startMs;
    const progressPercent = range > 0 ? ((currentMs - startMs) / range) * 100 : 0;

    const handleSliderChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const percent = parseFloat(e.target.value);
        const targetMs = startMs + (range * percent) / 100;
        onSeek(new Date(targetMs).toISOString());
    };

    const formatTime = (isoString: string) => {
        try {
            const date = new Date(isoString);
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        } catch {
            return '';
        }
    };

    return (
        <div className="space-y-2 p-4 bg-slate-900/40 border border-slate-800/80 rounded-xl">
            <div className="flex justify-between items-center text-[10px] text-slate-400 font-mono">
                <span>Start: {formatTime(startTime)}</span>
                <span className="text-slate-200 font-bold bg-slate-800 px-2 py-0.5 rounded border border-slate-700/40">{formatTime(currentTime)}</span>
                <span>End: {formatTime(endTime)}</span>
            </div>

            <div className="relative">
                <input
                    type="range"
                    min="0"
                    max="100"
                    step="0.01"
                    value={progressPercent}
                    onChange={handleSliderChange}
                    className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500 outline-none"
                />

                {/* Bookmark dots tracker */}
                {bookmarks.map((bm) => {
                    const bmMs = new Date(bm.timestamp).getTime();
                    if (bmMs < startMs || bmMs > endMs) return null;
                    const pos = ((bmMs - startMs) / range) * 100;
                    return (
                        <div
                            key={bm.id}
                            style={{ left: `${pos}%` }}
                            onClick={() => onSeek(bm.timestamp)}
                            title={`Bookmark: ${bm.name}`}
                            className="absolute top-1.5 -ml-1 w-2 h-2 rounded-full bg-indigo-400 hover:bg-emerald-400 cursor-pointer border border-slate-950 transition-all z-10"
                        />
                    );
                })}
            </div>
        </div>
    );
}
