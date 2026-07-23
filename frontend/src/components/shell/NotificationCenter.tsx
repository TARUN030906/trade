"use client";

import React, { useState } from "react";
import { useUIStore, NotificationItem } from "../../store/uiStore";
import { X, CheckCheck, Pin, Trash2, Filter } from "lucide-react";

interface NotificationCenterProps {
    isOpen: boolean;
    onClose: () => void;
}

type FilterCategory = "all" | "system" | "trade" | "alert" | "ai";

export default function NotificationCenter({ isOpen, onClose }: NotificationCenterProps) {
    const {
        notifications,
        readNotification,
        dismissNotification,
        pinNotification,
        clearNotifications
    } = useUIStore();

    const [activeFilter, setActiveFilter] = useState<FilterCategory>("all");

    if (!isOpen) return null;

    const filtered = notifications.filter((n) => {
        if (activeFilter === "all") return true;
        return n.category === activeFilter;
    });

    return (
        <div
            className="absolute right-4 mt-2 w-80 bg-slate-900 border border-white/10 rounded-2xl shadow-2xl py-3 z-50 select-none text-xs font-semibold"
            role="section"
            aria-label="Notifications tray"
        >
            {/* Header */}
            <div className="px-4 pb-2 border-b border-white/5 flex justify-between items-center bg-slate-950/20">
                <h4 className="font-bold text-white text-sm">Notifications</h4>
                <div className="flex space-x-2">
                    <button
                        onClick={() => notifications.forEach((n) => readNotification(n.id))}
                        className="text-slate-400 hover:text-white p-1"
                        title="Mark all read"
                    >
                        <CheckCheck size={14} />
                    </button>
                    <button
                        onClick={clearNotifications}
                        className="text-slate-400 hover:text-white p-1"
                        title="Clear all"
                    >
                        <Trash2 size={13} />
                    </button>
                    <button onClick={onClose} className="text-slate-400 hover:text-white p-1">
                        <X size={14} />
                    </button>
                </div>
            </div>

            {/* Filter Tabs */}
            <div className="px-3 py-2 border-b border-white/5 flex items-center space-x-1.5 overflow-x-auto scrollbar-none bg-slate-950/10">
                {(["all", "system", "trade", "alert", "ai"] as FilterCategory[]).map((cat) => (
                    <button
                        key={cat}
                        onClick={() => setActiveFilter(cat)}
                        className={`px-2 py-0.5 rounded text-[10px] uppercase font-bold border transition-colors ${activeFilter === cat
                                ? "bg-indigo-600/20 border-indigo-500/40 text-indigo-400"
                                : "bg-slate-950/40 border-white/5 text-slate-500 hover:text-slate-350"
                            }`}
                    >
                        {cat}
                    </button>
                ))}
            </div>

            {/* Notifications List */}
            <div className="max-h-64 overflow-y-auto p-2 space-y-1.5 scrollbar-thin">
                {filtered.length > 0 ? (
                    filtered.map((noti) => (
                        <div
                            key={noti.id}
                            className={`p-2.5 rounded-lg border transition-all relative ${noti.read
                                    ? "bg-slate-950/20 border-white/5 opacity-60"
                                    : "bg-slate-950/60 border-white/5 text-white"
                                }`}
                        >
                            <div className="flex justify-between items-start">
                                <span className="font-bold text-slate-200 truncate pr-4">{noti.title}</span>
                                <div className="flex space-x-1 shrink-0">
                                    <button
                                        onClick={() => pinNotification(noti.id)}
                                        className={`p-0.5 rounded hover:bg-white/5 ${noti.pinned ? "text-indigo-400" : "text-slate-500"}`}
                                    >
                                        <Pin size={10} />
                                    </button>
                                    <button
                                        onClick={() => dismissNotification(noti.id)}
                                        className="p-0.5 rounded hover:bg-white/5 text-slate-500 hover:text-red-400"
                                    >
                                        <X size={10} />
                                    </button>
                                </div>
                            </div>
                            <p className="text-[10px] text-slate-450 mt-1 line-clamp-2">{noti.message}</p>
                            <div className="flex justify-between items-center mt-2 text-[8px] font-mono text-slate-500">
                                <span>{noti.timestamp}</span>
                                {!noti.read && (
                                    <button
                                        onClick={() => readNotification(noti.id)}
                                        className="text-blue-450 hover:underline"
                                    >
                                        Mark read
                                    </button>
                                )}
                            </div>
                        </div>
                    ))
                ) : (
                    <p className="text-center text-slate-500 py-6 font-mono">No notifications found.</p>
                )}
            </div>
        </div>
    );
}
