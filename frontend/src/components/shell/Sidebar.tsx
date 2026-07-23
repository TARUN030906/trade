"use client";

import React from "react";
import { useUIStore } from "../../store/uiStore";
import { useAuthStore } from "../../store/authStore";
import {
    LayoutDashboard,
    TrendingUp,
    BarChart3,
    ListTodo,
    SearchCode,
    Layers,
    Briefcase,
    PlaySquare,
    Cpu,
    History,
    LineChart,
    Newspaper,
    Bot,
    FileSpreadsheet,
    Bell,
    Settings,
    ShieldCheck,
    ChevronLeft,
    ChevronRight
} from "lucide-react";

interface NavItem {
    id: string;
    name: string;
    icon: React.ComponentType<any>;
    adminOnly?: boolean;
}

const NAV_ITEMS: NavItem[] = [
    { id: "dashboard", name: "Dashboard", icon: LayoutDashboard },
    { id: "market", name: "Market Overview", icon: TrendingUp },
    { id: "charts", name: "Advanced Charts", icon: BarChart3 },
    { id: "watchlists", name: "Watchlists", icon: ListTodo },
    { id: "screeners", name: "Screeners", icon: SearchCode },
    { id: "option-chain", name: "Option Chain", icon: Layers },
    { id: "portfolio", name: "Portfolio", icon: Briefcase },
    { id: "paper-trading", name: "Paper Trading", icon: PlaySquare },
    { id: "strategies", name: "Trading Strategies", icon: Cpu },
    { id: "backtesting", name: "Backtesting Sandbox", icon: History },
    { id: "analytics", name: "Risk Analytics", icon: LineChart },
    { id: "news", name: "Market News", icon: Newspaper },
    { id: "ai-assistant", name: "AI Copilot assistant", icon: Bot },
    { id: "reports", name: "Research Reports", icon: FileSpreadsheet },
    { id: "alerts", name: "Alerts Configuration", icon: Bell },
    { id: "settings", name: "Settings panel", icon: Settings },
    { id: "admin", name: "Admin Dashboard", icon: ShieldCheck, adminOnly: true }
];

export default function Sidebar() {
    const { sidebarCollapsed, setSidebarCollapsed, sidebarOpen, activeModule, setActiveModule } = useUIStore();
    const { user } = useAuthStore();

    const isAdmin = user?.username?.includes("admin") || user?.email?.includes("admin");

    if (!sidebarOpen) return null;

    return (
        <aside
            className={`bg-slate-950 border-r border-white/5 transition-all duration-300 flex flex-col h-screen select-none ${sidebarCollapsed ? "w-16" : "w-64"
                }`}
            aria-label="Sidebar Navigation"
        >
            {/* Brand logo header */}
            <div className="p-4 border-b border-white/5 flex items-center justify-between">
                {!sidebarCollapsed && (
                    <span className="font-extrabold text-sm uppercase tracking-wider bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                        AlphaForge AI
                    </span>
                )}
                <button
                    onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
                    className="text-slate-400 hover:text-white p-1 hover:bg-white/5 rounded transition-all ml-auto"
                    aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
                >
                    {sidebarCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
                </button>
            </div>

            {/* Main navigation list */}
            <nav className="flex-1 overflow-y-auto p-3 space-y-1.5 scrollbar-thin">
                {NAV_ITEMS.map((item) => {
                    if (item.adminOnly && !isAdmin) return null;

                    const Icon = item.icon;
                    const isActive = activeModule === item.id;

                    return (
                        <button
                            key={item.id}
                            onClick={() => setActiveModule(item.id)}
                            className={`w-full flex items-center rounded-lg p-2.5 text-left text-xs font-semibold transition-all relative ${isActive
                                    ? "bg-blue-600/10 text-blue-400 border-l-2 border-blue-500 pl-3"
                                    : "text-slate-400 hover:bg-white/5 hover:text-slate-200 pl-3.5"
                                }`}
                            aria-current={isActive ? "page" : undefined}
                        >
                            <Icon size={16} className={`shrink-0 ${isActive ? "text-blue-500" : "text-slate-400"}`} />
                            {!sidebarCollapsed && (
                                <span className="ml-3 truncate">{item.name}</span>
                            )}
                        </button>
                    );
                })}
            </nav>

            {/* Footer system profiles summary */}
            <div className="p-4 border-t border-white/5 text-center">
                {!sidebarCollapsed ? (
                    <div className="text-[10px] text-slate-500 font-mono">
                        Platform Alpha v1.0.0
                    </div>
                ) : (
                    <span className="text-[10px] font-bold text-blue-500">α</span>
                )}
            </div>
        </aside>
    );
}
