'use client';

import React from 'react';
import { usePathname } from 'next/navigation';
import Link from 'next/link';
import { ChevronRight, Home } from 'lucide-react';
import { cn } from '../../lib/utils';
import { NAV_ITEMS_FLAT } from '../../config/navigation';

function segmentToLabel(segment: string): string {
    const found = NAV_ITEMS_FLAT.find((item) => item.href === '/' + segment);
    if (found) return found.label;
    return segment
        .split('-')
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(' ');
}

export function Breadcrumb() {
    const pathname = usePathname();
    const segments = pathname.split('/').filter(Boolean);

    if (segments.length === 0) return null;

    return (
        <nav aria-label="Breadcrumb" className="flex items-center gap-1 text-sm">
            <Link
                href="/dashboard"
                aria-label="Home"
                className="flex items-center text-muted-foreground hover:text-foreground transition-colors"
            >
                <Home className="h-3.5 w-3.5" />
            </Link>
            {segments.map((segment, i) => {
                const href = '/' + segments.slice(0, i + 1).join('/');
                const isLast = i === segments.length - 1;
                const label = segmentToLabel(segment);

                return (
                    <React.Fragment key={href}>
                        <ChevronRight className="h-3 w-3 text-muted-foreground/40" />
                        {isLast ? (
                            <span
                                className={cn(
                                    'font-medium text-foreground',
                                    'max-w-[160px] truncate'
                                )}
                                aria-current="page"
                            >
                                {label}
                            </span>
                        ) : (
                            <Link
                                href={href}
                                className="max-w-[120px] truncate text-muted-foreground hover:text-foreground transition-colors"
                            >
                                {label}
                            </Link>
                        )}
                    </React.Fragment>
                );
            })}
        </nav>
    );
}
