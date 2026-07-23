"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams, useRouter } from "next/navigation";
import { authClient } from "../../../lib/auth-client";
import { toast } from "sonner";
import { CheckCircle2, ShieldAlert, Loader2, Mail } from "lucide-react";

export default function VerifyEmailPage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const token = searchParams.get("token");

    const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const [resendEmail, setResendEmail] = useState("");
    const [isResending, setIsResending] = useState(false);

    useEffect(() => {
        if (!token) {
            setStatus("error");
            setErrorMsg("Verification token is missing. Please check your verification path link.");
            return;
        }

        const verifyToken = async () => {
            try {
                await authClient.post("/auth/verify-email", null, {
                    params: { token: token },
                });
                setStatus("success");
                toast.success("Email successfully verified!");
            } catch (err: any) {
                setStatus("error");
                const detail = err.response?.data?.detail || "The verification token has expired or is invalid.";
                setErrorMsg(detail);
            }
        };

        verifyToken();
    }, [token]);

    const handleResend = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!resendEmail) {
            toast.error("Please enter your email address.");
            return;
        }
        setIsResending(true);
        try {
            await authClient.post("/auth/resend-verification", null, {
                params: { email: resendEmail },
            });
            toast.success("Verification email resent. Please check your inbox.");
            setResendEmail("");
        } catch (err: any) {
            const detail = err.response?.data?.detail || "Failed to resend. Please try again.";
            toast.error(detail);
        } finally {
            setIsResending(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="space-y-2">
                <h2 className="text-3xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
                    Email Verification
                </h2>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                    Verifying your account with AlphaForge security.
                </p>
            </div>

            {status === "loading" && (
                <div className="flex flex-col items-center justify-center py-12 space-y-4">
                    <Loader2 className="h-10 w-10 text-violet-600 animate-spin" />
                    <span className="text-sm text-slate-550 dark:text-slate-450 font-medium">Verifying your token credentials...</span>
                </div>
            )}

            {status === "success" && (
                <div className="space-y-6 text-center py-6">
                    <div className="flex justify-center">
                        <div className="p-3 bg-emerald-50 dark:bg-emerald-950/20 border border-emerald-250 dark:border-emerald-900 rounded-2xl">
                            <CheckCircle2 className="h-10 w-10 text-emerald-500" />
                        </div>
                    </div>
                    <div className="space-y-2">
                        <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">Verify Succeeded</h3>
                        <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                            Your email has been verified. You can now log into your dashboards.
                        </p>
                    </div>
                    <Link
                        href="/login"
                        className="inline-block w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-colors"
                    >
                        Proceed to Sign In
                    </Link>
                </div>
            )}

            {status === "error" && (
                <div className="space-y-6">
                    <div className="flex gap-2.5 p-4 rounded-xl bg-red-50 dark:bg-rose-950/20 border border-red-200 dark:border-rose-950 text-red-600 dark:text-rose-400">
                        <ShieldAlert className="h-5.5 w-5.5 flex-shrink-0" />
                        <div className="text-sm font-medium">{errorMsg}</div>
                    </div>

                    <div className="border-t border-slate-200 dark:border-slate-850 pt-6 space-y-4">
                        <h3 className="font-semibold text-slate-900 dark:text-slate-100 text-sm">Resend Verification Email</h3>
                        <form onSubmit={handleResend} className="space-y-3">
                            <div className="relative">
                                <input
                                    type="email"
                                    disabled={isResending}
                                    placeholder="e.g. john@example.com"
                                    value={resendEmail}
                                    onChange={(e) => setResendEmail(e.target.value)}
                                    className="w-full pl-4 pr-10 py-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                                    required
                                />
                                <button
                                    type="submit"
                                    disabled={isResending}
                                    className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-violet-600 hover:text-violet-500 transition-colors disabled:opacity-50"
                                >
                                    <Mail className="h-5 w-5" />
                                </button>
                            </div>
                            <button
                                type="submit"
                                disabled={isResending}
                                className="w-full text-xs font-semibold py-2.5 px-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors disabled:opacity-50"
                            >
                                {isResending ? "Resending..." : "Resend Link"}
                            </button>
                        </form>
                    </div>

                    <div className="text-center">
                        <Link href="/login" className="text-sm font-semibold text-violet-650 hover:text-violet-500 transition-colors">
                            Return to Sign In
                        </Link>
                    </div>
                </div>
            )}
        </div>
    );
}
