'use client';

import React, { useState } from 'react';
import { MessageSquare, Pin, Check, CornerDownRight, Plus, Send } from 'lucide-react';

interface CommentUser {
    id: string;
    username: string;
    display_name?: string;
    avatar_url?: string;
}

interface CommentNode {
    id: string;
    parent_id: string | null;
    content: string;
    is_resolved: boolean;
    is_pinned: boolean;
    created_at: string;
    user: CommentUser;
    metadata?: any;
    replies?: CommentNode[];
}

interface CommentPanelProps {
    comments: CommentNode[];
    onSubmitComment: (content: string, parentId?: string) => Promise<void>;
    onResolve: (id: string, isResolved: boolean) => Promise<void>;
    onPin: (id: string, isPinned: boolean) => Promise<void>;
}

export function CommentPanel({ comments, onSubmitComment, onResolve, onPin }: CommentPanelProps) {
    const [newComment, setNewComment] = useState('');
    const [replyingTo, setReplyingTo] = useState<string | null>(null);
    const [replyContent, setReplyContent] = useState('');

    const handleCreate = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!newComment.trim()) return;
        await onSubmitComment(newComment.trim());
        setNewComment('');
    };

    const handleReply = async (e: React.FormEvent, parentId: string) => {
        e.preventDefault();
        if (!replyContent.trim()) return;
        await onSubmitComment(replyContent.trim(), parentId);
        setReplyContent('');
        setReplyingTo(null);
    };

    // Recursively render comment nodes
    const renderComment = (node: CommentNode, depth: number = 0) => {
        const hasReplies = node.replies && node.replies.length > 0;
        return (
            <div key={node.id} className={`space-y-2.5 ${depth > 0 ? 'ml-6 pl-4 border-l border-slate-800' : ''}`}>
                <div className={`p-4 rounded-xl border transition ${node.is_pinned
                        ? 'bg-amber-950/20 border-amber-500/35'
                        : node.is_resolved
                            ? 'bg-slate-900/20 border-slate-800 opacity-60'
                            : 'bg-slate-950/40 border-slate-850'
                    }`}>
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                            <span className="text-xs font-semibold text-slate-205">
                                @{node.user.username}
                            </span>
                            <span className="text-[10px] text-slate-500">
                                {new Date(node.created_at).toLocaleTimeString()}
                            </span>
                        </div>

                        <div className="flex items-center gap-1.5">
                            <button
                                onClick={() => onPin(node.id, !node.is_pinned)}
                                className={`p-1 rounded hover:bg-slate-800 transition ${node.is_pinned ? 'text-amber-400' : 'text-slate-500 hover:text-slate-350'} cursor-pointer`}
                                title="Pin Comment"
                            >
                                <Pin className="w-3 h-3" />
                            </button>
                            <button
                                onClick={() => onResolve(node.id, !node.is_resolved)}
                                className={`p-1 rounded hover:bg-slate-800 transition ${node.is_resolved ? 'text-emerald-400' : 'text-slate-500 hover:text-slate-350'} cursor-pointer`}
                                title="Resolve Thread"
                            >
                                <Check className="w-3.5 h-3.5" />
                            </button>
                        </div>
                    </div>

                    <div className="text-xs text-slate-300 mt-1 pb-1">
                        {node.content}
                    </div>

                    {/* Meta info like inline index references */}
                    {node.metadata && node.metadata.chartIndex && (
                        <div className="mt-1 text-[9px] text-indigo-400 bg-indigo-500/10 w-fit px-1.5 py-0.5 rounded border border-indigo-500/20">
                            Index Point: {node.metadata.chartIndex}
                        </div>
                    )}

                    {/* Reply triggering */}
                    {!node.is_resolved && !node.parent_id && (
                        <div className="mt-2 flex items-center justify-end">
                            <button
                                onClick={() => setReplyingTo(replyingTo === node.id ? null : node.id)}
                                className="text-[10px] text-indigo-400 hover:text-indigo-305 flex items-center gap-1 transition cursor-pointer font-bold"
                            >
                                <CornerDownRight className="w-3 h-3" />
                                Reply
                            </button>
                        </div>
                    )}

                    {/* Inline reply form */}
                    {replyingTo === node.id && (
                        <form onSubmit={(e) => handleReply(e, node.id)} className="mt-3 flex gap-2">
                            <input
                                type="text"
                                value={replyContent}
                                onChange={(e) => setReplyContent(e.target.value)}
                                placeholder="Write reply..."
                                required
                                className="w-full px-2.5 py-1.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-[11px] text-slate-200 outline-none placeholder-slate-700"
                            />
                            <button
                                type="submit"
                                className="px-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold cursor-pointer"
                            >
                                Send
                            </button>
                        </form>
                    )}
                </div>

                {hasReplies && node.replies!.map((reply) => renderComment(reply, depth + 1))}
            </div>
        );
    };

    return (
        <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-xl space-y-6">
            <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2 border-b border-slate-800/60 pb-4">
                <MessageSquare className="w-4 h-4 text-indigo-400" />
                Comments & Discussions
            </h3>

            {/* Comment list */}
            <div className="space-y-4 max-h-[400px] overflow-y-auto pr-1">
                {comments.length === 0 ? (
                    <div className="text-xs text-slate-600 italic py-4 text-center">
                        No comments found. Start the discussion!
                    </div>
                ) : (
                    comments.map((rootComment) => renderComment(rootComment))
                )}
            </div>

            {/* Primary comment Form */}
            <form onSubmit={handleCreate} className="flex gap-3 border-t border-slate-800/60 pt-4">
                <input
                    type="text"
                    value={newComment}
                    onChange={(e) => setNewComment(e.target.value)}
                    placeholder="Type comments, drawings details, questions..."
                    required
                    className="w-full px-3 py-2.5 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-xl text-xs text-slate-200 outline-none placeholder-slate-700"
                />
                <button
                    type="submit"
                    className="px-4 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer"
                >
                    <Send className="w-3.5 h-3.5" />
                    Comment
                </button>
            </form>
        </div>
    );
}
