"use client";

import React, { useState } from "react";
import Link from "next/link";

export default function ForgotPasswordPage() {
    const [email, setEmail] = useState("");
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setMessage(null);
        setError(null);

        try {
            const res = await fetch(`http://localhost:8000/auth/request-password-reset?email=${encodeURIComponent(email)}`, {
                method: "POST"
            });

            if (!res.ok) throw new Error("Request failed");

            const data = await res.json();
            setMessage(data.message || "Reset link dispatched.");
        } catch (err: any) {
            setError(err.message || "Failed to submit request.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
            <div className="max-w-md w-full bg-slate-900/40 border border-white/10 rounded-2xl p-8 backdrop-blur-md shadow-2xl">
                <h2 className="text-3xl font-bold tracking-tight text-white mb-2 bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                    Reset Password
                </h2>
                <p className="text-slate-400 mb-6 text-sm">
                    Provide your email address to get a password reset link.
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
                        <label className="text-xs font-semibold text-slate-300 block mb-1">Email Address</label>
                        <input
                            type="email"
                            required
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50 transition-colors"
                            placeholder="you@domain.com"
                        />
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full py-2 bg-gradient-to-r from-blue-500 to-indigo-500 text-white rounded-lg font-semibold text-sm hover:from-blue-600 hover:to-indigo-600 transition-all shadow-lg active:scale-[98%]"
                    >
                        {loading ? "Submitting..." : "Send Reset Link"}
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
