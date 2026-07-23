'use client';

import React from 'react';
import { motion } from 'framer-motion';
import { Minimize2, Maximize2, X, GripVertical } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useLayoutStore } from '../../store/layout-store';

interface WidgetShellProps {
    id: string;
    title: string;
    collapsed: boolean;
    editMode: boolean;
    children: React.ReactNode;
    className?: string;
}

export function WidgetShell({ id, title, collapsed, editMode, children, className }: WidgetShellProps) {
    const { toggleWidgetCollapsed, removeWidget } = useLayoutStore();

    return (
        <div
            className={cn(
                'flex flex-col rounded-xl border border-border bg-card',
                'transition-all duration-200 overflow-hidden h-full',
                editMode && 'ring-1 ring-primary/30',
                className
            )}
        >
            {/* Widget header */}
            <div className={cn(
                'flex flex-shrink-0 items-center gap-2 border-b border-border px-3 py-2',
                editMode && 'cursor-move'
            )}>
                {editMode && (
                    <GripVertical className="h-3.5 w-3.5 flex-shrink-0 text-muted-foreground/50 drag-handle" />
                )}
                <h3 className="flex-1 truncate text-xs font-semibold text-foreground">{title}</h3>
                <div className="flex items-center gap-0.5">
                    <button
                        onClick={() => toggleWidgetCollapsed(id)}
                        aria-label={collapsed ? 'Expand widget' : 'Collapse widget'}
                        className="flex h-5 w-5 items-center justify-center rounded text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                    >
                        {collapsed ? <Maximize2 className="h-3 w-3" /> : <Minimize2 className="h-3 w-3" />}
                    </button>
                    {editMode && (
                        <button
                            onClick={() => removeWidget(id)}
                            aria-label="Remove widget"
                            className="flex h-5 w-5 items-center justify-center rounded text-muted-foreground hover:bg-destructive/10 hover:text-destructive transition-colors"
                        >
                            <X className="h-3 w-3" />
                        </button>
                    )}
                </div>
            </div>

            {/* Widget body */}
            {!collapsed && (
                <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="flex-1 overflow-auto p-3"
                >
                    {children}
                </motion.div>
            )}
        </div>
    );
}
