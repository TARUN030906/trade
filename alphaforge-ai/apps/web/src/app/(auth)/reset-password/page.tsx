"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { authClient } from "../../../lib/auth-client";
import { toast } from "sonner";
import { Eye, EyeOff, ShieldAlert, CheckCircle2 } from "lucide-react";

const resetSchema = z.object({
    password: z.string()
        .min(8, "Password must be at least 8 characters")
        .regex(/[A-Z]/, "Password must contain at least one uppercase letter")
        .regex(/[a-z]/, "Password must contain at least one lowercase letter")
        .regex(/[0-9]/, "Password must contain at least one number"),
    confirmPassword: z.string(),
}).refine((data) => data.password === data.confirmPassword, {
    message: "Passwords do not match",
    path: ["confirmPassword"],
});

type ResetFormValues = z.infer<typeof resetSchema>;

export default function ResetPasswordPage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const token = searchParams.get("token");

    const [isLoading, setIsLoading] = useState(false);
    const [isSuccess, setIsSuccess] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<ResetFormValues>({
        resolver: zodResolver(resetSchema),
    });

    const onSubmit = async (data: ResetFormValues) => {
        if (!token) {
            toast.error("Reset token is missing from the URL.");
            return;
        }
        setIsLoading(true);
        setErrorMsg(null);
        try {
            await authClient.post("/auth/reset-password", {
                token: token,
                new_password: data.password,
            });

            setIsSuccess(true);
            toast.success("Password successfully reset!");
        } catch (err: any) {
            const detail = err.response?.data?.detail || "Reset request expired or token was invalid.";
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
                    New Password
                </h2>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                    Enter your new password below.
                </p>
            </div>

            {!token ? (
                <div className="flex gap-2.5 p-4 rounded-xl bg-red-50 dark:bg-rose-950/20 border border-red-200 dark:border-rose-950 text-red-600 dark:text-rose-400">
                    <ShieldAlert className="h-5.5 w-5.5 flex-shrink-0" />
                    <div className="text-sm font-medium">Invalid or missing reset token. Please request a new link.</div>
                </div>
            ) : isSuccess ? (
                <div className="space-y-6 text-center py-6">
                    <div className="flex justify-center">
                        <div className="p-3 bg-emerald-50 dark:bg-emerald-950/20 border border-emerald-250 dark:border-emerald-900 rounded-2xl">
                            <CheckCircle2 className="h-10 w-10 text-emerald-500" />
                        </div>
                    </div>
                    <div className="space-y-2">
                        <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">Password Changed</h3>
                        <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                            Your password has been successfully updated. You can now log in using your new credentials.
                        </p>
                    </div>
                    <Link
                        href="/login"
                        className="inline-block w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-colors"
                    >
                        Go to Sign In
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
                                New Password
                            </label>
                            <div className="relative">
                                <input
                                    type={showPassword ? "text" : "password"}
                                    disabled={isLoading}
                                    placeholder="••••••••"
                                    {...register("password")}
                                    className="w-full pl-4 pr-10 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowPassword(!showPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition-colors"
                                >
                                    {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                                </button>
                            </div>
                            {errors.password && (
                                <p className="text-xs text-red-500 mt-1 font-medium">{errors.password.message}</p>
                            )}
                        </div>

                        <div>
                            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
                                Confirm Password
                            </label>
                            <div className="relative">
                                <input
                                    type={showConfirmPassword ? "text" : "password"}
                                    disabled={isLoading}
                                    placeholder="••••••••"
                                    {...register("confirmPassword")}
                                    className="w-full pl-4 pr-10 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition-colors"
                                >
                                    {showConfirmPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                                </button>
                            </div>
                            {errors.confirmPassword && (
                                <p className="text-xs text-red-500 mt-1 font-medium">{errors.confirmPassword.message}</p>
                            )}
                        </div>

                        <button
                            type="submit"
                            disabled={isLoading}
                            className="w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-gradient-to-r from-violet-600 to-indigo-650 hover:from-violet-500 hover:to-indigo-550 transition-all disabled:opacity-50"
                        >
                            {isLoading ? "Updating Password..." : "Update Password"}
                        </button>
                    </form>
                </>
            )}
        </div>
    );
}
