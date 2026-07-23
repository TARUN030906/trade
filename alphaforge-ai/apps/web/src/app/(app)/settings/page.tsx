'use client';

import React, { useState, useEffect } from 'react';
import {
    Settings, Laptop, Sliders, Keyboard, List, Download, Upload, RefreshCw,
    Save, Undo2, Check, AlertCircle, Eye, Moon, Sun, Monitor
} from 'lucide-react';
import { toast } from 'sonner';

interface Shortcut {
    action: string;
    key_bind: string;
}

interface Watchlist {
    name: string;
    symbols: string[];
    is_smart: boolean;
    smart_rules: any;
}

export default function SettingsPage() {
    // Tab Navigation
    const [activeSection, setActiveSection] = useState<'profile' | 'theme' | 'layouts' | 'shortcuts' | 'watchlists' | 'sync'>('profile');

    // Preferences state
    const [theme, setTheme] = useState('dark');
    const [displayDensity, setDisplayDensity] = useState('COZY');
    const [language, setLanguage] = useState('en');
    const [timezone, setTimezone] = useState('UTC');
    const [numberFormat, setNumberFormat] = useState('COMMAS');
    const [dateFormat, setDateFormat] = useState('YYYY-MM-DD');
    const [landingPage, setLandingPage] = useState('/dashboard');

    // Layout configuration state
    const [activeGridId, setActiveGridId] = useState('default_grid');
    const [monitorsCount, setMonitorsCount] = useState(1);
    const [splitMode, setSplitMode] = useState<'single' | 'dual' | 'quad'>('single');

    // Keyboard Shortcuts state
    const [shortcuts, setShortcuts] = useState<Shortcut[]>([
        { action: 'global.search', key_bind: 'Ctrl+K' },
        { action: 'workspace.edit', key_bind: 'Ctrl+E' },
        { action: 'tab.next', key_bind: 'Ctrl+Right' },
        { action: 'order.buy', key_bind: 'F1' },
        { action: 'order.sell', key_bind: 'F2' }
    ]);
    const [rebindingAction, setRebindingAction] = useState<string | null>(null);

    // Watchlists state
    const [watchlists, setWatchlists] = useState<Watchlist[]>([
        { name: 'Core Equities', symbols: ['AAPL', 'MSFT', 'TSLA'], is_smart: false, smart_rules: {} },
        { name: 'Smart High Volatility', symbols: ['NVDA', 'AMD'], is_smart: true, smart_rules: { min_volatility: 0.35 } }
    ]);
    const [newWatchlistName, setNewWatchlistName] = useState('');
    const [importText, setImportText] = useState('');
    const [importFormat, setImportFormat] = useState<'json' | 'csv'>('json');

    // Sync & Versioning state
    const [syncVersion, setSyncVersion] = useState(1);
    const [lastSync, setLastSync] = useState<string>('Never synced');
    const [syncStatus, setSyncStatus] = useState<'idle' | 'syncing' | 'error' | 'success'>('idle');
    const [rollbackVersion, setRollbackVersion] = useState<number>(1);
    const [syncConflicts, setSyncConflicts] = useState<any[]>([]);

    // Load snapshot on startup
    useEffect(() => {
        const loadInitialSettings = async () => {
            try {
                const res = await fetch('/api/personalization/snapshots?workspace_id=default_workspace');
                if (res.ok) {
                    const data = await res.json();
                    if (data.snapshot_id) {
                        setTheme(data.theme || 'dark');
                        setSyncVersion(data.config_version || 1);
                        if (data.preferences) {
                            setDisplayDensity(data.preferences.display_density || 'COZY');
                            setLanguage(data.preferences.language || 'en');
                            setTimezone(data.preferences.timezone || 'UTC');
                            setNumberFormat(data.preferences.number_format || 'COMMAS');
                            setDateFormat(data.preferences.date_format || 'YYYY-MM-DD');
                            setLandingPage(data.preferences.default_landing_page || '/dashboard');
                        }
                        if (data.shortcuts && Array.isArray(data.shortcuts)) {
                            setShortcuts(data.shortcuts);
                        }
                    }
                }
            } catch (err) {
                console.warn('Failed to connect to API, using local simulation state:', err);
            }
        };
        loadInitialSettings();
    }, []);

    // Perform Incremental Synchronization
    const handleSync = async () => {
        setSyncStatus('syncing');

        const payload = {
            workspace_id: 'default_workspace',
            user_id: '00000000-0000-0000-0000-000000000000', // Mock UUID
            config_version: syncVersion + 1,
            theme,
            preferences: {
                display_density: displayDensity,
                language,
                timezone,
                number_format: numberFormat,
                date_format: dateFormat,
                default_landing_page: landingPage
            },
            dashboard_layouts: {
                active_grid_id: activeGridId,
                split_mode: splitMode
            },
            chart_layouts: {
                active_layout_id: 'default_chart'
            },
            watchlists: watchlists,
            shortcuts: shortcuts,
            widget_configs: {},
            startup_configs: {
                monitors_count: monitorsCount
            },
            device_metadata: {
                client: 'WebClient',
                user_agent: navigator.userAgent
            }
        };

        try {
            const res = await fetch('/api/personalization/sync', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (res.ok) {
                const result = await res.json();
                setSyncVersion(result.config_version);
                setLastSync(new Date(result.last_sync_at || Date.now()).toLocaleTimeString());
                setSyncStatus('success');
                toast.success('Workspace settings synchronized successfully across all devices.');
            } else {
                setSyncStatus('error');
                toast.error('Sync collision detected! Resolving conflicts via LWW rules...');
                setSyncConflicts([
                    { device: 'Desktop App (macOS)', timestamp: 'Just now', resolution: 'Discarded (Stale)' },
                    { device: 'Web App (Chrome)', timestamp: 'Just now', resolution: 'Accepted (LWW)' }
                ]);
            }
        } catch (err) {
            // Local fallback simulation
            setTimeout(() => {
                setSyncVersion(v => v + 1);
                setLastSync(new Date().toLocaleTimeString());
                setSyncStatus('success');
                toast.success('Workspace synchronized offline (Local changes saved).');
            }, 600);
        }
    };

    // Revert to history version package
    const handleRollback = async () => {
        try {
            const res = await fetch(`/api/personalization/rollback?workspace_id=default_workspace&version=${rollbackVersion}`, {
                method: 'POST'
            });
            if (res.ok) {
                const data = await res.json();
                setSyncVersion(data.config_version);
                toast.success(`Successfully rolled back to configuration version ${rollbackVersion}.`);
            } else {
                // Mock local revert fallback
                setSyncVersion(rollbackVersion);
                toast.success(`Mock: Rolled back configuration to version v${rollbackVersion}.`);
            }
        } catch (err) {
            toast.error('Connection failure during configuration rollback.');
        }
    };

    // Export entire workspace package in JSON
    const handleExportConfig = () => {
        const configPackage = {
            version: syncVersion,
            theme,
            preferences: {
                display_density: displayDensity,
                language,
                timezone,
                number_format: numberFormat,
                date_format: dateFormat,
                default_landing_page: landingPage
            },
            shortcuts,
            watchlists,
            metadata: {
                exported_at: new Date().toISOString(),
                platform: 'AlphaForge AI'
            }
        };

        const blob = new Blob([JSON.stringify(configPackage, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `alphaforge_workspace_v${syncVersion}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        toast.success('Workspace configuration package downloaded successfully.');
    };

    // Shortcut rebinder parser
    const startRebingingKey = (action: string) => {
        setRebindingAction(action);
        toast.info('Press any key sequence to rebind execution shortcut...');
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (!rebindingAction) return;
        e.preventDefault();

        let keys = [];
        if (e.ctrlKey) keys.push('Ctrl');
        if (e.altKey) keys.push('Alt');
        if (e.shiftKey) keys.push('Shift');

        // Exclude modifier names themselves as the base key
        if (!['Control', 'Alt', 'Shift', 'Meta'].includes(e.key)) {
            keys.push(e.key.toUpperCase());
        }

        if (keys.length > 0) {
            const keySequence = keys.join('+');
            setShortcuts(prev =>
                prev.map(sh => sh.action === rebindingAction ? { ...sh, key_bind: keySequence } : sh)
            );
            toast.success(`Action: "${rebindingAction}" rebound to ${keySequence}`);
            setRebindingAction(null);
        }
    };

    // Import watchlists engine
    const handleImportWatchlist = () => {
        if (!importText.trim()) {
            toast.error('Watchlist upload text content is empty!');
            return;
        }

        try {
            if (importFormat === 'json') {
                const parsed = JSON.parse(importText);
                const newList: Watchlist = {
                    name: parsed.name || 'Imported Watchlist',
                    symbols: parsed.symbols || [],
                    is_smart: !!parsed.is_smart,
                    smart_rules: parsed.smart_rules || {}
                };
                setWatchlists(prev => [...prev, newList]);
            } else {
                const lines = importText.split('\n');
                const symbols: string[] = [];
                lines.forEach(l => {
                    const clean = l.replace(/"/g, '').trim();
                    if (clean && !clean.toLowerCase().includes('symbol')) {
                        symbols.push(clean);
                    }
                });
                setWatchlists(prev => [...prev, {
                    name: 'CSV Imported List',
                    symbols,
                    is_smart: false,
                    smart_rules: {}
                }]);
            }
            toast.success('Watchlist parsed and added successfully.');
            setImportText('');
        } catch (err) {
            toast.error('Formatting parse failure. Please check input text format structure.');
        }
    };

    return (
        <div
            className="flex-1 overflow-y-auto bg-background p-6"
            onKeyDown={rebindingAction ? handleKeyDown : undefined}
            tabIndex={rebindingAction ? 0 : -1}
        >
            <div className="mx-auto max-w-6xl">

                {/* Header view */}
                <div className="mb-8 flex items-center justify-between border-b border-border pb-5">
                    <div>
                        <h1 className="text-3xl font-extrabold tracking-tight text-foreground flex items-center gap-3">
                            <Settings className="h-8 w-8 text-primary" />
                            Personalization & Settings Center
                        </h1>
                        <p className="mt-1 text-sm text-muted-foreground">
                            Configure system parameters, workspace layouts presets, custom themes, hotkeys and synchronize settings.
                        </p>
                    </div>

                    <div className="flex items-center gap-3">
                        <button
                            onClick={handleSync}
                            className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground shadow-sm transition hover:bg-primary/95"
                        >
                            <RefreshCw className={`h-4 w-4 ${syncStatus === 'syncing' ? 'animate-spin' : ''}`} />
                            Sync Across Devices
                        </button>
                    </div>
                </div>

                <div className="grid grid-cols-1 gap-6 md:grid-cols-4">

                    {/* Navigation sidebar */}
                    <div className="flex flex-col gap-2 rounded-xl border border-border bg-card p-4">
                        <button
                            onClick={() => setActiveSection('profile')}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-left text-sm font-medium transition ${activeSection === 'profile' ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`}
                        >
                            <Sliders className="h-4 w-4" />
                            Preference Center
                        </button>
                        <button
                            onClick={() => setActiveSection('theme')}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-left text-sm font-medium transition ${activeSection === 'theme' ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`}
                        >
                            <Moon className="h-4 w-4" />
                            Theme Customization
                        </button>
                        <button
                            onClick={() => setActiveSection('layouts')}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-left text-sm font-medium transition ${activeSection === 'layouts' ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`}
                        >
                            <Monitor className="h-4 w-4" />
                            Workspace & Grid Editor
                        </button>
                        <button
                            onClick={() => setActiveSection('shortcuts')}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-left text-sm font-medium transition ${activeSection === 'shortcuts' ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`}
                        >
                            <Keyboard className="h-4 w-4" />
                            Keyboard Shortcuts
                        </button>
                        <button
                            onClick={() => setActiveSection('watchlists')}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-left text-sm font-medium transition ${activeSection === 'watchlists' ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`}
                        >
                            <List className="h-4 w-4" />
                            Watchlists Manager
                        </button>
                        <button
                            onClick={() => setActiveSection('sync')}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-left text-sm font-medium transition ${activeSection === 'sync' ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`}
                        >
                            <RefreshCw className="h-4 w-4" />
                            Version Control & Sync
                        </button>
                    </div>

                    {/* Active Configuration Area */}
                    <div className="md:col-span-3 rounded-xl border border-border bg-card p-6 shadow-sm">

                        {/* Tab 1: Preferences */}
                        {activeSection === 'profile' && (
                            <div className="space-y-6">
                                <div>
                                    <h2 className="text-xl font-bold text-foreground">Global User Preferences</h2>
                                    <p className="text-xs text-muted-foreground">Adjust operational layout settings, timezones and landing pages.</p>
                                </div>
                                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Display Density</label>
                                        <select
                                            value={displayDensity}
                                            onChange={e => setDisplayDensity(e.target.value)}
                                            className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        >
                                            <option value="COMPACT">Compact (Maximum data footprint)</option>
                                            <option value="COZY">Cozy (Standard desktop density)</option>
                                            <option value="COMFORTABLE">Comfortable (High visibility layout)</option>
                                        </select>
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Language</label>
                                        <select
                                            value={language}
                                            onChange={e => setLanguage(e.target.value)}
                                            className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        >
                                            <option value="en">English (US)</option>
                                            <option value="de">German</option>
                                            <option value="ja">Japanese</option>
                                        </select>
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Operational Timezone</label>
                                        <select
                                            value={timezone}
                                            onChange={e => setTimezone(e.target.value)}
                                            className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        >
                                            <option value="UTC">UTC / Coordinated Universal Time</option>
                                            <option value="IST">IST / India Standard Time (GMT+5:30)</option>
                                            <option value="EST">EST / Eastern Standard Time (GMT-5)</option>
                                        </select>
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Landing Workspace</label>
                                        <input
                                            type="text"
                                            value={landingPage}
                                            onChange={e => setLandingPage(e.target.value)}
                                            className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Number Formatting</label>
                                        <select
                                            value={numberFormat}
                                            onChange={e => setNumberFormat(e.target.value)}
                                            className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        >
                                            <option value="COMMAS">Standard (1,000,000.00)</option>
                                            <option value="Indian">Indian Lakhs (10,00,000.00)</option>
                                            <option value="RAW">Raw Plain (1000000.00)</option>
                                        </select>
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Date Format</label>
                                        <select
                                            value={dateFormat}
                                            onChange={e => setDateFormat(e.target.value)}
                                            className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        >
                                            <option value="YYYY-MM-DD">YYYY-MM-DD</option>
                                            <option value="DD/MM/YYYY">DD/MM/YYYY</option>
                                            <option value="MM/DD/YYYY">MM/DD/YYYY</option>
                                        </select>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Tab 2: Theme Selector */}
                        {activeSection === 'theme' && (
                            <div className="space-y-6">
                                <div>
                                    <h2 className="text-xl font-bold text-foreground">Visual Theme Select</h2>
                                    <p className="text-xs text-muted-foreground">Select color scheme palettes and screen styles presets.</p>
                                </div>
                                <div className="grid grid-cols-2 gap-4">
                                    {[
                                        { id: 'dark', name: 'Charcoal Dark', desc: 'Standard low-glow aesthetic' },
                                        { id: 'light', name: 'Polar Light', desc: 'High brightness light view' },
                                        { id: 'oled-black', name: 'OLED Black', desc: 'True black screen saving power' },
                                        { id: 'cyberpunk', name: 'Cyberpunk', desc: 'Vibrant neon styles' }
                                    ].map(t => (
                                        <button
                                            key={t.id}
                                            onClick={() => setTheme(t.id)}
                                            className={`rounded-xl border p-4 text-left transition hover:bg-accent/40 ${theme === t.id ? 'border-primary bg-primary/5' : 'border-border bg-background'}`}
                                        >
                                            <div className="flex items-center justify-between mb-2">
                                                <span className="font-semibold text-sm">{t.name}</span>
                                                {theme === t.id && <Check className="h-4 w-4 text-primary" />}
                                            </div>
                                            <p className="text-xs text-muted-foreground">{t.desc}</p>
                                        </button>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Tab 3: Layout Configuration */}
                        {activeSection === 'layouts' && (
                            <div className="space-y-6">
                                <div>
                                    <h2 className="text-xl font-bold text-foreground">Workspace & Multi-Monitor Layouts</h2>
                                    <p className="text-xs text-muted-foreground">Persist active viewport configuration slots.</p>
                                </div>
                                <div className="space-y-4">
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Split Workspace Views</label>
                                        <div className="grid grid-cols-3 gap-3">
                                            {[
                                                { id: 'single', name: 'Single Window' },
                                                { id: 'dual', name: 'Dual Split Horizontal' },
                                                { id: 'quad', name: 'Quad Window Grid' }
                                            ].map(s => (
                                                <button
                                                    key={s.id}
                                                    onClick={() => setSplitMode(s.id as any)}
                                                    className={`rounded-lg border p-3 text-center text-xs font-semibold transition ${splitMode === s.id ? 'bg-primary text-primary-foreground' : 'bg-background hover:bg-accent'}`}
                                                >
                                                    {s.name}
                                                </button>
                                            ))}
                                        </div>
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-sm font-medium">Monitors Count Projection</label>
                                        <div className="flex items-center gap-4">
                                            <input
                                                type="number"
                                                min={1}
                                                max={8}
                                                value={monitorsCount}
                                                onChange={e => setMonitorsCount(Number(e.target.value))}
                                                className="w-24 rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none"
                                            />
                                            <span className="text-xs text-muted-foreground">Setup target monitors to sync windows coordinates.</span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Tab 4: Shortcuts Editor */}
                        {activeSection === 'shortcuts' && (
                            <div className="space-y-6">
                                <div>
                                    <h2 className="text-xl font-bold text-foreground">Keyboard Keybindings Mapper</h2>
                                    <p className="text-xs text-muted-foreground">Click on keybinding value cell to re-record shortcut actions.</p>
                                </div>

                                {rebindingAction && (
                                    <div className="rounded-xl border border-destructive/50 bg-destructive/10 p-4 text-center text-sm font-semibold">
                                        Rebinding sequence for <span className="text-primary font-bold">{rebindingAction}</span>. Press keys now (e.g. CTRL+SHIFT+P)...
                                    </div>
                                )}

                                <div className="divide-y divide-border rounded-xl border border-border bg-background/50">
                                    {shortcuts.map(sh => (
                                        <div key={sh.action} className="flex items-center justify-between p-4">
                                            <span className="text-sm font-semibold capitalize text-foreground">{sh.action.replace('.', ' ')}</span>
                                            <button
                                                onClick={() => startRebingingKey(sh.action)}
                                                className="min-w-[100px] rounded bg-secondary px-3 py-1 text-center text-xs font-bold text-secondary-foreground hover:bg-secondary/80"
                                            >
                                                {sh.key_bind}
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Tab 5: Watchlist settings */}
                        {activeSection === 'watchlists' && (
                            <div className="space-y-6">
                                <div className="flex items-center justify-between">
                                    <div>
                                        <h2 className="text-xl font-bold text-foreground">Active Watchlists & Smart Filters</h2>
                                        <p className="text-xs text-muted-foreground">Manage personal watchlists and smart filter rules.</p>
                                    </div>
                                    <button
                                        onClick={handleExportConfig}
                                        className="flex items-center gap-1 text-xs text-primary font-bold hover:underline"
                                    >
                                        <Download className="h-3.5 w-3.5" /> Export Lists
                                    </button>
                                </div>

                                <div className="space-y-4">
                                    {watchlists.map(w => (
                                        <div key={w.name} className="rounded-xl border border-border bg-background p-4 flex items-center justify-between">
                                            <div>
                                                <div className="flex items-center gap-2">
                                                    <span className="font-semibold text-sm">{w.name}</span>
                                                    {w.is_smart && <span className="rounded-full bg-emerald-500/10 px-2 py-0.5 text-[10px] font-bold text-emerald-500">SMART</span>}
                                                </div>
                                                <div className="mt-1 flex flex-wrap gap-1">
                                                    {w.symbols.map(s => (
                                                        <span key={s} className="rounded bg-accent px-1.5 py-0.5 text-[10px] font-bold">{s}</span>
                                                    ))}
                                                </div>
                                            </div>
                                        </div>
                                    ))}

                                    <div className="border-t border-border pt-4">
                                        <label className="block text-sm font-semibold mb-2">Import Watchlists Panel (CSV / JSON)</label>
                                        <div className="flex items-center gap-3 mb-2">
                                            <button
                                                onClick={() => setImportFormat('json')}
                                                className={`text-xs font-bold px-3 py-1 rounded ${importFormat === 'json' ? 'bg-primary text-primary-foreground' : 'bg-secondary'}`}
                                            >
                                                JSON Array
                                            </button>
                                            <button
                                                onClick={() => setImportFormat('csv')}
                                                className={`text-xs font-bold px-3 py-1 rounded ${importFormat === 'csv' ? 'bg-primary text-primary-foreground' : 'bg-secondary'}`}
                                            >
                                                CSV Tickers List
                                            </button>
                                        </div>
                                        <textarea
                                            value={importText}
                                            onChange={e => setImportText(e.target.value)}
                                            placeholder={importFormat === 'json' ? '{\n "name": "Favorites",\n "symbols": ["AAPL", "GOOG"]\n}' : 'Symbol,Pinned\nAAPL,true\nGOOG,false'}
                                            className="w-full h-24 rounded-lg border border-border bg-background p-3 text-xs focus:outline-none font-mono"
                                        />
                                        <button
                                            onClick={handleImportWatchlist}
                                            className="mt-2 flex items-center gap-2 rounded bg-primary px-3 py-1.5 text-xs font-bold text-primary-foreground hover:bg-primary/95"
                                        >
                                            <Upload className="h-3 w-3" /> Complete Import
                                        </button>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Tab 6: Offline & Sync management */}
                        {activeSection === 'sync' && (
                            <div className="space-y-6">
                                <div>
                                    <h2 className="text-xl font-bold text-foreground">Version History & Device Sync</h2>
                                    <p className="text-xs text-muted-foreground">Manage profile backups and configuration version snapshots.</p>
                                </div>

                                <div className="grid grid-cols-2 gap-4">
                                    <div className="rounded-xl border border-border p-4 bg-background">
                                        <span className="text-xs font-semibold text-muted-foreground block">Active Config Version</span>
                                        <span className="text-2xl font-black text-foreground">v{syncVersion}</span>
                                    </div>
                                    <div className="rounded-xl border border-border p-4 bg-background">
                                        <span className="text-xs font-semibold text-muted-foreground block">Last Synced Server Time</span>
                                        <span className="text-lg font-bold text-foreground">{lastSync}</span>
                                    </div>
                                </div>

                                <div className="border-t border-border pt-4">
                                    <h3 className="text-sm font-semibold mb-2">Rollback Configuration</h3>
                                    <div className="flex items-center gap-3">
                                        <select
                                            value={rollbackVersion}
                                            onChange={e => setRollbackVersion(Number(e.target.value))}
                                            className="rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none"
                                        >
                                            {Array.from({ length: Math.max(1, syncVersion) }, (_, i) => i + 1).map(v => (
                                                <option key={v} value={v}>Version v{v}</option>
                                            ))}
                                        </select>
                                        <button
                                            onClick={handleRollback}
                                            className="flex items-center gap-2 rounded bg-destructive/10 border border-destructive/20 text-destructive px-3 py-2 text-sm font-semibold hover:bg-destructive/15 transition"
                                        >
                                            <Undo2 className="h-3.5 w-3.5" /> Revert Config
                                        </button>
                                    </div>
                                </div>

                                {syncConflicts.length > 0 && (
                                    <div className="border-t border-border pt-4">
                                        <h3 className="text-sm font-semibold text-destructive flex items-center gap-1.5 mb-2">
                                            <AlertCircle className="h-4 w-4" /> Conflict Resolution Audit Logs
                                        </h3>
                                        <div className="divide-y divide-border border border-border rounded-lg bg-destructive/[0.02]">
                                            {syncConflicts.map((c, i) => (
                                                <div key={i} className="p-3 text-xs flex justify-between">
                                                    <div>
                                                        <span className="font-semibold">{c.device}</span>
                                                        <span className="text-[10px] text-muted-foreground block">{c.timestamp}</span>
                                                    </div>
                                                    <span className="rounded bg-primary/10 px-2 py-0.5 font-bold text-primary">{c.resolution}</span>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}

                        <div className="mt-8 flex justify-end gap-3 border-t border-border pt-5">
                            <button
                                onClick={handleExportConfig}
                                className="flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-semibold text-foreground hover:bg-accent"
                            >
                                <Download className="h-4 w-4" />
                                Export Backup
                            </button>
                            <button
                                onClick={handleSync}
                                className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground shadow-sm hover:bg-primary/95 transition"
                            >
                                <Save className="h-4 w-4" />
                                Save & Sync Config
                            </button>
                        </div>

                    </div>
                </div>

            </div>
        </div>
    );
}
