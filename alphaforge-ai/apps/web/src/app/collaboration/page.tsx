'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Layers, Users, MessageSquare, Shield, Activity, BookOpen, Lock, Terminal, CloudLightning } from 'lucide-react';
import { WorkspaceManager } from '../../components/collaboration/WorkspaceManager';
import { CollaborationSidebar } from '../../components/collaboration/CollaborationSidebar';
import { CommentPanel } from '../../components/collaboration/CommentPanel';
import { ActivityFeed } from '../../components/collaboration/ActivityFeed';
import { KnowledgeLibrary } from '../../components/collaboration/KnowledgeLibrary';
import { PermissionManager } from '../../components/collaboration/PermissionManager';
import { ReviewDashboard } from '../../components/collaboration/ReviewDashboard';
import { toast } from 'sonner';

interface PresenceUser {
    user_id: string;
    username: string;
    resource_type?: string;
    resource_id?: string;
    activity?: 'editing' | 'viewing' | 'idle';
    cursor?: any;
}

interface Comment {
    id: string;
    parent_id: string | null;
    content: string;
    is_resolved: boolean;
    is_pinned: boolean;
    created_at: string;
    user: { id: string; username: string; display_name: string };
    metadata?: any;
    replies?: Comment[];
}

export default function CollaborationDashboard() {
    // ---------------------------------------------------------------------------
    // Mock Core Data States (Pre-populated for instant client evaluation)
    // ---------------------------------------------------------------------------
    const [workspaces, setWorkspaces] = useState([
        { id: 'ws-1111-1111', name: 'Alpha Forge Research Core', description: 'Main quantitative trading strategies', role: 'administrator', organization_id: 'org-1' },
        { id: 'ws-2222-2222', name: 'BTC Alpha Testing Suite', description: 'High frequency crypto backtests', role: 'editor', organization_id: 'org-1' },
        { id: 'ws-3333-3333', name: 'Nifty Options Flow', description: 'Derivatives strategy workspace', role: 'viewer', organization_id: 'org-1' }
    ]);
    const [activeWorkspaceId, setActiveWorkspaceId] = useState<string>('ws-1111-1111');

    const [members, setMembers] = useState([
        { user_id: 'user-1', username: 'alex_quant', display_name: 'Alex Rivera', email: 'alex@alphaforge.ai', role: 'administrator', joined_at: new Date().toISOString() },
        { user_id: 'user-2', username: 'ria_dev', display_name: 'Ria Sharma', email: 'ria@alphaforge.ai', role: 'editor', joined_at: new Date().toISOString() },
        { user_id: 'user-3', username: 'sarah_risk', display_name: 'Sarah Connor', email: 'sarah@alphaforge.ai', role: 'reviewer', joined_at: new Date().toISOString() }
    ]);

    const [onlineUsers, setOnlineUsers] = useState<PresenceUser[]>([
        { user_id: 'user-2', username: 'ria_dev', activity: 'editing' as const, resource_type: 'strategy', resource_id: 'RELIANCE_SMA_V1' },
        { user_id: 'user-3', username: 'sarah_risk', activity: 'viewing' as const, resource_type: 'report', resource_id: 'q3-market-outlook' }
    ]);

    const [comments, setComments] = useState<Comment[]>([
        {
            id: 'c-1',
            parent_id: null,
            content: 'Let\'s modify the Stop Loss from 1.5% to 1.2% in our RELIANCE backtest. The current drawdown on high-volatility days is peaking higher than expected.',
            is_resolved: false,
            is_pinned: true,
            created_at: new Date(Date.now() - 3600000).toISOString(),
            user: { id: 'user-2', username: 'ria_dev', display_name: 'Ria Sharma' },
            metadata: { chartIndex: 432 }
        },
        {
            id: 'c-2',
            parent_id: 'c-1',
            content: 'Agreed. Tested v1.2 with 1.2% and saw Sharpe Ratio improve to 2.45.',
            is_resolved: false,
            is_pinned: false,
            created_at: new Date(Date.now() - 1800000).toISOString(),
            user: { id: 'user-1', username: 'alex_quant', display_name: 'Alex Rivera' }
        }
    ]);

    const [feedEvents, setFeedEvents] = useState([
        {
            id: 'evt-1',
            resource_type: 'strategy',
            resource_id: 'RELIANCE_SMA_V1',
            event_type: 'comment_create',
            timestamp: new Date(Date.now() - 3600000).toISOString(),
            user: { id: 'user-2', username: 'ria_dev' }
        },
        {
            id: 'evt-2',
            resource_type: 'strategy',
            resource_id: 'RELIANCE_SMA_V1',
            event_type: 'approval_submit',
            timestamp: new Date(Date.now() - 600000).toISOString(),
            previous_version: '1.1',
            new_version: '1.2',
            user: { id: 'user-1', username: 'alex_quant' }
        }
    ]);

    const [knowledgeItems, setKnowledgeItems] = useState([
        {
            id: 'k-1',
            title: 'Optimizing Mean Reversion on Mean-Reverting Spread Pairs',
            content: 'When trading cointegrated pairs like crude and heating oil, scale entry thresholds by ADR rather than pure standard dev to prevent early entry on regime switch windows.',
            category: 'best_practice',
            created_at: new Date(Date.now() - 86400000 * 2).toISOString(),
            creator: { id: 'user-1', username: 'alex_quant', display_name: 'Alex Rivera' }
        },
        {
            id: 'k-2',
            title: 'Reliance Backtesting Framework Configuration Guide',
            content: 'Verify execution delays are set to 50ms slippage default parameters otherwise transaction fees will skew performance metrics.',
            category: 'template',
            created_at: new Date(Date.now() - 86400000).toISOString(),
            creator: { id: 'user-2', username: 'ria_dev', display_name: 'Ria Sharma' }
        }
    ]);

    // WebSocket / connection state
    const [isConnected, setIsConnected] = useState(false);
    const wsRef = useRef<WebSocket | null>(null);

    // Active screen navigation tab
    const [activeTab, setActiveTab] = useState<'discussions' | 'pipelines' | 'knowledge' | 'sharing'>('discussions');

    // ---------------------------------------------------------------------------
    // WebSocket real-time synchronization loop
    // ---------------------------------------------------------------------------
    useEffect(() => {
        if (!activeWorkspaceId) return;

        // In production local dev: join WebSocket on port 8000
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.hostname}:8000/ws/collaboration/${activeWorkspaceId}?token=mock-user-session-token`;

        console.log(`Connecting to Collaboration Sync WS: ${wsUrl}`);
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
            setIsConnected(true);
            toast.success('Real-time collaboration synchronizer connected');
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (data.type === 'presence_joingroup') {
                    toast.info(`@${data.user.username} entered the workspace`);
                    setOnlineUsers(prev => {
                        if (prev.some(u => u.user_id === data.user.id)) return prev;
                        return [...prev, { user_id: data.user.id, username: data.user.username }];
                    });
                } else if (data.type === 'presence_leavegroup') {
                    toast.info(`@${data.username} left the workspace`);
                    setOnlineUsers(prev => prev.filter(u => u.username !== data.username));
                } else if (data.type === 'presence_update') {
                    setOnlineUsers(prev => {
                        const next = prev.filter(u => u.user_id !== data.user_id);
                        next.push({
                            user_id: data.user_id,
                            username: data.username,
                            activity: data.activity,
                            resource_type: data.resource_type,
                            resource_id: data.resource_id
                        });
                        return next;
                    });
                } else if (data.type === 'collaboration_event') {
                    // Inject live backend event
                    toast.message(`Event: ${data.payload.event_type}`, {
                        description: `Resource: ${data.payload.resource_id}`
                    });
                    setFeedEvents(prev => [data.payload, ...prev]);
                }
            } catch (err) {
                console.error('Failed parsing WS message:', err);
            }
        };

        ws.onerror = (e) => {
            console.warn('WebSocket connection errored', e);
        };

        ws.onclose = () => {
            setIsConnected(false);
            console.log('Collaboration WS disconnected');
        };

        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, [activeWorkspaceId]);

    // ---------------------------------------------------------------------------
    // Action Handlers
    // ---------------------------------------------------------------------------
    const handleSwitchWorkspace = async (id: string) => {
        setActiveWorkspaceId(id);
        toast.info('Workspace switched successfully');
    };

    const handleCreateWorkspace = async (name: string, description: string) => {
        const newWs = {
            id: `ws-${Date.now()}`,
            name,
            description,
            role: 'administrator',
            organization_id: 'org-1'
        };
        setWorkspaces(prev => [...prev, newWs]);
        setActiveWorkspaceId(newWs.id);

        // Push event
        const wsCreateEvent = {
            id: `evt-${Date.now()}`,
            resource_type: 'workspace',
            resource_id: name,
            event_type: 'workspace_create',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' }
        };
        setFeedEvents(prev => [wsCreateEvent, ...prev]);
        toast.success(`Created workspace: ${name}`);
    };

    const handleInviteMember = async (email: string, role: string) => {
        const username = email.split('@')[0];
        const newMember = {
            user_id: `user-${Date.now()}`,
            username,
            display_name: username.toUpperCase(),
            email,
            role,
            joined_at: new Date().toISOString()
        };
        setMembers(prev => [...prev, newMember]);

        // Push event
        const inviteEvent = {
            id: `evt-${Date.now()}`,
            resource_type: 'member',
            resource_id: email,
            event_type: 'member_invite',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' }
        };
        setFeedEvents(prev => [inviteEvent, ...prev]);

        // If websocket is running, send presence broadcast
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify({
                type: ' присутствие',
                text: `${email} invited`
            }));
        }
    };

    const handleShareResource = async (resourceType: string, resourceId: string, accessLevel: string, visibility: string) => {
        const shareEvent = {
            id: `evt-${Date.now()}`,
            resource_type: resourceType,
            resource_id: resourceId,
            event_type: 'resource_shared',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' },
            metadata: { access_level: accessLevel, visibility }
        };
        setFeedEvents(prev => [shareEvent, ...prev]);
    };

    const handleSubmitComment = async (content: string, parentId?: string) => {
        const newComm = {
            id: `c-${Date.now()}`,
            parent_id: parentId || null,
            content,
            is_resolved: false,
            is_pinned: false,
            created_at: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant', display_name: 'Alex Rivera' }
        };

        if (parentId) {
            // Append child reply recursively
            setComments(prev => prev.map(c => {
                if (c.id === parentId) {
                    return {
                        ...c,
                        replies: [...(c.replies || []), newComm]
                    };
                }
                return c;
            }));
        } else {
            setComments(prev => [...prev, newComm]);
        }

        // Log to live feed
        setFeedEvents(prev => [{
            id: `evt-${Date.now()}`,
            resource_type: 'strategy',
            resource_id: 'RELIANCE_SMA_V1',
            event_type: 'comment_create',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' }
        }, ...prev]);
    };

    const handleCommentResolve = async (id: string, isResolved: boolean) => {
        setComments(prev => prev.map(c => {
            if (c.id === id) return { ...c, is_resolved: isResolved };
            return c;
        }));

        setFeedEvents(prev => [{
            id: `evt-${Date.now()}`,
            resource_type: 'strategy',
            resource_id: 'RELIANCE_SMA_V1',
            event_type: 'comment_resolve',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' }
        }, ...prev]);
        toast.info(isResolved ? 'Thread marked as resolved' : 'Thread reopened');
    };

    const handleCommentPin = async (id: string, isPinned: boolean) => {
        setComments(prev => prev.map(c => {
            if (c.id === id) return { ...c, is_pinned: isPinned };
            return c;
        }));

        setFeedEvents(prev => [{
            id: `evt-${Date.now()}`,
            resource_type: 'strategy',
            resource_id: 'RELIANCE_SMA_V1',
            event_type: 'comment_pin',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' }
        }, ...prev]);
        toast.info(isPinned ? 'Comment pinned to top' : 'Comment unpinned');
    };

    const handleSubmitReviewWorkflow = async (resourceType: string, resourceId: string, reviewerIds: string[]) => {
        const newWorkflowEvent = {
            id: `evt-${Date.now()}`,
            resource_type: resourceType,
            resource_id: resourceId,
            event_type: 'approval_submit',
            timestamp: new Date().toISOString(),
            previous_version: '1.0',
            new_version: '1.1',
            user: { id: 'user-1', username: 'alex_quant' }
        };
        setFeedEvents(prev => [newWorkflowEvent, ...prev]);
        toast.success(`Submitted "${resourceId}" to review pipeline`);
    };

    const handleReviewDecision = async (workflowId: string, status: 'approved' | 'rejected', comments: string) => {
        const decisionEvent = {
            id: `evt-${Date.now()}`,
            resource_type: 'review_workflow',
            resource_id: workflowId,
            event_type: status === 'approved' ? 'workflow_approved' : 'workflow_rejected',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' },
            metadata: { comments }
        };
        setFeedEvents(prev => [decisionEvent, ...prev]);
        toast.success(`Workflow decision casted: ${status.toUpperCase()}`);
    };

    const handleCreateKnowledgeItem = async (title: string, content: string, category: string) => {
        const newItem = {
            id: `k-${Date.now()}`,
            title,
            content,
            category,
            created_at: new Date().toISOString(),
            creator: { id: 'user-1', username: 'alex_quant', display_name: 'Alex Rivera' }
        };
        setKnowledgeItems(prev => [newItem, ...prev]);

        // Audit log
        setFeedEvents(prev => [{
            id: `evt-${Date.now()}`,
            resource_type: 'knowledge_item',
            resource_id: title,
            event_type: 'knowledge_publish',
            timestamp: new Date().toISOString(),
            user: { id: 'user-1', username: 'alex_quant' }
        }, ...prev]);
        toast.success('Knowledge article posted successfully');
    };

    return (
        <div className="min-h-screen bg-[hsl(222,47%,4%)] text-slate-100 font-sans antialiased selection:bg-indigo-500/30">
            {/* Ambient Background Glows */}
            <div className="absolute top-0 left-1/4 w-96 h-96 bg-indigo-600/10 rounded-full blur-3xl pointer-events-none" />
            <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-emerald-500/5 rounded-full blur-3xl pointer-events-none" />

            <div className="max-w-7xl mx-auto px-4 py-8 relative space-y-8">
                {/* Header */}
                <header className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 bg-slate-900/40 border border-slate-800/80 rounded-2xl backdrop-blur-xl">
                    <div>
                        <div className="flex items-center gap-2">
                            <span className="p-2 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/20">
                                <CloudLightning className="w-5 h-5" />
                            </span>
                            <h1 className="text-xl font-bold bg-gradient-to-r from-slate-100 via-slate-205 to-indigo-400 bg-clip-text text-transparent">
                                AlphaForge Collaboration Platform
                            </h1>
                        </div>
                        <p className="text-xs text-slate-400 mt-1">
                            Event-driven sharing, real-time presence and strategy validation workflows
                        </p>
                    </div>

                    <div className="flex items-center gap-3">
                        {/* Live state connection banner */}
                        <div className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-xl border ${isConnected
                            ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                            : 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                            }`}>
                            <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-emerald-500 animate-pulse' : 'bg-red-500'}`} />
                            <span>{isConnected ? 'Sync Engine Online' : 'Sync Engine Offline'}</span>
                        </div>
                    </div>
                </header>

                {/* Dashboard layout */}
                <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-4 gap-6">
                    {/* Left Panel: Switching Workspaces */}
                    <div className="lg:col-span-1 space-y-6">
                        <WorkspaceManager
                            workspaces={workspaces}
                            activeWorkspaceId={activeWorkspaceId}
                            members={members}
                            onSwitch={handleSwitchWorkspace}
                            onCreate={handleCreateWorkspace}
                            onInvite={handleInviteMember}
                        />

                        <CollaborationSidebar
                            onlineUsers={onlineUsers}
                            isConnected={isConnected}
                        />
                    </div>

                    {/* Center Workspace Area */}
                    <div className="lg:col-span-3 space-y-6">
                        {/* Tab Selector navigation bar */}
                        <div className="bg-slate-900/60 border border-slate-800/80 p-2.5 rounded-2xl flex items-center gap-2 overflow-x-auto">
                            <button
                                onClick={() => setActiveTab('discussions')}
                                className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-xl transition ${activeTab === 'discussions'
                                    ? 'bg-indigo-600 text-white shadow-md'
                                    : 'text-slate-400 hover:text-slate-200'
                                    } cursor-pointer`}
                            >
                                <MessageSquare className="w-4 h-4" />
                                Discussions (Comments)
                            </button>

                            <button
                                onClick={() => setActiveTab('pipelines')}
                                className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-xl transition ${activeTab === 'pipelines'
                                    ? 'bg-indigo-600 text-white shadow-md'
                                    : 'text-slate-400 hover:text-slate-200'
                                    } cursor-pointer`}
                            >
                                <Shield className="w-4 h-4" />
                                Review Workflows
                            </button>

                            <button
                                onClick={() => setActiveTab('knowledge')}
                                className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-xl transition ${activeTab === 'knowledge'
                                    ? 'bg-indigo-600 text-white shadow-md'
                                    : 'text-slate-400 hover:text-slate-200'
                                    } cursor-pointer`}
                            >
                                <BookOpen className="w-4 h-4" />
                                Knowledge Library
                            </button>

                            <button
                                onClick={() => setActiveTab('sharing')}
                                className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-xl transition ${activeTab === 'sharing'
                                    ? 'bg-indigo-600 text-white shadow-md'
                                    : 'text-slate-400 hover:text-slate-200'
                                    } cursor-pointer`}
                            >
                                <Lock className="w-4 h-4" />
                                Sharing & Permissions
                            </button>
                        </div>

                        {/* Active Area Rendering */}
                        <div className="space-y-6">
                            {activeTab === 'discussions' && (
                                <CommentPanel
                                    comments={comments}
                                    onSubmitComment={handleSubmitComment}
                                    onResolve={handleCommentResolve}
                                    onPin={handleCommentPin}
                                />
                            )}

                            {activeTab === 'pipelines' && (
                                <ReviewDashboard
                                    members={members}
                                    onSubmitReview={handleSubmitReviewWorkflow}
                                    onReviewDecision={handleReviewDecision}
                                />
                            )}

                            {activeTab === 'knowledge' && (
                                <KnowledgeLibrary
                                    items={knowledgeItems}
                                    onCreateItem={handleCreateKnowledgeItem}
                                />
                            )}

                            {activeTab === 'sharing' && (
                                <PermissionManager
                                    onShare={handleShareResource}
                                />
                            )}

                            {/* Always visible activity feed for audit compliance */}
                            <ActivityFeed events={feedEvents} />
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
