'use client';

import React, { useState } from 'react';
import {
    Layout, Plus, Trash2, CheckCircle2, ChevronRight,
    Sparkles, Settings, RotateCcw, Clipboard
} from 'lucide-react';
import { useLayoutStore } from '../../store/layout-store';
import { useUIStore } from '../../store/ui-store';
import { toast } from 'sonner';

export function DashboardBuilder() {
    const {
        savedLayouts, layouts, widgets,
        saveLayout, loadLayout, resetLayout
    } = useLayoutStore();

    const { dashboardEditMode } = useUIStore();
    const [newLayoutName, setNewLayoutName] = useState('');
    const [selectedTemplate, setSelectedTemplate] = useState<string>('executive');

    // Preset layouts generator
    const applyPresetTemplate = (type: string) => {
        resetLayout();
        toast.info(`Applied default ${type.toUpperCase()} layout preset.`);
    };

    const handleCreateLayout = () => {
        if (!newLayoutName.trim()) {
            toast.error("Please specify a layout metadata name.");
            return;
        }
        saveLayout(newLayoutName.trim());
        toast.success(`Layout "${newLayoutName}" created and added to library.`);
        setNewLayoutName('');
    };

    if (!dashboardEditMode) return null;

    return (
        <div className="bg-neutral-900/60 border border-neutral-850 p-5 rounded-2xl backdrop-blur-md space-y-6">

            {/* Header section */}
            <div className="flex items-center gap-2 border-b border-neutral-800 pb-3">
                <Layout className="h-4 w-4 text-primary" />
                <h3 className="text-sm font-bold text-neutral-100 uppercase tracking-wider">Dashboard Preset & Template Builder</h3>
            </div>

            {/* Template Presets */}
            <div className="space-y-2">
                <label className="text-xs font-semibold text-neutral-450 text-neutral-400">System Presets</label>
                <div className="grid grid-cols-2 gap-2">
                    <button
                        onClick={() => applyPresetTemplate('executive')}
                        className="flex items-center gap-2 p-2.5 rounded-lg border border-neutral-800 hover:border-primary/45 hover:bg-neutral-950 text-xs font-medium transition-all"
                    >
                        <Sparkles className="h-3.5 w-3.5 text-amber-500" />
                        Executive Layout
                    </button>
                    <button
                        onClick={() => applyPresetTemplate('trading')}
                        className="flex items-center gap-2 p-2.5 rounded-lg border border-neutral-800 hover:border-primary/45 hover:bg-neutral-950 text-xs font-medium transition-all"
                    >
                        <Settings className="h-3.5 w-3.5 text-primary" />
                        Trading Layout
                    </button>
                </div>
            </div>

            {/* Layout persistence */}
            <div className="space-y-3">
                <label className="text-xs font-semibold text-neutral-400">Save Custom Grid Design</label>
                <div className="flex gap-2">
                    <input
                        type="text"
                        value={newLayoutName}
                        onChange={(e) => setNewLayoutName(e.target.value)}
                        placeholder="Layout design title..."
                        className="flex-1 bg-neutral-950 border border-neutral-800 rounded-lg px-3 py-1.5 text-xs text-neutral-200 focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                    <button
                        onClick={handleCreateLayout}
                        className="bg-primary hover:bg-primary/90 text-primary-foreground font-semibold text-xs px-3 py-1.5 rounded-lg flex items-center gap-1 transition-all"
                    >
                        <Plus className="h-3.5 w-3.5" /> Save
                    </button>
                </div>
            </div>

            {/* Saved configurations listing */}
            {savedLayouts.length > 0 && (
                <div className="space-y-2">
                    <label className="text-xs font-semibold text-neutral-400">Your Saved Layouts</label>
                    <div className="space-y-1.5 max-h-40 overflow-y-auto">
                        {savedLayouts.map((l) => (
                            <div
                                key={l.id}
                                className="flex items-center justify-between p-2 rounded-lg bg-neutral-950/40 border border-neutral-850 hover:border-neutral-800 transition-all text-xs"
                            >
                                <span className="font-medium text-neutral-250 truncate pr-2">{l.name}</span>
                                <button
                                    onClick={() => {
                                        loadLayout(l.id);
                                        toast.success(`Loaded configuration: ${l.name}`);
                                    }}
                                    className="text-primary hover:underline font-semibold"
                                >
                                    Apply
                                </button>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
