'use client';
import React, { useState } from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { cn } from '../../lib/utils';

const EVENTS = [
    { day: 4, label: 'Q4 Results', color: 'bg-brand-500' },
    { day: 10, label: 'RBI Bulletin', color: 'bg-amber-500' },
    { day: 16, label: 'Expiry', color: 'bg-rose-500' },
    { day: 22, label: 'FII Data', color: 'bg-emerald-500' },
];

export function CalendarWidget() {
    const today = new Date();
    const [month] = useState(today.getMonth());
    const [year] = useState(today.getFullYear());

    const firstDay = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const DAYS = ['S', 'M', 'T', 'W', 'T', 'F', 'S'];

    const eventDays = new Set(EVENTS.map((e) => e.day));

    const cells: (number | null)[] = [
        ...Array(firstDay).fill(null),
        ...Array.from({ length: daysInMonth }, (_, i) => i + 1),
    ];

    return (
        <div className="space-y-2">
            <div className="flex items-center justify-between">
                <span className="text-xs font-semibold">{MONTHS[month]} {year}</span>
                <div className="flex gap-1">
                    <ChevronLeft className="h-3.5 w-3.5 text-muted-foreground" />
                    <ChevronRight className="h-3.5 w-3.5 text-muted-foreground" />
                </div>
            </div>
            <div className="grid grid-cols-7 gap-0.5">
                {DAYS.map((d, i) => (
                    <span key={i} className="text-center text-[9px] font-medium text-muted-foreground py-0.5">{d}</span>
                ))}
                {cells.map((day, i) => (
                    <div
                        key={i}
                        className={cn(
                            'flex h-6 items-center justify-center rounded text-[11px]',
                            day === today.getDate() ? 'bg-primary text-primary-foreground font-bold' : 'hover:bg-accent',
                            day && eventDays.has(day) && day !== today.getDate() ? 'text-amber-400 font-semibold' : '',
                            !day && 'opacity-0 pointer-events-none'
                        )}
                    >
                        {day ?? ''}
                    </div>
                ))}
            </div>
            <div className="space-y-1">
                {EVENTS.slice(0, 2).map((e, i) => (
                    <div key={i} className="flex items-center gap-1.5">
                        <span className={cn('h-1.5 w-1.5 rounded-full flex-shrink-0', e.color)} />
                        <span className="text-[10px] text-muted-foreground">{MONTHS[month]} {e.day} — {e.label}</span>
                    </div>
                ))}
            </div>
        </div>
    );
}
