"use client";

import React, { useEffect, useState, useRef } from "react";
import { useUIStore } from "../../store/uiStore";

interface CommandPaletteProps {
    isOpen: boolean;
    onClose: () => void;
}

interface CommandItem {
    name: string;
    category: "navigation" | "action" | "utility";
    action: () => void;
}

export default function CommandPalette({ isOpen, onClose }: CommandPaletteProps) {
    const { setActiveModule, toggleSidebar, setTheme, theme, setWorkspace } = useUIStore();
    const [searchTerm, setSearchTerm] = useState("");
    const inputRef = useRef<HTMLInputElement>(null);

    const COMMANDS: CommandItem[] = [
        { name: "Open Dashboard", category: "navigation", action: () => { setActiveModule("dashboard"); onClose(); } },
        { name: "Advanced Charts", category: "navigation", action: () => { setActiveModule("charts"); onClose(); } },
        { name: "Go to Watchlists", category: "navigation", action: () => { setActiveModule("watchlists"); onClose(); } },
        { name: "Open Settings", category: "navigation", action: () => { setActiveModule("settings"); onClose(); } },
        { name: "Create Alert Prompt", category: "action", action: () => { setActiveModule("alerts"); alert("Trigger alert creation panel"); onClose(); } },
        { name: "Switch Workspace Alt layout", category: "action", action: () => { setWorkspace("alt-workspace"); alert("Workspace swapped successfully"); onClose(); } },
        { name: "Toggle Theme Mode", category: "utility", action: () => { setTheme(theme === "dark" ? "light" : "dark"); onClose(); } },
        { name: "Search Symbol (AAPL placeholder)", category: "utility", action: () => { alert("Symbol AAPL loaded into cache"); onClose(); } }
    ];

    useEffect(() => {
        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
                e.preventDefault();
                if (isOpen) onClose();
                else setSearchTerm("");
            }
        };
        window.addEventListener("keydown", handleKeyDown);
        return () => window.removeEventListener("keydown", handleKeyDown);
    }, [isOpen, onClose]);

    useEffect(() => {
        if (isOpen && inputRef.current) {
            inputRef.current.focus();
        }
    }, [isOpen]);

    if (!isOpen) return null;

    const filtered = COMMANDS.filter((cmd) =>
        cmd.name.toLowerCase().includes(searchTerm.toLowerCase())
    );

    return (
        <div
            className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-start justify-center pt-24 z-50 p-4 select-none"
            onClick={onClose}
            role="dialog"
            aria-modal="true"
            aria-labelledby="command-input-title"
        >
            <div
                className="max-w-lg w-full bg-slate-900 border border-white/10 rounded-2xl shadow-2xl overflow-hidden"
                onClick={(e) => e.stopPropagation()}
            >
                {/* Search Input */}
                <div className="p-4 border-b border-white/5 flex items-center bg-slate-950/30">
                    <input
                        ref={inputRef}
                        type="text"
                        id="command-input-title"
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="w-full bg-transparent text-sm text-white placeholder-slate-500 focus:outline-none"
                        placeholder="Type page name or search commands..."
                    />
                    <button
                        onClick={onClose}
                        className="text-[10px] bg-slate-950 text-slate-500 border border-white/5 rounded px-1.5 py-0.5"
                    >
                        ESC
                    </button>
                </div>

                {/* Search Results */}
                <div className="max-h-60 overflow-y-auto p-2 space-y-1">
                    {filtered.length > 0 ? (
                        filtered.map((cmd) => (
                            <button
                                key={cmd.name}
                                onClick={cmd.action}
                                className="w-full flex items-center justify-between text-left p-2 hover:bg-white/5 rounded-lg text-xs font-semibold"
                            >
                                <span className="text-white">{cmd.name}</span>
                                <span className="text-[10px] text-slate-500 uppercase px-2 py-0.5 bg-slate-950 rounded border border-white/5">
                                    {cmd.category}
                                </span>
                            </button>
                        ))
                    ) : (
                        <p className="text-center text-slate-500 text-xs py-4 font-mono">No matching commands found.</p>
                    )}
                </div>
            </div>
        </div>
    );
}
