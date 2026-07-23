"use client";

import React, { useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";

function ResetPasswordContent() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const token = searchParams.get("token") || "";

    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setMessage(null);
        setError(null);

        try {
            const res = await fetch(`http://localhost:8000/auth/reset-password?token=${encodeURIComponent(token)}&new_password=${encodeURIComponent(password)}`, {
                method: "POST"
            });

            if (!res.ok) throw new Error("Reset failed");

            setMessage("Password updated successfully.");
            setTimeout(() => router.push("/login"), 1500);
        } catch (err: any) {
            setError(err.message || "Failed to update password.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
            <div className="max-w-md w-full bg-slate-900/40 border border-white/10 rounded-2xl p-8 backdrop-blur-md shadow-2xl">
                <h2 className="text-3xl font-bold tracking-tight text-white mb-2 bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                    New Password
                </h2>
                <p className="text-slate-400 mb-6 text-sm">
                    Define a new password for your account.
                </p>

                {message && (
                    <div className="p-3 bg-emerald-950/20 text-emerald-450 border border-emerald-900/20 text-xs rounded-lg mb-4">
                        {message}
                    </div>
                )}

                {error && (
                    <div className="p-3 bg-red-950/20 text-red-400 border border-red-900/20 text-xs rounded-lg mb-4">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="text-xs font-semibold text-slate-300 block mb-1">New Password</label>
                        <input
                            type="password"
                            required
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50 transition-colors"
                            placeholder="••••••••"
                        />
                    </div>

                    <button
                        type="submit"
                        disabled={loading || !token}
                        className="w-full py-2 bg-gradient-to-r from-blue-500 to-indigo-500 text-white rounded-lg font-semibold text-sm hover:from-blue-600 hover:to-indigo-600 transition-all shadow-lg active:scale-[98%]"
                    >
                        {loading ? "Updating..." : "Update Password"}
                    </button>
                </form>

                <p className="text-center text-xs text-slate-500 mt-6">
                    Back to{" "}
                    <Link href="/login" className="text-blue-400 hover:underline">
                        Login
                    </Link>
                </p>
            </div>
        </main>
    );
}

export default function ResetPasswordPage() {
    return (
        <Suspense fallback={
            <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
                <div className="text-white text-sm animate-pulse">Initializing Reset...</div>
            </main>
        }>
            <ResetPasswordContent />
        </Suspense>
    );
}

