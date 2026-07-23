"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { authClient } from "../../../lib/auth-client";
import { toast } from "sonner";
import { Mail, CheckCircle2, ShieldAlert } from "lucide-react";

const forgotSchema = z.object({
    email: z.string().email("Invalid email address"),
});

type ForgotFormValues = z.infer<typeof forgotSchema>;

export default function ForgotPasswordPage() {
    const [isLoading, setIsLoading] = useState(false);
    const [isSent, setIsSent] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<ForgotFormValues>({
        resolver: zodResolver(forgotSchema),
    });

    const onSubmit = async (data: ForgotFormValues) => {
        setIsLoading(true);
        setErrorMsg(null);
        try {
            await authClient.post("/auth/request-password-reset", null, {
                params: {
                    email: data.email,
                },
            });

            setIsSent(true);
            toast.success("Password reset email sent successfully!");
        } catch (err: any) {
            const detail = err.response?.data?.detail || "Failed to submit request. Please try again.";
            setErrorMsg(detail);
            toast.error(detail);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="space-y-2">
                <h2 className="text-3xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
                    Reset Password
                </h2>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                    We will email you a secure link to reset your account password.
                </p>
            </div>

            {isSent ? (
                <div className="space-y-6 text-center py-6">
                    <div className="flex justify-center">
                        <div className="p-3 bg-emerald-50 dark:bg-emerald-950/20 border border-emerald-250 dark:border-emerald-900 rounded-2xl">
                            <CheckCircle2 className="h-10 w-10 text-emerald-500" />
                        </div>
                    </div>
                    <div className="space-y-2">
                        <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">Check your email</h3>
                        <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                            If an account exists for that email address, you will receive a secure page link shortly.
                        </p>
                    </div>
                    <Link
                        href="/login"
                        className="inline-block w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-colors"
                    >
                        Return to Sign In
                    </Link>
                </div>
            ) : (
                <>
                    {errorMsg && (
                        <div className="flex gap-2.5 p-4 rounded-xl bg-red-50 dark:bg-rose-950/20 border border-red-200 dark:border-rose-950 text-red-600 dark:text-rose-400">
                            <ShieldAlert className="h-5.5 w-5.5 flex-shrink-0" />
                            <div className="text-sm font-medium">{errorMsg}</div>
                        </div>
                    )}

                    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                        <div>
                            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
                                Email Address
                            </label>
                            <div className="relative">
                                <input
                                    type="email"
                                    disabled={isLoading}
                                    placeholder="john@example.com"
                                    {...register("email")}
                                    className="w-full pl-4 pr-10 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                                />
                                <div className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400">
                                    <Mail className="h-5 w-5" />
                                </div>
                            </div>
                            {errors.email && (
                                <p className="text-xs text-red-500 mt-1 font-medium">{errors.email.message}</p>
                            )}
                        </div>

                        <button
                            type="submit"
                            disabled={isLoading}
                            className="w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-gradient-to-r from-violet-600 to-indigo-650 hover:from-violet-500 hover:to-indigo-550 transition-all disabled:opacity-50"
                        >
                            {isLoading ? "Sending Link..." : "Send Reset Link"}
                        </button>
                    </form>

                    <p className="text-center text-xs text-slate-500 dark:text-slate-400">
                        Remembered your password?{" "}
                        <Link href="/login" className="font-semibold text-violet-650 hover:text-violet-500 transition-colors">
                            Sign In
                        </Link>
                    </p>
                </>
            )}
        </div>
    );
}
