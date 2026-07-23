"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "../../store/authStore";

export default function RegisterPage() {
    const router = useRouter();
    const setAuth = useAuthStore((state) => state.setAuth);

    const [username, setUsername] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError(null);

        try {
            const res = await fetch("http://localhost:8000/auth/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ username, email, password }),
            });

            if (!res.ok) {
                const errData = await res.json();
                throw new Error(errData.detail || "Registration failed");
            }

            // Automatically log in after registration
            const formData = new URLSearchParams();
            formData.append("username", email);
            formData.append("password", password);

            const loginRes = await fetch("http://localhost:8000/auth/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                body: formData.toString()
            });

            if (!loginRes.ok) throw new Error("Automatic login failed, please log in manually");

            const loginData = await loginRes.json();
            setAuth(loginData.user, loginData.access_token);
            router.push("/");
        } catch (err: any) {
            setError(err.message || "Failed to register");
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
            <div className="max-w-md w-full bg-slate-900/40 border border-white/10 rounded-2xl p-8 backdrop-blur-md shadow-2xl">
                <h2 className="text-3xl font-bold tracking-tight text-white mb-2 bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                    Create Account
                </h2>
                <p className="text-slate-400 mb-6 text-sm">
                    Register to launch your trading portfolio organization.
                </p>

                {error && (
                    <div className="p-3 bg-red-950/20 text-red-400 border border-red-900/20 text-xs rounded-lg mb-4">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="text-xs font-semibold text-slate-300 block mb-1">Username</label>
                        <input
                            type="text"
                            required
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50 transition-colors"
                            placeholder="trader101"
                        />
                    </div>

                    <div>
                        <label className="text-xs font-semibold text-slate-300 block mb-1">Email address</label>
                        <input
                            type="email"
                            required
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            className="w-full bg-slate-950/60 border border-white/5 rounded-lg px-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500/50 transition-colors"
                            placeholder="you@domain.com"
                        />
                    </div>

                    <div>
                        <label className="text-xs font-semibold text-slate-300 block mb-2">Password</label>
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
                        {loading ? "Registering..." : "Sign Up"}
                    </button>
                </form>

                <p className="text-center text-xs text-slate-500 mt-6">
                    Already have an account?{" "}
                    <Link href="/login" className="text-blue-400 hover:underline">
                        Login here
                    </Link>
                </p>
            </div>
        </main>
    );
}
