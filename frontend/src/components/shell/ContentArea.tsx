"use client";

import React, { lazy, Suspense } from "react";
import { useUIStore } from "../../store/uiStore";

// Lazy loading content plugin components for performance optimization
const DashboardGrid = lazy(() => import("../dashboard/DashboardGrid"));
const ChartsPlugin = lazy(() => import("../modules/ChartsPlugin"));
const AIAssistantPlugin = lazy(() => import("../modules/AIAssistantPlugin"));
const PortfolioPlugin = lazy(() => import("../modules/PortfolioPlugin"));
const NewsPlugin = lazy(() => import("../modules/NewsPlugin"));
const OptionChainPlugin = lazy(() => import("../modules/OptionChainPlugin"));
const AlertsPlugin = lazy(() => import("../modules/AlertsPlugin"));
const SettingsPlugin = lazy(() => import("../modules/SettingsPlugin"));

export default function ContentArea() {
    const { activeModule } = useUIStore();

    const renderModule = () => {
        switch (activeModule) {
            case "dashboard":
                return <DashboardGrid />;
            case "charts":
                return <ChartsPlugin />;
            case "ai-assistant":
                return <AIAssistantPlugin />;
            case "portfolio":
                return <PortfolioPlugin />;
            case "news":
                return <NewsPlugin />;
            case "option-chain":
                return <OptionChainPlugin />;
            case "alerts":
                return <AlertsPlugin />;
            case "settings":
                return <SettingsPlugin />;
            default:
                return (
                    <div className="flex-1 flex flex-col items-center justify-center p-8 text-center text-slate-400">
                        <h3 className="text-lg font-bold text-white mb-2 uppercase tracking-wide">
                            {activeModule.replace("-", " ")} Module Plug-in
                        </h3>
                        <p className="max-w-md text-xs">
                            This module acts as a plug-in placeholder to the secure AlphaForge AI Gate shell system.
                        </p>
                    </div>
                );
        }
    };

    return (
        <main
            className="flex-1 overflow-y-auto p-6 bg-[#05070f] text-slate-100 flex flex-col scrollbar-thin select-none"
            role="region"
            aria-label="Application active module workspace"
        >
            {/* Breadcrumb path navigation */}
            <div className="text-[10px] uppercase font-mono text-slate-500 mb-6 flex items-center space-x-1.5">
                <span>AlphaForge</span>
                <span>/</span>
                <span>Shell</span>
                <span>/</span>
                <span className="text-blue-400 font-semibold">{activeModule.replace("-", " ")}</span>
            </div>

            <Suspense
                fallback={
                    <div className="flex-1 flex items-center justify-center">
                        <p className="text-xs text-slate-450 animate-pulse uppercase tracking-wider">
                            Loading dynamic plug-in context...
                        </p>
                    </div>
                }
            >
                {renderModule()}
            </Suspense>
        </main>
    );
}
