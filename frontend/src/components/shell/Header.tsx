"use client";

import React, { useState } from "react";
import { useUIStore, MonitorLayoutType } from "../../store/uiStore";
import { useAuthStore } from "../../store/authStore";
import {
    Search,
    Bell,
    Sun,
    Moon,
    ChevronDown,
    Plus,
    Compass,
    Monitor,
    LayoutGrid
} from "lucide-react";

interface HeaderProps {
    onSearchClick: () => void;
    onNotificationsClick: () => void;
}

export default function Header({ onSearchClick, onNotificationsClick }: HeaderProps) {
    const {
        theme,
        setTheme,
        currentWorkspaceId,
        setWorkspace,
        currentOrgId,
        setOrg,
        viewMode,
        setViewMode,
        notifications
    } = useUIStore();
    const { user } = useAuthStore();

    const [orgDropdown, setOrgDropdown] = useState(false);
    const [wsDropdown, setWsDropdown] = useState(false);
    const [deviceDropdown, setDeviceDropdown] = useState(false);

    const unreadCount = notifications.filter((n) => !n.read).length;

    return (
        <header className="h-14 bg-slate-950 border-b border-white/5 px-4 flex items-center justify-between text-xs font-semibold select-none z-30">

            {/* Left: Organization & Workspace Switchers */}
            <div className="flex items-center space-x-4">
                {/* Org Switcher */}
                <div className="relative">
                    <button
                        onClick={() => {
                            setOrgDropdown(!orgDropdown);
                            setWsDropdown(false);
                            setDeviceDropdown(false);
                        }}
                        className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-900 border border-white/5 rounded-lg text-slate-300 hover:text-white hover:bg-slate-850"
                        aria-haspopup="listbox"
                        aria-expanded={orgDropdown}
                    >
                        <span className="truncate max-w-[80px]">{currentOrgId === "default-org" ? "Org: Primary" : "Org: Alternate"}</span>
                        <ChevronDown size={12} className="opacity-60" />
                    </button>
                    {orgDropdown && (
                        <div className="absolute left-0 mt-1 w-32 bg-slate-900 border border-white/10 rounded-lg shadow-xl py-1 z-50">
                            <button
                                onClick={() => {
                                    setOrg("default-org");
                                    setOrgDropdown(false);
                                }}
                                className="w-full text-left px-3 py-1.5 hover:bg-white/5 text-slate-300 hover:text-white"
                            >
                                Primary Org
                            </button>
                            <button
                                onClick={() => {
                                    setOrg("alt-org");
                                    setOrgDropdown(false);
                                }}
                                className="w-full text-left px-3 py-1.5 hover:bg-white/5 text-slate-300 hover:text-white"
                            >
                                Alternate Org
                            </button>
                        </div>
                    )}
                </div>

                {/* Workspace Switcher */}
                <div className="relative">
                    <button
                        onClick={() => {
                            setWsDropdown(!wsDropdown);
                            setOrgDropdown(false);
                            setDeviceDropdown(false);
                        }}
                        className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-900 border border-white/5 rounded-lg text-slate-300 hover:text-white hover:bg-slate-850"
                        aria-haspopup="listbox"
                        aria-expanded={wsDropdown}
                    >
                        <span className="truncate max-w-[100px]">{currentWorkspaceId === "default-workspace" ? "WS: Trading Desk" : "WS: Alt Layout"}</span>
                        <ChevronDown size={12} className="opacity-60" />
                    </button>
                    {wsDropdown && (
                        <div className="absolute left-0 mt-1 w-40 bg-slate-900 border border-white/10 rounded-lg shadow-xl py-1 z-50">
                            <button
                                onClick={() => {
                                    setWorkspace("default-workspace");
                                    setWsDropdown(false);
                                }}
                                className="w-full text-left px-3 py-1.5 hover:bg-white/5 text-slate-300 hover:text-white"
                            >
                                Trading Desk (Default)
                            </button>
                            <button
                                onClick={() => {
                                    setWorkspace("alt-workspace");
                                    setWsDropdown(false);
                                }}
                                className="w-full text-left px-3 py-1.5 hover:bg-white/5 text-slate-300 hover:text-white"
                            >
                                Alt Layout
                            </button>
                        </div>
                    )}
                </div>

                {/* Monitor config switcher */}
                <div className="relative">
                    <button
                        onClick={() => {
                            setDeviceDropdown(!deviceDropdown);
                            setOrgDropdown(false);
                            setWsDropdown(false);
                        }}
                        className="flex items-center space-x-1 mr-1 text-slate-400 hover:text-white p-1"
                        title="Switch Monitor layouts"
                        aria-haspopup="listbox"
                    >
                        <Monitor size={14} />
                        <span className="text-[10px] hidden sm:inline uppercase">{viewMode}</span>
                        <ChevronDown size={10} />
                    </button>
                    {deviceDropdown && (
                        <div className="absolute left-0 mt-1 w-32 bg-slate-900 border border-white/10 rounded-lg shadow-xl py-1 z-50">
                            {(["single", "dual", "ultrawide", "tablet"] as MonitorLayoutType[]).map((mode) => (
                                <button
                                    key={mode}
                                    onClick={() => {
                                        setViewMode(mode);
                                        setDeviceDropdown(false);
                                    }}
                                    className="w-full text-left px-3 py-1.5 hover:bg-white/5 text-slate-300 hover:text-white uppercase text-[10px]"
                                >
                                    {mode} View
                                </button>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            {/* Middle: Global Search trigger */}
            <div className="flex-1 max-w-sm mx-4 hidden md:block">
                <button
                    onClick={onSearchClick}
                    className="w-full flex items-center justify-between bg-slate-900 border border-white/5 hover:border-white/10 px-3 py-1.5 rounded-lg text-slate-500 hover:text-slate-400 transition-all font-normal focus:outline-none"
                    aria-label="Open Command Search"
                >
                    <div className="flex items-center space-x-2">
                        <Search size={14} className="opacity-80" />
                        <span className="text-xs">Search pages, commands (Ctrl + K)</span>
                    </div>
                    <kbd className="hidden sm:inline-block px-1.5 py-0.5 bg-slate-950 text-[10px] text-slate-500 rounded border border-white/5 font-mono">
                        ⌘K
                    </kbd>
                </button>
            </div>

            {/* Right: Notifications, Quick Actions, Theme, and Profile */}
            <div className="flex items-center space-x-3.5">

                {/* Quick actions create */}
                <button
                    onClick={onSearchClick}
                    className="p-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg flex items-center justify-center transition-colors"
                    title="Quick Action Palette"
                >
                    <Plus size={14} />
                </button>

                {/* Notifications badge */}
                <button
                    onClick={onNotificationsClick}
                    className="relative p-1.5 text-slate-400 hover:text-white"
                    aria-label="View notifications log"
                >
                    <Bell size={16} />
                    {unreadCount > 0 && (
                        <span className="absolute -top-1 -right-1 w-4 h-4 bg-indigo-500 text-white text-[8px] font-bold rounded-full flex items-center justify-center">
                            {unreadCount}
                        </span>
                    )}
                </button>

                {/* Theme Toggle */}
                <button
                    onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
                    className="p-1.5 text-slate-400 hover:text-white"
                    aria-label="Toggle visual theme"
                >
                    {theme === "dark" ? <Sun size={15} /> : <Moon size={15} />}
                </button>

                {/* User Mini Profile */}
                <div className="flex items-center space-x-2 border-l border-white/10 pl-3">
                    <div className="w-6 h-6 rounded-full bg-indigo-650 flex items-center justify-center text-white font-bold text-[10px]">
                        {user?.username?.charAt(0).toUpperCase() || "U"}
                    </div>
                    <span className="max-w-[70px] truncate text-slate-350 hidden sm:inline">{user?.username}</span>
                </div>

            </div>
        </header>
    );
}
