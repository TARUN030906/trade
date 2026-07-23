"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "../../store/authStore";

export default function ProfilePage() {
    const router = useRouter();
    const { user, accessToken, clearAuth } = useAuthStore();

    const [username, setUsername] = useState("");
    const [theme, setTheme] = useState("dark");
    const [timezone, setTimezone] = useState("UTC");
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (!accessToken) {
            router.push("/login");
            return;
        }

        // Fetch profile settings
        fetch("http://localhost:8000/profile", {
            headers: {
                Authorization: `Bearer ${accessToken}`,
            },
        })
            .then((res) => {
                if (!res.ok) throw new Error("Failed to load profile details");
                return res.json();
            })
            .then((data) => {
                setUsername(data.username);
                setTheme(data.preferences?.theme || "dark");
                setTimezone(data.preferences?.timezone || "UTC");
            })
            .catch((err) => setError(err.message));
    }, [accessToken]);

    const handleSave = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setMessage(null);
        setError(null);

        try {
            const res = await fetch("http://localhost:8000/profile", {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${accessToken}`,
                },
                body: JSON.stringify({ username, theme, timezone }),
            });

            if (!res.ok) throw new Error("Failed to update profile settings");
            setMessage("Profile configuration updated successfully.");
        } catch (err: any) {
            setError(err.message || "Failed to update profile");
        } finally {
            setLoading(false);
        }
    };

    if (error) {
        return (
            <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6 text-white text-center">
                <p className="text-red-400 text-sm mb-4">Error loading page: {error}</p>
                <Link href="/login" className="text-blue-400 hover:underline">Return to Login</Link>
            </main>
        );
    }

    return (
        <main className="min-h-screen bg-[#05070f] text-slate-100 flex flex-col items-center p-8">
            <div className="max-w-2xl w-full bg-slate-900/40 border border-white/10 rounded-2xl p-8 backdrop-blur-md shadow-2xl">
                <div className="flex justify-between items-center mb-6 border-b border-white/10 pb-4">
                    <h2 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                        User Settings & Profile Configuration
                    </h2>
                    <Link href="/" className="text-xs text-blue-400 hover:underline">
                        Back to Dashboard
                    </Link>
                </div>

                {message && (
                    <div className="p-3 bg-emerald-950/20 text-emerald-450 border border-emerald-900/20 text-xs rounded-lg mb-4">
                        {message}
                    </div>
                )}

                <form onSubmit={handleSave} className="space-y-6">
                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="text-xs font-semibold text-slate-350 block mb-1">Username</label>
                            <input
                                type="text"
                                required
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50"
                            />
                        </div>

                        <div>
                            <label className="text-xs font-semibold text-slate-350 block mb-1">Email Address</label>
                            <input
                                type="text"
                                disabled
                                value={user?.email || ""}
                                className="w-full bg-slate-950/20 border border-white/5 rounded-lg px-4 py-2 text-sm text-slate-500 cursor-not-allowed"
                            />
                        </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="text-xs font-semibold text-slate-350 block mb-1">Active Theme</label>
                            <select
                                value={theme}
                                onChange={(e) => setTheme(e.target.value)}
                                className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50"
                            >
                                <option value="dark">Dark Theme</option>
                                <option value="light">Light Theme</option>
                                <option value="cyberpunk">Cyberpunk Glow</option>
                            </select>
                        </div>

                        <div>
                            <label className="text-xs font-semibold text-slate-350 block mb-1">Display Timezone</label>
                            <select
                                value={timezone}
                                onChange={(e) => setTimezone(e.target.value)}
                                className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50"
                            >
                                <option value="UTC">UTC (Universal Time)</option>
                                <option value="America/New_York">EST (Eastern Standard Time)</option>
                                <option value="Europe/London">GMT (Greenwich Mean Time)</option>
                                <option value="Asia/Tokyo">JST (Japan Standard Time)</option>
                            </select>
                        </div>
                    </div>

                    <div className="bg-slate-950/40 p-4 rounded-xl border border-white/5 space-y-2 text-xs">
                        <h4 className="font-semibold text-slate-300">Accessibility Adjustments</h4>
                        <div className="flex items-center space-x-2">
                            <input type="checkbox" id="reduced-motion" className="rounded bg-slate-950 border-white/10" defaultChecked />
                            <label htmlFor="reduced-motion" className="text-slate-400">Reduce animation layout jumps</label>
                        </div>
                        <div className="flex items-center space-x-2">
                            <input type="checkbox" id="high-contrast" className="rounded bg-slate-950 border-white/10" />
                            <label htmlFor="high-contrast" className="text-slate-400">Enforce high-contrast text styles</label>
                        </div>
                    </div>

                    <div className="flex items-center justify-between border-t border-white/10 pt-4">
                        <button
                            onClick={() => {
                                clearAuth();
                                router.push("/login");
                            }}
                            type="button"
                            className="px-4 py-2 border border-red-900/30 bg-red-950/20 text-red-400 rounded-lg text-xs font-semibold hover:bg-red-950/40"
                        >
                            Sign Out & Deactivate Session
                        </button>

                        <button
                            type="submit"
                            disabled={loading}
                            className="px-6 py-2 bg-gradient-to-r from-blue-500 to-indigo-500 text-white rounded-lg font-semibold text-sm hover:from-blue-600 hover:to-indigo-600 transition-colors"
                        >
                            {loading ? "Saving settings..." : "Save Settings"}
                        </button>
                    </div>
                </form>
            </div>
        </main>
    );
}
