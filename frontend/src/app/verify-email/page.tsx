"use client";

import React, { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";

function VerifyEmailContent() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const token = searchParams.get("token") || "";

    const [loading, setLoading] = useState(true);
    const [success, setSuccess] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (!token) {
            setError("Verification token missing");
            setLoading(false);
            return;
        }

        fetch(`http://localhost:8000/auth/verify-email?token=${encodeURIComponent(token)}`, {
            method: "POST"
        })
            .then((res) => {
                if (!res.ok) throw new Error("Verification failed");
                setSuccess(true);
            })
            .catch((err) => setError(err.message || "Failed to verify email"))
            .finally(() => setLoading(false));
    }, [token]);

    return (
        <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
            <div className="max-w-md w-full bg-slate-900/40 border border-white/10 rounded-2xl p-8 backdrop-blur-md shadow-2xl">
                <h2 className="text-3xl font-bold tracking-tight text-white mb-2 bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                    Email Verification
                </h2>

                <div className="my-6">
                    {loading ? (
                        <p className="text-slate-400 text-sm">Verifying your email token, please wait...</p>
                    ) : success ? (
                        <div className="space-y-4">
                            <p className="text-emerald-400 text-sm">Email successfully verified!</p>
                            <Link href="/login" className="inline-block px-4 py-2 bg-blue-550 text-white rounded-lg text-xs font-semibold">
                                Proceed to Login
                            </Link>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            <p className="text-red-400 text-sm">{error || "Verification issue occurred."}</p>
                            <Link href="/register" className="text-xs text-blue-400 hover:underline">
                                Create a new account
                            </Link>
                        </div>
                    )}
                </div>
            </div>
        </main>
    );
}

export default function VerifyEmailPage() {
    return (
        <Suspense fallback={
            <main className="min-h-screen bg-[#05070f] flex flex-col items-center justify-center p-6">
                <div className="text-white text-sm animate-pulse">Initializing Verification...</div>
            </main>
        }>
            <VerifyEmailContent />
        </Suspense>
    );
}

