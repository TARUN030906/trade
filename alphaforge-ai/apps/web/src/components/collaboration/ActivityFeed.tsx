'use client';

import React from 'react';
import { Activity, Clock, User, ShieldAlert, ArrowRight } from 'lucide-react';

interface FeedUser {
    id: string | null;
    username: string;
    display_name?: string;
}

interface FeedEvent {
    id: string;
    resource_type: string;
    resource_id: string;
    event_type: string;
    timestamp: string;
    previous_version?: string;
    new_version?: string;
    metadata?: any;
    user?: FeedUser | null;
}

interface ActivityFeedProps {
    events: FeedEvent[];
}

export function ActivityFeed({ events }: ActivityFeedProps) {
    const getEventBadgeClass = (type: string) => {
        if (type.includes('reject')) return 'bg-rose-500/10 text-rose-450 border border-rose-500/20';
        if (type.includes('approve')) return 'bg-emerald-500/10 text-emerald-440 border border-emerald-500/20';
        if (type.includes('comment')) return 'bg-sky-500/10 text-sky-400 border border-sky-500/20';
        if (type.includes('share')) return 'bg-violet-500/10 text-violet-400 border border-violet-500/20';
        return 'bg-slate-800 text-slate-400 border border-slate-700/50';
    };

    const getHumanReadableDescription = (event: FeedEvent) => {
        const username = event.user ? `@${event.user.username}` : 'System';
        switch (event.event_type) {
            case 'comment_create':
                return `${username} commented on ${event.resource_type} "${event.resource_id}"`;
            case 'comment_resolve':
                return `${username} resolved a comment on ${event.resource_type} "${event.resource_id}"`;
            case 'comment_pin':
                return `${username} pinned a comment on ${event.resource_type} "${event.resource_id}"`;
            case 'resource_shared':
                const access = event.metadata?.access_level || 'viewer';
                return `${username} shared ${event.resource_type} as ${access}`;
            case 'approval_submit':
                return `${username} submitted ${event.resource_type} for review (v${event.new_version})`;
            case 'workflow_approved':
                return `${username} approved the review workflow for ${event.resource_type}`;
            case 'workflow_rejected':
                return `${username} rejected the review workflow for ${event.resource_type}`;
            case 'knowledge_publish':
                return `${username} published a new article: "${event.metadata?.title || event.resource_id}"`;
            default:
                return `${username} triggered ${event.event_type} on ${event.resource_type}`;
        }
    };

    return (
        <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-xl space-y-6">
            <h3 className="text-sm font-semibold text-slate-202 flex items-center gap-2 border-b border-slate-800/60 pb-4">
                <Activity className="w-4 h-4 text-indigo-400" />
                Live Activity Feed & Audit Log
            </h3>

            <div className="space-y-4 max-h-[400px] overflow-y-auto pr-1">
                {events.length === 0 ? (
                    <div className="text-xs text-slate-600 italic py-6 text-center">
                        No activity recorded yet in this workspace.
                    </div>
                ) : (
                    events.map((event) => (
                        <div key={event.id} className="flex gap-4 p-3 bg-slate-950/20 border border-slate-850 hover:bg-slate-900/10 rounded-xl transition items-start">
                            <div className="p-2 bg-slate-900 rounded-lg border border-slate-800 text-indigo-400">
                                <Clock className="w-3.5 h-3.5" />
                            </div>

                            <div className="flex-1 space-y-1">
                                <div className="flex flex-wrap items-center justify-between gap-2">
                                    <span className="text-xs font-semibold text-slate-300">
                                        {getHumanReadableDescription(event)}
                                    </span>
                                    <span className={`text-[9px] font-bold px-2 py-0.5 rounded-full capitalize ${getEventBadgeClass(event.event_type)}`}>
                                        {event.event_type.replace('_', ' ')}
                                    </span>
                                </div>

                                <div className="flex items-center gap-3 text-[10px] text-slate-500 font-medium">
                                    <span>{new Date(event.timestamp).toLocaleString()}</span>
                                    {event.previous_version && event.new_version && (
                                        <span className="flex items-center gap-1 text-slate-400 bg-slate-900 px-1.5 py-0.5 rounded border border-slate-800">
                                            v{event.previous_version}
                                            <ArrowRight className="w-2.5 h-2.5" />
                                            v{event.new_version}
                                        </span>
                                    )}
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
