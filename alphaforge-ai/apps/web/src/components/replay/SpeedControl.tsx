'use client';

import React from 'react';
import { Gauge } from 'lucide-react';

interface SpeedControlProps {
    currentSpeed: string | number;
    onSpeedChange: (speed: string | number) => void;
}

export function SpeedControl({
    currentSpeed,
    onSpeedChange
}: SpeedControlProps) {
    const presetSpeeds = [0.25, 0.5, 1, 2, 5, 10, 25, 100];
    const isMax = String(currentSpeed).toLowerCase() === 'max';

    return (
        <div className="p-4 bg-slate-900/40 border border-slate-800/80 rounded-xl space-y-3">
            <h4 className="text-xs font-semibold text-slate-300 flex items-center gap-1.5 label">
                <Gauge className="w-3.5 h-3.5 text-indigo-400" />
                Playback Speed
            </h4>

            <div className="grid grid-cols-4 gap-1.5">
                {presetSpeeds.map((spd) => {
                    const isSelected = !isMax && Number(currentSpeed) === spd;
                    return (
                        <button
                            key={spd}
                            type="button"
                            onClick={() => onSpeedChange(spd)}
                            className={`px-1.5 py-1 text-[10px] font-semibold rounded transition cursor-pointer ${isSelected
                                    ? 'bg-indigo-500 text-white font-bold'
                                    : 'bg-slate-950/40 hover:bg-slate-800 text-slate-450 border border-slate-800'
                                }`}
                        >
                            {spd}x
                        </button>
                    );
                })}
            </div>

            <div className="flex gap-2">
                <button
                    type="button"
                    onClick={() => onSpeedChange('max')}
                    className={`flex-1 py-1.5 text-[10px] font-bold rounded transition border cursor-pointer ${isMax
                            ? 'bg-emerald-500/20 border-emerald-500/45 text-emerald-400 font-extrabold'
                            : 'bg-slate-950/40 hover:bg-slate-800 text-slate-450 border-slate-800'
                        }`}
                >
                    Maximum Speed (Event-Driven)
                </button>
            </div>
        </div>
    );
}
