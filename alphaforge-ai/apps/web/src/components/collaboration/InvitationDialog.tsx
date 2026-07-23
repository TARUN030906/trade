'use client';

import React, { useState } from 'react';
import { Mail, Shield, Send, X } from 'lucide-react';

interface InvitationDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onInvite: (email: string, role: string) => Promise<void>;
}

export function InvitationDialog({ isOpen, onClose, onInvite }: InvitationDialogProps) {
    const [email, setEmail] = useState('');
    const [role, setRole] = useState('viewer');
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState(false);

    if (!isOpen) return null;

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!email) return;

        setLoading(true);
        try {
            await onInvite(email, role);
            setSuccess(true);
            setEmail('');
            setTimeout(() => {
                setSuccess(false);
                onClose();
            }, 2000);
        } catch (error) {
            console.error(error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
            <div className="w-full max-w-md overflow-hidden bg-slate-900/90 border border-slate-700/50 rounded-2xl shadow-2xl backdrop-blur-xl">
                <div className="flex items-center justify-between p-6 border-b border-slate-800/80">
                    <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
                        <Mail className="w-5 h-5 text-indigo-400" />
                        Invite Team Member
                    </h3>
                    <button
                        onClick={onClose}
                        className="p-1.5 transition rounded-lg text-slate-400 hover:bg-slate-800 hover:text-slate-200"
                    >
                        <X className="w-4 h-4" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-6 space-y-4">
                    {success ? (
                        <div className="p-4 text-center rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
                            Invitation sent successfully!
                        </div>
                    ) : (
                        <>
                            <div className="space-y-1.5">
                                <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Email Address</label>
                                <div className="relative">
                                    <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                                    <input
                                        type="email"
                                        required
                                        value={email}
                                        onChange={(e) => setEmail(e.target.value)}
                                        placeholder="colleague@alphaforge.ai"
                                        className="w-full pl-10 pr-4 py-2.5 bg-slate-950/50 border border-slate-800 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 rounded-xl outline-none text-slate-200 text-sm placeholder-slate-600 transition"
                                    />
                                </div>
                            </div>

                            <div className="space-y-1.5">
                                <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Workspace Role</label>
                                <div className="relative">
                                    <Shield className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                                    <select
                                        value={role}
                                        onChange={(e) => setRole(e.target.value)}
                                        className="w-full pl-10 pr-4 py-2.5 bg-slate-950/50 border border-slate-800 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 rounded-xl outline-none text-slate-200 text-sm appearance-none transition"
                                    >
                                        <option value="viewer">Viewer (Read-only)</option>
                                        <option value="commenter">Commenter (Read & Comment)</option>
                                        <option value="reviewer">Reviewer (Read, Comment & Decide approvals)</option>
                                        <option value="editor">Editor (Read, Edit & Share)</option>
                                        <option value="administrator">Administrator (Manage workspace)</option>
                                    </select>
                                </div>
                            </div>

                            <div className="pt-2">
                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="w-full flex items-center justify-center gap-2 py-3 bg-gradient-to-r from-indigo-600 to-indigo-500 hover:from-indigo-500 hover:to-indigo-400 text-white font-medium rounded-xl transition shadow-lg shadow-indigo-600/20 active:translate-y-[1px] disabled:opacity-50 text-sm cursor-pointer"
                                >
                                    <Send className="w-4 h-4" />
                                    {loading ? 'Sending...' : 'Send Invitation'}
                                </button>
                            </div>
                        </>
                    )}
                </form>
            </div>
        </div>
    );
}
