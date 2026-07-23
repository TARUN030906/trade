'use client';
import React from 'react';
import { Newspaper, ExternalLink } from 'lucide-react';

const NEWS = [
    { title: 'RBI holds repo rate steady at 6.5% amid global uncertainties', src: 'Economic Times', time: '2h ago' },
    { title: 'Reliance Q4 profit surges 18% YoY on strong retail performance', src: 'Business Line', time: '4h ago' },
    { title: 'FII inflows hit ₹12,000 Cr in single session — markets rejoice', src: 'Mint', time: '6h ago' },
    { title: 'SEBI tightens F&O regulations, new rules from June 2026', src: 'NDTV Profit', time: '8h ago' },
];

export function NewsWidget() {
    return (
        <div className="space-y-2">
            {NEWS.map((n, i) => (
                <a key={i} href="#" className="flex items-start gap-2 rounded-lg px-1 py-1.5 hover:bg-accent/50 transition-colors group">
                    <Newspaper className="mt-0.5 h-3 w-3 flex-shrink-0 text-muted-foreground" />
                    <div className="flex-1 min-w-0">
                        <p className="text-[11px] leading-snug text-foreground group-hover:text-primary transition-colors line-clamp-2">{n.title}</p>
                        <p className="mt-0.5 text-[10px] text-muted-foreground">{n.src} · {n.time}</p>
                    </div>
                    <ExternalLink className="mt-0.5 h-3 w-3 flex-shrink-0 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
                </a>
            ))}
        </div>
    );
}
