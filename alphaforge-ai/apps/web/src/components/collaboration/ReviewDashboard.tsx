'use client';

import React, { useState } from 'react';
import { Eye, Shield, Check, X, AlertTriangle, FileText, CornerRightDown } from 'lucide-react';

interface Member {
    user_id: string;
    username: string;
}

interface Workflow {
    id: string;
    resource_type: string;
    resource_id: string;
    status: 'draft' | 'in_review' | 'approved' | 'rejected' | 'archived';
    version: string;
}

interface ReviewDashboardProps {
    members: Member[];
    onSubmitReview: (resourceType: string, resourceId: string, reviewerIds: string[]) => Promise<void>;
    onReviewDecision: (workflowId: string, status: 'approved' | 'rejected', comments: string) => Promise<void>;
}

export function ReviewDashboard({ members, onSubmitReview, onReviewDecision }: ReviewDashboardProps) {
    const [resourceType, setResourceType] = useState('strategy');
    const [resourceId, setResourceId] = useState('');
    const [selectedReviewers, setSelectedReviewers] = useState<string[]>([]);

    // Decisions state
    const [activeDecisionWfId, setActiveDecisionWfId] = useState<string | null>(null);
    const [comments, setComments] = useState('');

    const handleSelectReviewer = (userId: string) => {
        if (selectedReviewers.includes(userId)) {
            setSelectedReviewers(selectedReviewers.filter(id => id !== userId));
        } else {
            setSelectedReviewers([...selectedReviewers, userId]);
        }
    };

    const handleNewSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!resourceId.trim() || selectedReviewers.length === 0) return;
        await onSubmitReview(resourceType, resourceId.trim(), selectedReviewers);
        setResourceId('');
        setSelectedReviewers([]);
    };

    const handleDecisionAction = async (status: 'approved' | 'rejected') => {
        if (!activeDecisionWfId) return;
        await onReviewDecision(activeDecisionWfId, status, comments);
        setComments('');
        setActiveDecisionWfId(null);
    };

    // Mock open items for visualization when no loaded data
    const mockPendingReviews = [
        { id: 'wf-1', resource_type: 'strategy', resource_id: 'rebound-momentum-reliance', status: 'in_review', version: '1.2' },
        { id: 'wf-2', resource_type: 'report', resource_id: 'q3-market-outlook-audit', status: 'in_review', version: '1.0' }
    ];

    return (
        <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-xl space-y-6">
            <h3 className="text-sm font-semibold text-slate-202 flex items-center gap-2 border-b border-slate-800/60 pb-4">
                <Shield className="w-4.5 h-4.5 text-indigo-400" />
                Review Workflow Engine
            </h3>

            {/* Submission Section */}
            <div className="p-4 bg-slate-950/40 border border-slate-800 rounded-xl space-y-4 text-left">
                <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                    <FileText className="w-3.5 h-3.5 text-indigo-400" />
                    Submit Resource for Review
                </h4>

                <form onSubmit={handleNewSubmit} className="space-y-3.5">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                        <select
                            value={resourceType}
                            onChange={(e) => setResourceType(e.target.value)}
                            className="w-full px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-xs text-slate-400 outline-none"
                        >
                            <option value="strategy">Trading Strategy</option>
                            <option value="report">Analytic Report</option>
                            <option value="dashboard">Dashboard Config</option>
                            <option value="watchlist">Watchlist</option>
                        </select>

                        <input
                            type="text"
                            required
                            placeholder="Resource ID or Label (e.g. BTC_MAX_DRAWDOWN)"
                            value={resourceId}
                            onChange={(e) => setResourceId(e.target.value)}
                            className="w-full px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-xs text-slate-200 outline-none placeholder-slate-700"
                        />
                    </div>

                    <div className="space-y-1.5">
                        <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Assign Workspace Reviewers (Select &gt;= 1)</label>
                        <div className="flex flex-wrap gap-2">
                            {members.map(m => {
                                const isSel = selectedReviewers.includes(m.user_id);
                                return (
                                    <button
                                        type="button"
                                        key={m.user_id}
                                        onClick={() => handleSelectReviewer(m.user_id)}
                                        className={`text-xs px-2.5 py-1.5 rounded-lg border transition font-medium cursor-pointer ${isSel
                                            ? 'bg-indigo-600 border-indigo-500 text-white'
                                            : 'bg-slate-950/20 border-slate-850 hover:bg-slate-900/30 text-slate-400'
                                            }`}
                                    >
                                        @{m.username}
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    <div className="flex justify-end pt-1">
                        <button
                            type="submit"
                            disabled={selectedReviewers.length === 0 || !resourceId}
                            className="px-4 py-2 bg-indigo-650 hover:bg-indigo-550 text-white rounded-lg text-xs font-semibold disabled:opacity-40 transition cursor-pointer"
                        >
                            Submit to Pipeline
                        </button>
                    </div>
                </form>
            </div>

            {/* Backlog review tasks */}
            <div className="space-y-3">
                <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 text-amber-500" />
                    Pending Approvals Pipeline
                </h4>

                <div className="space-y-3">
                    {mockPendingReviews.map((wf) => (
                        <div key={wf.id} className="p-4 bg-slate-950/20 border border-slate-850 rounded-xl space-y-3">
                            <div className="flex items-center justify-between">
                                <div>
                                    <span className="text-[9px] font-bold px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700 uppercase">
                                        {wf.resource_type}
                                    </span>
                                    <h4 className="text-xs font-bold text-slate-205 mt-1.5">
                                        {wf.resource_id}
                                    </h4>
                                </div>
                                <div className="text-right">
                                    <span className="text-[10px] bg-amber-500/10 text-amber-400 px-2 py-0.5 rounded-lg border border-amber-500/20 capitalize font-semibold">
                                        {wf.status.replace('_', ' ')}
                                    </span>
                                    <span className="block text-[9px] text-slate-500 mt-1 font-semibold">Version: {wf.version}</span>
                                </div>
                            </div>

                            {activeDecisionWfId === wf.id ? (
                                <div className="mt-4 p-3 bg-slate-950/60 border border-slate-850 rounded-xl space-y-3">
                                    <textarea
                                        rows={2}
                                        value={comments}
                                        onChange={(e) => setComments(e.target.value)}
                                        placeholder="Add approval comments / feedback..."
                                        className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-xs text-slate-200 outline-none placeholder-slate-705"
                                    />
                                    <div className="flex gap-2 justify-end">
                                        <button
                                            onClick={() => setActiveDecisionWfId(null)}
                                            className="px-3 py-1.5 text-xs text-slate-400 hover:text-slate-200 cursor-pointer"
                                        >
                                            Cancel
                                        </button>
                                        <button
                                            onClick={() => handleDecisionAction('rejected')}
                                            className="px-3 py-1.5 bg-rose-600/25 hover:bg-rose-600/40 text-rose-350 border border-rose-600/30 rounded-lg text-xs font-semibold cursor-pointer"
                                        >
                                            Reject
                                        </button>
                                        <button
                                            onClick={() => handleDecisionAction('approved')}
                                            className="px-3 py-1.5 bg-emerald-600/25 hover:bg-emerald-600/40 text-emerald-350 border border-emerald-600/30 rounded-lg text-xs font-semibold cursor-pointer"
                                        >
                                            Approve
                                        </button>
                                    </div>
                                </div>
                            ) : (
                                <div className="flex justify-end pt-1">
                                    <button
                                        onClick={() => setActiveDecisionWfId(wf.id)}
                                        className="text-[10px] font-bold px-3 py-1.5 bg-slate-800 hover:bg-slate-750 text-indigo-400 rounded-lg transition flex items-center gap-1 cursor-pointer"
                                    >
                                        Cast Decision
                                        <CornerRightDown className="w-3.5 h-3.5" />
                                    </button>
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
