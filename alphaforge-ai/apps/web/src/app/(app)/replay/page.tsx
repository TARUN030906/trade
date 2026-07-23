'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Play, RotateCcw, AlertCircle, Sparkles, TrendingUp, Cpu, GitCommit } from 'lucide-react';

import { ReplayControls } from '../../../components/replay/ReplayControls';
import { TimelineSlider } from '../../../components/replay/TimelineSlider';
import { SpeedControl } from '../../../components/replay/SpeedControl';
import { BookmarksPanel } from '../../../components/replay/BookmarksPanel';
import { SessionManager } from '../../../components/replay/SessionManager';
import { BranchComparison } from '../../../components/replay/BranchComparison';

export default function ReplayPage() {
    const [sessions, setSessions] = useState<any[]>([]);
    const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
    const [status, setStatus] = useState('paused');
    const [speed, setSpeed] = useState<number | string>(1.0);
    const [startTime, setStartTime] = useState('2026-07-21T09:00:00Z');
    const [endTime, setEndTime] = useState('2026-07-21T15:30:00Z');
    const [currentTime, setCurrentTime] = useState('2026-07-21T09:00:00Z');

    const [bookmarks, setBookmarks] = useState<any[]>([]);
    const [checkpoints, setCheckpoints] = useState<any[]>([]);
    const [branches, setBranches] = useState<any[]>([]);

    // Simulated states representing live replay metrics update from websocket ticks
    const [priceHistory, setPriceHistory] = useState<any[]>([]);
    const [currentPrice, setCurrentPrice] = useState<number | null>(null);
    const [portfolioValue, setPortfolioValue] = useState(100000);
    const [tradesCount, setTradesCount] = useState(0);
    const [signalsCount, setSignalsCount] = useState(0);
    const [sentimentText, setSentimentText] = useState('Neutral');

    const socketRef = useRef<WebSocket | null>(null);

    // Load registered replay sessions on start
    useEffect(() => {
        // Fetch sessions
        const fetchInitial = async () => {
            const dummyWorkspaceId = '00000000-0000-0000-0000-000000000000';
            // Start sessions list mock
            setSessions([
                {
                    id: '1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d',
                    name: 'NIFTY Expiry Breakdown Replay',
                    workspace_id: dummyWorkspaceId,
                    start_time: '2026-07-21T09:00:00Z',
                    end_time: '2026-07-21T15:30:00Z',
                    speed: 1.0,
                    status: 'paused',
                    virtual_time: '2026-07-21T09:00:00Z'
                }
            ]);
        };
        fetchInitial();
    }, []);

    // Setup Websocket listener when active session changes
    useEffect(() => {
        if (!activeSessionId) return;

        // Establish connection
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host || 'localhost:8000';
        const wsUrl = `${protocol}//${host}/ws/replay/${activeSessionId}?token=test_token`;

        const ws = new WebSocket(wsUrl);
        socketRef.current = ws;

        ws.onopen = () => {
            console.log('Replay WebSocket Connected');
        };

        ws.onmessage = (event) => {
            const payload = JSON.parse(event.data);

            // Handle updates
            if (payload.event_type === 'replay:tick') {
                const tickVal = parseFloat(payload.data.price || payload.data.last_price);
                setCurrentPrice(tickVal);
                setPriceHistory(prev => [...prev.slice(-30), tickVal]);
                setCurrentTime(payload.virtual_timestamp);

                // Increment portfolio metrics on tick updates
                setPortfolioValue(prev => prev + (Math.random() - 0.48) * 120);
                if (Math.random() > 0.95) setTradesCount(c => c + 1);
                if (Math.random() > 0.9) setSignalsCount(c => c + 1);
            } else if (payload.event_type === 'replay:news') {
                setSentimentText(`${payload.data.title} (${payload.data.sentiment_score > 0 ? 'Bullish' : 'Bearish'})`);
                setCurrentTime(payload.virtual_timestamp);
            } else if (payload.event_type === 'replay:complete') {
                setStatus('completed');
                setCurrentTime(payload.virtual_timestamp);
            } else if (payload.type === 'clock_status') {
                setStatus(payload.payload.status);
                setSpeed(payload.payload.playback_speed);
                setCurrentTime(payload.payload.virtual_time);
            }
        };

        ws.onclose = () => {
            console.log('Replay WebSocket Disconnected');
        };

        return () => {
            ws.close();
            socketRef.current = null;
        };
    }, [activeSessionId]);

    // Send control message to websocket or HTTP fallback
    const sendControl = (action: string, spd?: number | string, seekTime?: string) => {
        if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
            socketRef.current.send(JSON.stringify({
                type: 'control_clock',
                action,
                speed: spd,
                seek_to: seekTime
            }));
        } else {
            // Local updates if offline
            if (action === 'play') setStatus('playing');
            if (action === 'pause') setStatus('paused');
            if (spd !== undefined) setSpeed(spd);
            if (seekTime) setCurrentTime(seekTime);
        }
    };

    const handleCreateSession = async (name: string, symbol: string, startISO: string, endISO: string) => {
        const dummyWorkspaceId = '00000000-0000-0000-0000-000000000000';
        const newSess = {
            id: crypto.randomUUID(),
            name,
            workspace_id: dummyWorkspaceId,
            start_time: startISO,
            end_time: endISO,
            speed: 1.0,
            status: 'paused',
            virtual_time: startISO,
            additional_metadata: { symbol }
        };
        setSessions(prev => [newSess, ...prev]);
        setActiveSessionId(newSess.id);
        setStatus('paused');
        setSpeed(1.0);
        setStartTime(startISO);
        setEndTime(endISO);
        setCurrentTime(startISO);
    };

    const handleSwitchSession = (id: string) => {
        const target = sessions.find(s => s.id === id);
        if (target) {
            setActiveSessionId(target.id);
            setStatus(target.status);
            setSpeed(target.speed);
            setStartTime(target.start_time);
            setEndTime(target.end_time);
            setCurrentTime(target.virtual_time || target.start_time);
            setBookmarks([]);
            setCheckpoints([]);
            setPriceHistory([]);
            setCurrentPrice(null);
        }
    };

    const handleCreateBookmark = async (name: string, description: string) => {
        const newBm = {
            id: crypto.randomUUID(),
            name,
            description,
            timestamp: currentTime
        };
        setBookmarks(prev => [newBm, ...prev]);
    };

    const handleCreateCheckpoint = async () => {
        const newCp = {
            checkpoint_id: crypto.randomUUID(),
            virtual_timestamp: currentTime,
            playback_speed: typeof speed === 'number' ? speed : 100
        };
        setCheckpoints(prev => [newCp, ...prev]);

        // Add to branches comparing snapshots
        setBranches(prev => [
            ...prev.filter(b => b.sessionId !== activeSessionId),
            {
                sessionId: activeSessionId || crypto.randomUUID(),
                sessionName: sessions.find(s => s.id === activeSessionId)?.name || 'Base Replay',
                virtualTime: currentTime,
                portfolioValue: portfolioValue,
                totalPnL: portfolioValue - 100000,
                tradeCount: tradesCount,
                activeSignalsCount: signalsCount
            }
        ]);
    };

    const handleRestoreCheckpoint = async (id: string) => {
        const cp = checkpoints.find(c => c.checkpoint_id === id);
        if (cp) {
            sendControl('seek', cp.playback_speed, cp.virtual_timestamp);
        }
    };

    const handleBranchSession = async (id: string, nameName: string) => {
        const cp = checkpoints.find(c => c.checkpoint_id === id);
        if (cp) {
            const branchedSess = {
                id: crypto.randomUUID(),
                name: `${nameName} (Branched)`,
                workspace_id: '00000000-0000-0000-0000-000000000000',
                start_time: startTime,
                end_time: endTime,
                speed: cp.playback_speed,
                status: 'paused',
                virtual_time: cp.virtual_timestamp
            };
            setSessions(prev => [branchedSess, ...prev]);
            handleSwitchSession(branchedSess.id);
        }
    };

    return (
        <main className="min-h-screen bg-slate-950 text-slate-100 p-6 md:p-10 space-y-8">
            {/* Header section representing dashboard controls */}
            <div className="flex flex-col md:flex-row md:items-center justify-between border-b border-slate-900 pb-6 gap-4">
                <div>
                    <h1 className="text-xl md:text-2xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 via-teal-400 to-emerald-400 flex items-center gap-2">
                        <Cpu className="w-6 h-6 text-indigo-400" />
                        Simulation Replay Center
                    </h1>
                    <p className="text-xs text-slate-500 mt-1">
                        Replay historical sessions deterministically. Manage time, checkpoints, and compare strategy outcomes.
                    </p>
                </div>

                <div className="flex gap-2">
                    <span className="px-3 py-1.5 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 text-xs font-semibold flex items-center gap-1.5">
                        <Sparkles className="w-3.5 h-3.5" />
                        Mock Workspace Node
                    </span>
                </div>
            </div>

            {/* Main content split */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Left Area - Replay Engine Panel */}
                <div className="lg:col-span-2 space-y-6">
                    {activeSessionId ? (
                        <>
                            {/* Visual Timeline details */}
                            <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl space-y-6">
                                <div className="flex justify-between items-center">
                                    <div className="text-xs font-bold text-slate-350 flex items-center gap-2">
                                        <TrendingUp className="w-4 h-4 text-emerald-450" />
                                        Interactive Controls
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-950/60 text-slate-400 border border-slate-700/30">
                                            Status: <span className="font-bold text-emerald-400 capitalize">{status}</span>
                                        </span>
                                    </div>
                                </div>

                                <TimelineSlider
                                    startTime={startTime}
                                    endTime={endTime}
                                    currentTime={currentTime}
                                    bookmarks={bookmarks}
                                    onSeek={(ts) => sendControl('seek', speed, ts)}
                                />

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    <ReplayControls
                                        status={status}
                                        onPlay={() => sendControl('play')}
                                        onPause={() => sendControl('pause')}
                                        onStepForward={() => sendControl('step_forward')}
                                        onStepBackward={() => sendControl('step_backward')}
                                        onReset={() => sendControl('seek', speed, startTime)}
                                    />
                                    <SpeedControl
                                        currentSpeed={speed}
                                        onSpeedChange={(s) => sendControl('seek', s)}
                                    />
                                </div>
                            </div>

                            {/* Live charts & events logs */}
                            <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl grid grid-cols-1 md:grid-cols-3 gap-6">
                                <div className="bg-slate-950/40 border border-slate-900 rounded-xl p-4 flex flex-col justify-between h-28">
                                    <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider">Simulated Ticks ($)</span>
                                    <div className="text-xl font-bold font-mono text-slate-200">
                                        {currentPrice ? `$${currentPrice.toFixed(2)}` : 'Wait Ticks...'}
                                    </div>
                                    <div className="text-[9px] text-indigo-400 truncate font-mono">
                                        Cache: {priceHistory.length} events logged
                                    </div>
                                </div>
                                <div className="bg-slate-950/40 border border-slate-900 rounded-xl p-4 flex flex-col justify-between h-28">
                                    <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider">Virtual PnL</span>
                                    <div className="text-xl font-bold font-mono text-emerald-400">
                                        +${(portfolioValue - 100000).toFixed(2)}
                                    </div>
                                    <div className="text-[9px] text-slate-450 font-mono">
                                        Trades: {tradesCount} | Signals: {signalsCount}
                                    </div>
                                </div>
                                <div className="bg-slate-950/40 border border-slate-900 rounded-xl p-4 flex flex-col justify-between h-28">
                                    <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider">Live News & Sentiment</span>
                                    <div className="text-xs font-semibold text-slate-300 line-clamp-2">
                                        {sentimentText}
                                    </div>
                                    <div className="text-[9px] text-slate-500 font-mono flex items-center gap-1">
                                        <AlertCircle className="w-3 h-3 text-slate-450" />
                                        Deterministic timeline feed
                                    </div>
                                </div>
                            </div>
                        </>
                    ) : (
                        <div className="p-8 bg-slate-900/40 border border-slate-800/80 rounded-2xl text-center space-y-3">
                            <GitCommit className="w-12 h-12 text-slate-650 mx-auto animate-bounce" />
                            <h3 className="text-sm font-bold text-slate-300">No session loaded</h3>
                            <p className="text-xs text-slate-500 max-w-xs mx-auto">
                                Select or create a replay session template from the manager on the right to start executing simulation ticks.
                            </p>
                        </div>
                    )}

                    <BranchComparison snapshots={branches} />
                </div>

                {/* Right Area - Manager Panel */}
                <div className="space-y-6">
                    <SessionManager
                        sessions={sessions}
                        activeSessionId={activeSessionId}
                        onCreateSession={handleCreateSession}
                        onSwitchSession={handleSwitchSession}
                    />

                    {activeSessionId && (
                        <BookmarksPanel
                            bookmarks={bookmarks}
                            checkpoints={checkpoints}
                            currentTime={currentTime}
                            onCreateBookmark={handleCreateBookmark}
                            onSeekBookmark={(ts) => sendControl('seek', speed, ts)}
                            onCreateCheckpoint={handleCreateCheckpoint}
                            onRestoreCheckpoint={handleRestoreCheckpoint}
                            onBranchSession={handleBranchSession}
                        />
                    )}
                </div>
            </div>
        </main>
    );
}
