"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "../../store/authStore";

export default function LoginPage() {
    const router = useRouter();
    const setAuth = useAuthStore((state) => state.setAuth);

    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError(null);

        try {
            // Mock OAuth2 password credentials payload mapping to apps/api backend login endpoint
            const formData = new URLSearchParams();
            formData.append("username", email);
            formData.append("password", password);

            const res = await fetch("http://localhost:8000/auth/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                body: formData.toString()
            });

            if (!res.ok) {
                const errData = await res.json();
                throw new Error(errData.detail || "Authentication check failed");
            }

            const data = await res.json();
            setAuth(data.user, data.access_token);
            router.push("/");
        } catch (err: any) {
            setError(err.message || "Failed to log in");
        } finally {
            setLoading(false);
        }
    };

    const handleOAuthLogin = (provider: string) => {
        // Simply fetch mock login directly to simulate external redirects
        alert(`Redirecting to ${provider} OAuth2 provider...`);
        // Local fallback simulating successful OAuth redirect
        const mockUser = { id: "11111111-1111-1111-1111-111111111111", username: `oauth_${provider}`, email: `oauth_${provider}@example.com` };
        setAuth(mockUser, "mock_oauth_jwt_key");
        router.push("/");
    };

    return (
        <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
            <div className="max-w-md w-full bg-slate-900/40 border border-white/10 rounded-2xl p-8 backdrop-blur-md shadow-2xl">
                <h2 className="text-3xl font-bold tracking-tight text-white mb-2 bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                    Welcome Back
                </h2>
                <p className="text-slate-400 mb-6 text-sm">
                    Log in to manage your AlphaForge AI trading workspace.
                </p>

                {error && (
                    <div className="p-3 bg-red-950/20 text-red-400 border border-red-900/20 text-xs rounded-lg mb-4">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="text-xs font-semibold text-slate-300 block mb-1">Email or Username</label>
                        <input
                            type="text"
                            required
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50 transition-colors"
                            placeholder="you@domain.com"
                        />
                    </div>

                    <div>
                        <div className="flex justify-between items-center mb-1">
                            <label className="text-xs font-semibold text-slate-300 block">Password</label>
                            <Link href="/forgot-password" className="text-xs text-blue-400 hover:underline">
                                Forgot password?
                            </Link>
                        </div>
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
                        disabled={loading}
                        className="w-full py-2 bg-gradient-to-r from-blue-500 to-indigo-500 text-white rounded-lg font-semibold text-sm hover:from-blue-600 hover:to-indigo-600 transition-all shadow-lg active:scale-[98%]"
                    >
                        {loading ? "Logging in..." : "Log In"}
                    </button>
                </form>

                <div className="relative my-6">
                    <div className="absolute inset-0 flex items-center">
                        <div className="w-full border-t border-white/10"></div>
                    </div>
                    <div className="relative flex justify-center text-xs uppercase">
                        <span className="bg-[#05070f] px-2 text-slate-500">Or continue with</span>
                    </div>
                </div>

                <div className="grid grid-cols-3 gap-2">
                    <button
                        onClick={() => handleOAuthLogin("Google")}
                        className="py-2 border border-white/10 rounded-lg text-xs font-semibold text-white hover:bg-white/5 transition-colors"
                    >
                        Google
                    </button>
                    <button
                        onClick={() => handleOAuthLogin("GitHub")}
                        className="py-2 border border-white/10 rounded-lg text-xs font-semibold text-white hover:bg-white/5 transition-colors"
                    >
                        GitHub
                    </button>
                    <button
                        onClick={() => handleOAuthLogin("Microsoft")}
                        className="py-2 border border-white/10 rounded-lg text-xs font-semibold text-white hover:bg-white/5 transition-colors"
                    >
                        Microsoft
                    </button>
                </div>

                <p className="text-center text-xs text-slate-500 mt-6">
                    Don't have an account?{" "}
                    <Link href="/register" className="text-blue-400 hover:underline">
                        Register now
                    </Link>
                </p>
            </div>
        </main>
    );
}
