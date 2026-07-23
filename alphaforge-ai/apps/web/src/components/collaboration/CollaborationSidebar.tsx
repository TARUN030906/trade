'use client';

import React from 'react';
import { Users, Radio, Edit3, Eye, Cloud } from 'lucide-react';

interface PresenceUser {
    user_id: string;
    username: string;
    resource_type?: string;
    resource_id?: string;
    activity?: 'editing' | 'viewing' | 'idle';
    cursor?: any;
}

interface CollaborationSidebarProps {
    onlineUsers: PresenceUser[];
    isConnected: boolean;
}

export function CollaborationSidebar({ onlineUsers, isConnected }: CollaborationSidebarProps) {
    return (
        <div className="w-80 bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-xl space-y-6 h-fit">
            <div className="flex items-center justify-between border-b border-slate-800/60 pb-4">
                <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                    <Users className="w-4 h-4 text-indigo-400" />
                    Collaboration Hub
                </h3>
                <div className="flex items-center gap-1.5 text-xs font-semibold">
                    <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-emerald-500 animate-pulse' : 'bg-red-500'}`} />
                    <span className={isConnected ? 'text-emerald-400' : 'text-red-400'}>
                        {isConnected ? 'Sync Active' : 'Disconnected'}
                    </span>
                </div>
            </div>

            {/* List online members */}
            <div className="space-y-4">
                <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                    <Radio className="w-3.5 h-3.5 text-indigo-400 animate-pulse" />
                    Active Members ({onlineUsers.length})
                </h4>

                <div className="space-y-3">
                    {onlineUsers.length === 0 ? (
                        <div className="text-xs text-slate-600 italic py-2">
                            Only you are currently in this workspace.
                        </div>
                    ) : (
                        onlineUsers.map((user) => (
                            <div key={user.user_id} className="p-3 bg-slate-950/40 border border-slate-850 hover:border-slate-800 rounded-xl space-y-2 transition">
                                <div className="flex items-center justify-between">
                                    <div className="text-xs font-semibold text-slate-250">
                                        @{user.username}
                                    </div>
                                    {user.activity && (
                                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full flex items-center gap-1 ${user.activity === 'editing'
                                                ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                                                : 'bg-indigo-500/10 text-indigo-400 border border-indigo-500/20'
                                            }`}>
                                            {user.activity === 'editing' ? (
                                                <Edit3 className="w-3 h-3" />
                                            ) : (
                                                <Eye className="w-3 h-3" />
                                            )}
                                            {user.activity}
                                        </span>
                                    )}
                                </div>

                                {user.resource_type && user.resource_id && (
                                    <div className="text-[10px] text-slate-400 flex items-center gap-1 bg-slate-950/30 p-1.5 rounded-lg border border-slate-900 leading-relaxed font-semibold">
                                        <span className="font-semibold text-slate-500 uppercase">{user.resource_type}:</span>
                                        <span className="text-slate-350 truncate max-w-[120px]">{user.resource_id}</span>
                                    </div>
                                )}
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Platform rules overview */}
            <div className="pt-2 border-t border-slate-800/60 space-y-2 text-[10px] text-slate-500 leading-normal">
                <div className="flex items-center gap-1 text-slate-400 font-semibold mb-1">
                    <Cloud className="w-3.5 h-3.5 text-slate-400" />
                    Conflict Resolver Active
                </div>
                <div>AlphaForge implements real-time concurrent collision warnings. Actions are resolved deterministically across clients.</div>
            </div>
        </div>
    );
}
