'use client';

import React, { useState } from 'react';
import { Layers, Plus, ExternalLink, Users, RefreshCw } from 'lucide-react';
import { InvitationDialog } from './InvitationDialog';

interface Workspace {
    id: string;
    name: string;
    description?: string;
    role: string;
    organization_id: string;
}

interface Member {
    user_id: string;
    username: string;
    display_name?: string;
    email: string;
    role: string;
    joined_at: string;
}

interface WorkspaceManagerProps {
    workspaces: Workspace[];
    activeWorkspaceId: string | null;
    members: Member[];
    onSwitch: (id: string) => Promise<void>;
    onCreate: (name: string, description: string) => Promise<void>;
    onInvite: (email: string, role: string) => Promise<void>;
}

export function WorkspaceManager({
    workspaces,
    activeWorkspaceId,
    members,
    onSwitch,
    onCreate,
    onInvite
}: WorkspaceManagerProps) {
    const [name, setName] = useState('');
    const [desc, setDesc] = useState('');
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [isInviteOpen, setIsInviteOpen] = useState(false);
    const [switching, setSwitching] = useState<string | null>(null);

    const handleSwitch = async (id: string) => {
        setSwitching(id);
        try {
            await onSwitch(id);
        } finally {
            setSwitching(null);
        }
    };

    const handleCreate = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!name) return;
        await onCreate(name, desc);
        setName('');
        setDesc('');
        setIsCreateOpen(false);
    };

    return (
        <div className="space-y-6">
            {/* Workspaces list */}
            <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl">
                <div className="flex items-center justify-between mb-4">
                    <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                        <Layers className="w-4 h-4 text-indigo-400" />
                        My Workspaces
                    </h3>
                    <button
                        onClick={() => setIsCreateOpen(!isCreateOpen)}
                        className="flex items-center gap-1 text-xs px-2.5 py-1.5 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-400 font-medium rounded-lg transition border border-indigo-500/20 cursor-pointer"
                    >
                        <Plus className="w-3.5 h-3.5" />
                        Create New
                    </button>
                </div>

                {isCreateOpen && (
                    <form onSubmit={handleCreate} className="mb-4 p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
                        <input
                            type="text"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            placeholder="Workspace name..."
                            required
                            className="w-full px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-200 placeholder-slate-700 outline-none text-xs"
                        />
                        <input
                            type="text"
                            value={desc}
                            onChange={(e) => setDesc(e.target.value)}
                            placeholder="Description optional..."
                            className="w-full px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-slate-200 placeholder-slate-700 outline-none text-xs"
                        />
                        <div className="flex gap-2 justify-end">
                            <button
                                type="button"
                                onClick={() => setIsCreateOpen(false)}
                                className="px-2.5 py-1 text-xs text-slate-400 hover:text-slate-200 cursor-pointer"
                            >
                                Cancel
                            </button>
                            <button
                                type="submit"
                                className="px-3 py-1 bg-indigo-600 text-white rounded-lg text-xs font-semibold cursor-pointer"
                            >
                                Create
                            </button>
                        </div>
                    </form>
                )}

                <div className="space-y-2">
                    {workspaces.map((ws) => {
                        const isActive = activeWorkspaceId === ws.id;
                        return (
                            <div
                                key={ws.id}
                                className={`flex items-center justify-between p-3.5 rounded-xl border transition ${isActive
                                        ? 'bg-gradient-to-r from-indigo-950/40 to-slate-900 border-indigo-500/40'
                                        : 'bg-slate-950/20 border-slate-850 hover:bg-slate-900/30'
                                    }`}
                            >
                                <div>
                                    <div className="text-xs font-semibold text-slate-250 flex items-center gap-1.5">
                                        {ws.name}
                                        {isActive && (
                                            <span className="px-1.5 py-0.5 rounded text-[10px] bg-emerald-500/10 text-emerald-400 font-bold border border-emerald-500/20">
                                                Active
                                            </span>
                                        )}
                                    </div>
                                    <div className="text-[10px] text-slate-500 mt-0.5">
                                        Role: <span className="text-slate-400 font-medium capitalize">{ws.role}</span>
                                    </div>
                                </div>

                                {!isActive && (
                                    <button
                                        onClick={() => handleSwitch(ws.id)}
                                        disabled={switching === ws.id}
                                        className="text-xs font-semibold px-3 py-1.5 bg-slate-800 hover:bg-slate-750 text-slate-300 rounded-lg transition disabled:opacity-50 flex items-center gap-1.5 cursor-pointer"
                                    >
                                        {switching === ws.id ? (
                                            <RefreshCw className="w-3 h-3 animate-spin" />
                                        ) : (
                                            <ExternalLink className="w-3 h-3" />
                                        )}
                                        Switch
                                    </button>
                                )}
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Current Workspace Members list */}
            {activeWorkspaceId && (
                <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                            <Users className="w-4 h-4 text-indigo-400" />
                            Workspace Members
                        </h3>
                        <button
                            onClick={() => setIsInviteOpen(true)}
                            className="text-xs px-2.5 py-1.5 bg-teal-500/10 hover:bg-teal-500/20 text-teal-400 font-medium rounded-lg transition border border-teal-500/20 cursor-pointer"
                        >
                            Invite Member
                        </button>
                    </div>

                    <div className="divide-y divide-slate-800/60">
                        {members.map((member) => (
                            <div key={member.user_id} className="flex items-center justify-between py-3">
                                <div>
                                    <div className="text-xs font-semibold text-slate-200">
                                        {member.display_name || member.username}
                                    </div>
                                    <div className="text-[10px] text-slate-500">{member.email}</div>
                                </div>
                                <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 font-medium capitalize border border-slate-700/50">
                                    {member.role}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <InvitationDialog
                isOpen={isInviteOpen}
                onClose={() => setIsInviteOpen(false)}
                onInvite={onInvite}
            />
        </div>
    );
}
