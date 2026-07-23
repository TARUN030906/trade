'use client';

import React, { useState } from 'react';
import { Lock, Share2, Eye, Shield, HardDrive, CheckCircle2 } from 'lucide-react';

interface PermissionManagerProps {
    onShare: (resourceType: string, resourceId: string, accessLevel: string, visibility: string) => Promise<void>;
}

export function PermissionManager({ onShare }: PermissionManagerProps) {
    const [resourceType, setResourceType] = useState('strategy');
    const [resourceId, setResourceId] = useState('');
    const [accessLevel, setAccessLevel] = useState('viewer');
    const [visibility, setVisibility] = useState('workspace');
    const [loading, setLoading] = useState(false);
    const [successMessage, setSuccessMessage] = useState('');

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!resourceId.trim()) return;

        setLoading(true);
        setSuccessMessage('');
        try {
            await onShare(resourceType, resourceId.trim(), accessLevel, visibility);
            setSuccessMessage(`Successfully shared ${resourceType}!`);
            setResourceId('');
            setTimeout(() => setSuccessMessage(''), 3000);
        } catch (error) {
            console.error(error);
        } finally {
            setLoading(false);
        }
    };

    const resourceTypes = [
        { value: 'dashboard', label: 'Dashboard' },
        { value: 'chart_layout', label: 'Chart Layout' },
        { value: 'drawing', label: 'Drawing' },
        { value: 'watchlist', label: 'Watchlist' },
        { value: 'strategy', label: 'Strategy' },
        { value: 'backtest', label: 'Backtest' },
        { value: 'report', label: 'Report' },
        { value: 'research_notes', label: 'Research Notes' },
        { value: 'alert', label: 'Alert Layout' },
        { value: 'template', label: 'Template' }
    ];

    return (
        <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-xl space-y-6">
            <h3 className="text-sm font-semibold text-slate-202 flex items-center gap-2 border-b border-slate-800/60 pb-4">
                <Lock className="w-4 h-4 text-indigo-400" />
                Resource Sharing & Permission Manager
            </h3>

            {successMessage && (
                <div className="p-3 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs rounded-xl flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4" />
                    {successMessage}
                </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                        <label className="text-xs font-semibold text-slate-450 flex items-center gap-1">
                            <HardDrive className="w-3.5 h-3.5 text-slate-500" />
                            Resource Type
                        </label>
                        <select
                            value={resourceType}
                            onChange={(e) => setResourceType(e.target.value)}
                            className="w-full px-3 py-2.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-xl text-xs text-slate-200 outline-none transition"
                        >
                            {resourceTypes.map((type) => (
                                <option key={type.value} value={type.value}>
                                    {type.label}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="space-y-1.5">
                        <label className="text-xs font-semibold text-slate-455 flex items-center gap-1">
                            <Share2 className="w-3.5 h-3.5 text-slate-505" />
                            Resource ID / Name (e.g. RELIANCE_SMA_V1)
                        </label>
                        <input
                            type="text"
                            required
                            placeholder="Unique identifier..."
                            value={resourceId}
                            onChange={(e) => setResourceId(e.target.value)}
                            className="w-full px-3 py-2.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-xl text-xs text-slate-200 outline-none placeholder-slate-700 transition"
                        />
                    </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                        <label className="text-xs font-semibold text-slate-440 flex items-center gap-1">
                            <Shield className="w-3.5 h-3.5 text-slate-550" />
                            Access Level
                        </label>
                        <select
                            value={accessLevel}
                            onChange={(e) => setAccessLevel(e.target.value)}
                            className="w-full px-3 py-2.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-xl text-xs text-slate-350 outline-none transition"
                        >
                            <option value="viewer">Viewer (Read-only)</option>
                            <option value="commenter">Commenter (Read & Comment)</option>
                            <option value="reviewer">Reviewer (Read & Approve workflows)</option>
                            <option value="editor">Editor (Full edit rights)</option>
                            <option value="administrator">Administrator (Manage permissions)</option>
                        </select>
                    </div>

                    <div className="space-y-1.5">
                        <label className="text-xs font-semibold text-slate-430 flex items-center gap-1">
                            <Eye className="w-3.5 h-3.5 text-slate-550" />
                            Visibility Scope
                        </label>
                        <select
                            value={visibility}
                            onChange={(e) => setVisibility(e.target.value)}
                            className="w-full px-3 py-2.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-xl text-xs text-slate-350 outline-none transition"
                        >
                            <option value="personal">Personal Workspace</option>
                            <option value="shared">Shared Private</option>
                            <option value="organization">Organization Wide</option>
                            <option value="research_team">Research Team only</option>
                            <option value="read_only">Read-only global</option>
                            <option value="template">Template Workspace</option>
                        </select>
                    </div>
                </div>

                <div className="pt-2">
                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full py-2.5 bg-indigo-650 hover:bg-indigo-550 text-white rounded-xl text-xs font-bold transition shadow-lg active:translate-y-[1px] disabled:opacity-50 flex items-center justify-center gap-1.5 cursor-pointer"
                    >
                        <Share2 className="w-3.5 h-3.5" />
                        {loading ? 'Sharing...' : 'Share / Update Permissions'}
                    </button>
                </div>
            </form>
        </div>
    );
}
