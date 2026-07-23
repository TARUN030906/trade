"use client";

import React, { useEffect, useState } from "react";
import { useWorkspaceStore, DrawingTool, PaneInfo } from "../../store/workspace-store";
import { authClient } from "../../lib/auth-client";
import CustomChart from "./CustomChart";
import IndicatorRegistryModal from "./IndicatorRegistryModal";
import {
    Layout,
    LayoutGrid,
    Trello,
    Maximize2,
    MousePointer2,
    TrendingUp,
    Square,
    Type,
    Magnet,
    Check,
    Save,
    Link,
    Search,
    BookOpen,
    ArrowRight,
    Sparkles,
    Layers,
} from "lucide-react";
import { toast } from "sonner";

export default function ChartWorkspace() {
    const workspaceId = useWorkspaceStore((s) => s.workspaceId);
    const layoutId = useWorkspaceStore((s) => s.layoutId);
    const setLayoutId = useWorkspaceStore((s) => s.setLayoutId);

    const layoutType = useWorkspaceStore((s) => s.layoutType);
    const setLayoutType = useWorkspaceStore((s) => s.setLayoutType);
    const panes = useWorkspaceStore((s) => s.panes);
    const updatePane = useWorkspaceStore((s) => s.updatePane);

    const drawingTool = useWorkspaceStore((s) => s.drawingTool);
    const setDrawingTool = useWorkspaceStore((s) => s.setDrawingTool);
    const magnetMode = useWorkspaceStore((s) => s.magnetMode);
    const toggleMagnetMode = useWorkspaceStore((s) => s.toggleMagnetMode);

    // Sync state selectors
    const syncCrosshair = useWorkspaceStore((s) => s.syncCrosshair);
    const setSyncCrosshair = useWorkspaceStore((s) => s.setSyncCrosshair);
    const syncTimeframe = useWorkspaceStore((s) => s.syncTimeframe);
    const setSyncTimeframe = useWorkspaceStore((s) => s.setSyncTimeframe);
    const syncSymbol = useWorkspaceStore((s) => s.syncSymbol);
    const setSyncSymbol = useWorkspaceStore((s) => s.setSyncSymbol);

    const [selectedPaneIdx, setSelectedPaneIdx] = useState(0);
    const [layoutName, setLayoutName] = useState("My Workspace");
    const [isIndicatorModalOpen, setIsIndicatorModalOpen] = useState(false);

    // Search input for changing the active pane symbol
    const [searchVal, setSearchVal] = useState("");

    // Initialize or load layouts when workspace mounts
    useEffect(() => {
        async function loadLayouts() {
            if (!workspaceId) return;
            try {
                const res = await authClient.get("/workspace/layouts", {
                    params: { workspace_id: workspaceId },
                });
                if (res.data && res.data.length > 0) {
                    const activeLayout = res.data[0];
                    setLayoutId(activeLayout.id);
                    setLayoutName(activeLayout.name);
                    setLayoutType(activeLayout.layout_type);

                    // Re-update pane configs from database
                    if (activeLayout.panes_config && activeLayout.panes_config.length > 0) {
                        activeLayout.panes_config.forEach((pane: any, idx: number) => {
                            updatePane(idx, {
                                symbol: pane.symbol,
                                exchange: pane.exchange || "NSE",
                                timeframe: pane.timeframe,
                                chartType: pane.chart_type || "candlestick",
                                overlays: pane.overlays || [],
                            });
                        });
                    }
                }
            } catch {
                logger.error("Failed to load saved workspace layouts.");
            }
        }
        loadLayouts();
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [workspaceId]);

    // Persists current active layout configurations
    const saveWorkspaceLayout = async () => {
        if (!workspaceId) {
            toast.error("No active user Organization/Workspace identified.");
            return;
        }

        try {
            const payload = {
                id: layoutId || undefined,
                workspace_id: workspaceId,
                name: layoutName,
                layout_type: layoutType,
                panes_config: panes.map((p) => ({
                    symbol: p.symbol,
                    exchange: p.exchange,
                    timeframe: p.timeframe,
                    chart_type: p.chartType,
                    overlays: p.overlays,
                })),
                preferences: {},
                is_active: true,
            };

            const res = await authClient.post("/workspace/layouts", payload);
            setLayoutId(res.data.id);
            toast.success("Workspace layout persisted successfully.");
        } catch {
            toast.error("Failed to persist workspace layout configurations.");
        }
    };

    const handleApplySymbol = () => {
        if (!searchVal.trim()) return;
        updatePane(selectedPaneIdx, { symbol: searchVal.toUpperCase() });
        setSearchVal("");
    };

    const toggleOverlay = (index: number, overlay: string) => {
        const pane = panes[index];
        if (!pane) return;

        const activeOverlays = [...pane.overlays];
        const existsIdx = activeOverlays.indexOf(overlay);
        if (existsIdx > -1) {
            activeOverlays.splice(existsIdx, 1);
        } else {
            activeOverlays.push(overlay);
        }
        updatePane(index, { overlays: activeOverlays });
    };

    // Keyboard Shortcuts (Undo / Redo / Drawing Mode defaults)
    useEffect(() => {
        const handleKeyDown = (e: KeyboardEvent) => {
            const key = e.key.toLowerCase();
            // Ignore when typing inside search inputs
            if (document.activeElement?.tagName === "INPUT") return;

            if (key === "escape") {
                setDrawingTool("select");
            } else if (key === "t") {
                setDrawingTool("trendline");
                toast.info("Trendline Tool Selected");
            } else if (key === "f") {
                setDrawingTool("fibonacci");
                toast.info("Fibonacci Retracement Selected");
            }
        };

        window.addEventListener("keydown", handleKeyDown);
        return () => window.removeEventListener("keydown", handleKeyDown);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    const getGridColsClass = () => {
        switch (layoutType) {
            case "single":
                return "grid-cols-1";
            case "dual":
                return "grid-cols-2";
            case "quad":
                return "grid-cols-2 grid-rows-2 h-full";
            case "hex":
                return "grid-cols-3 grid-rows-2 h-full";
            default:
                return "grid-cols-1";
        }
    };

    const getVisiblePanes = (): PaneInfo[] => {
        const count =
            layoutType === "single"
                ? 1
                : layoutType === "dual"
                    ? 2
                    : layoutType === "quad"
                        ? 4
                        : 6;
        return panes.slice(0, count);
    };

    return (
        <div className="flex flex-col h-[calc(100vh-64px)] bg-slate-950 text-slate-100 overflow-hidden">
            {/* Top Workspace controls bar */}
            <div className="flex flex-wrap items-center justify-between gap-4 px-4 py-3 bg-slate-900 border-b border-slate-800 shadow-sm z-30">
                {/* Name details & Symbol search input */}
                <div className="flex items-center gap-3">
                    <input
                        type="text"
                        value={layoutName}
                        onChange={(e) => setLayoutName(e.target.value)}
                        className="bg-transparent border-0 font-bold text-sm focus:outline-none focus:ring-1 focus:ring-violet-500 rounded-sm px-1.5 py-0.5 text-white max-w-[150px]"
                        placeholder="Layout name"
                    />
                    <div className="h-4 w-[1px] bg-slate-800" />

                    {/* Symbol Loader bar */}
                    <div className="flex items-center bg-slate-950 rounded-lg p-1 border border-slate-800">
                        <Search className="h-3.5 w-3.5 text-slate-400 mx-1.5" />
                        <input
                            type="text"
                            value={searchVal}
                            onChange={(e) => setSearchVal(e.target.value)}
                            placeholder="Search symbol (e.g. INFY)..."
                            onKeyDown={(e) => e.key === "Enter" && handleApplySymbol()}
                            className="bg-transparent text-xs text-white placeholder-slate-500 border-0 focus:outline-none w-[160px] py-1 px-1"
                        />
                        <button
                            onClick={handleApplySymbol}
                            className="bg-violet-650 hover:bg-violet-600 text-white rounded-md text-[10px] font-bold px-2 py-1 transition-colors"
                        >
                            Apply
                        </button>
                    </div>
                </div>

                {/* Timeframe Selector & Indicators Overlays */}
                <div className="flex items-center gap-2">
                    <button
                        onClick={() => setIsIndicatorModalOpen(true)}
                        className="flex items-center gap-1.5 bg-slate-950 hover:bg-slate-900 border border-slate-800 text-xs font-semibold px-3 py-2 rounded-lg text-slate-300 transition-colors"
                        title="Add technical indicators"
                    >
                        <Layers className="h-3.5 w-3.5 text-violet-400" />
                        <span>Indicators</span>
                    </button>

                    {/* Layout switches */}
                    <div className="flex items-center bg-slate-950 p-1 rounded-lg border border-slate-800">
                        <button
                            onClick={() => setLayoutType("single")}
                            className={`p-1.5 rounded-md transition-colors ${layoutType === "single" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-white"}`}
                            title="Single Chart View"
                        >
                            <Maximize2 className="h-3.5 w-3.5" />
                        </button>
                        <button
                            onClick={() => setLayoutType("dual")}
                            className={`p-1.5 rounded-md transition-colors ${layoutType === "dual" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-white"}`}
                            title="Dual Vertical View"
                        >
                            <Layout className="h-3.5 w-3.5" />
                        </button>
                        <button
                            onClick={() => setLayoutType("quad")}
                            className={`p-1.5 rounded-md transition-colors ${layoutType === "quad" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-white"}`}
                            title="Quad View grid"
                        >
                            <LayoutGrid className="h-3.5 w-3.5" />
                        </button>
                        <button
                            onClick={() => setLayoutType("hex")}
                            className={`p-1.5 rounded-md transition-colors ${layoutType === "hex" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-white"}`}
                            title="Hex Layout grid"
                        >
                            <Trello className="h-3.5 w-3.5" />
                        </button>
                    </div>

                    <div className="h-4 w-[1px] bg-slate-850" />

                    {/* Sync control details */}
                    <div className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-400 bg-slate-950 px-2 py-1.5 rounded-lg border border-slate-800">
                        <Layers className="h-3.5 w-3.5 text-slate-400" />
                        <span>Sync:</span>
                        <label className="flex items-center gap-1 px-1.5 py-0.5 rounded cursor-pointer hover:bg-slate-900">
                            <input
                                type="checkbox"
                                checked={syncCrosshair}
                                onChange={(e) => setSyncCrosshair(e.target.checked)}
                                className="rounded border-slate-700 bg-slate-900 text-violet-600 focus:ring-0 w-3 h-3"
                            />
                            Crosshair
                        </label>
                        <label className="flex items-center gap-1 px-1.5 py-0.5 rounded cursor-pointer hover:bg-slate-900">
                            <input
                                type="checkbox"
                                checked={syncTimeframe}
                                onChange={(e) => setSyncTimeframe(e.target.checked)}
                                className="rounded border-slate-700 bg-slate-900 text-violet-600 focus:ring-0 w-3 h-3"
                            />
                            Timeframe
                        </label>
                        <label className="flex items-center gap-1 px-1.5 py-0.5 rounded cursor-pointer hover:bg-slate-900">
                            <input
                                type="checkbox"
                                checked={syncSymbol}
                                onChange={(e) => setSyncSymbol(e.target.checked)}
                                className="rounded border-slate-700 bg-slate-900 text-violet-600 focus:ring-0 w-3 h-3"
                            />
                            Symbol
                        </label>
                    </div>

                    {/* Save Action */}
                    <button
                        onClick={saveWorkspaceLayout}
                        className="flex items-center gap-1 bg-violet-650 hover:bg-violet-600 text-white rounded-lg text-xs font-bold px-3 py-2 transition-colors shadow-sm ml-2"
                    >
                        <Save className="h-3.5 w-3.5" />
                        Save Layout
                    </button>
                </div>
            </div>

            {/* Main View Area (Toolbar left + Grid charts right) */}
            <div className="flex-1 flex overflow-hidden">
                {/* Left Drawing Tools panel */}
                <div className="w-12 bg-slate-900 border-r border-slate-800 flex flex-col items-center py-4 gap-3 select-none">
                    <button
                        onClick={() => setDrawingTool("select")}
                        className={`p-2 rounded-lg transition-colors ${drawingTool === "select" ? "bg-violet-950/40 text-violet-400 border border-violet-800/40" : "text-slate-400 hover:bg-slate-900"}`}
                        title="Select Cursor (Esc)"
                    >
                        <MousePointer2 className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => setDrawingTool("trendline")}
                        className={`p-2 rounded-lg transition-colors ${drawingTool === "trendline" ? "bg-violet-950/40 text-violet-400 border border-violet-800/40" : "text-slate-400 hover:bg-slate-900"}`}
                        title="Trendline Tool (T)"
                    >
                        <TrendingUp className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => setDrawingTool("rectangle")}
                        className={`p-2 rounded-lg transition-colors ${drawingTool === "rectangle" ? "bg-violet-950/40 text-violet-400 border border-violet-800/40" : "text-slate-400 hover:bg-slate-900"}`}
                        title="Rectangle Plot Tool"
                    >
                        <Square className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => setDrawingTool("fibonacci")}
                        className={`p-2 rounded-lg transition-colors ${drawingTool === "fibonacci" ? "bg-violet-950/40 text-violet-400 border border-violet-800/40" : "text-slate-400 hover:bg-slate-900"}`}
                        title="Fibonacci Retracement (F)"
                    >
                        <Layers className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => setDrawingTool("text")}
                        className={`p-2 rounded-lg transition-colors ${drawingTool === "text" ? "bg-violet-950/40 text-violet-400 border border-violet-800/40" : "text-slate-400 hover:bg-slate-900"}`}
                        title="Text Sticker tool"
                    >
                        <Type className="h-4 w-4" />
                    </button>

                    <div className="w-6 h-[1px] bg-slate-800 my-2" />

                    {/* Magnet snap */}
                    <button
                        onClick={toggleMagnetMode}
                        className={`p-2 rounded-lg transition-colors ${magnetMode ? "bg-emerald-950/40 text-emerald-450 border border-emerald-800/40" : "text-slate-400 hover:bg-slate-900"}`}
                        title="Magnet Snapping Mode"
                    >
                        <Magnet className="h-4 w-4" />
                    </button>
                </div>

                {/* Dynamic Split panels Viewer */}
                <div className="flex-1 flex overflow-hidden p-2 bg-slate-900/50">
                    <div className={`w-full h-full grid gap-2 ${getGridColsClass()}`}>
                        {getVisiblePanes().map((pane, idx) => {
                            const isActivePanel = selectedPaneIdx === idx;
                            return (
                                <div
                                    key={idx}
                                    onClick={() => setSelectedPaneIdx(idx)}
                                    className={`relative flex flex-col rounded-lg border overflow-hidden ${isActivePanel
                                        ? "border-violet-650 ring-1 ring-violet-650"
                                        : "border-slate-800 hover:border-slate-700"
                                        }`}
                                >
                                    {/* Pane settings HUD details */}
                                    <div className="absolute top-2 right-3 z-20 flex items-center gap-1 bg-slate-900/90 backdrop-blur-xs px-2 py-1 rounded-md border border-slate-800 text-[9px] text-slate-400">
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                // Cycle timeframe
                                                const map = ["1s", "1m", "5m", "15m", "1h", "1d"];
                                                const next = map[(map.indexOf(pane.timeframe) + 1) % map.length];
                                                updatePane(idx, { timeframe: next });
                                            }}
                                            className="hover:text-white px-1 py-0.5 rounded cursor-pointer"
                                            title="Adjust Chart Interval"
                                        >
                                            {pane.timeframe}
                                        </button>
                                        <span className="text-slate-700">|</span>

                                        {/* EMA 20 overlay toggle */}
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                toggleOverlay(idx, "ema20");
                                            }}
                                            className={`px-1 py-0.5 rounded ${pane.overlays.includes("ema20") ? "text-amber-500 font-bold" : "hover:text-slate-205"}`}
                                        >
                                            EMA
                                        </button>
                                        {/* SR pivots toggle */}
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                toggleOverlay(idx, "sr");
                                            }}
                                            className={`px-1 py-0.5 rounded ${pane.overlays.includes("sr") ? "text-emerald-450 font-bold" : "hover:text-slate-205"}`}
                                        >
                                            S/R
                                        </button>
                                        {/* AI insights toggle */}
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                toggleOverlay(idx, "ai");
                                            }}
                                            className={`px-1.5 py-0.5 rounded bg-violet-950/20 text-violet-400 font-semibold border border-transparent hover:border-violet-750 flex items-center gap-0.5`}
                                        >
                                            <Sparkles className="h-2.5 w-2.5" />
                                            {pane.overlays.includes("ai") ? "AI:On" : "AI"}
                                        </button>
                                        {/* Options flow levels */}
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                toggleOverlay(idx, "options");
                                            }}
                                            className={`px-1 py-0.5 rounded ${pane.overlays.includes("options") ? "text-sky-400 font-bold" : "hover:text-slate-205"}`}
                                        >
                                            Opt
                                        </button>
                                    </div>

                                    <div className="flex-1 w-full h-full min-h-0 min-w-0">
                                        <CustomChart
                                            paneIndex={idx}
                                            symbol={pane.symbol}
                                            exchange={pane.exchange}
                                            timeframe={pane.timeframe}
                                            chartType={pane.chartType}
                                            overlays={pane.overlays}
                                        />
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </div>
            </div>

            <IndicatorRegistryModal
                isOpen={isIndicatorModalOpen}
                onClose={() => setIsIndicatorModalOpen(false)}
                activeOverlays={panes[selectedPaneIdx]?.overlays || []}
                onToggleOverlay={(overlayId) => toggleOverlay(selectedPaneIdx, overlayId)}
            />
        </div>
    );
}

const logger = {
    error: (...args: any[]) => console.error("[Workspace] Error:", ...args)
};
