"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "../../../hooks/useAuth";
import { authClient } from "../../../lib/auth-client";
import { SessionManager } from "../../../components/auth/SessionManager";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { User as UserIcon, Mail, ShieldAlert, CheckCircle2, ShieldCheck, Globe, Paintbrush } from "lucide-react";

interface ProfileFormData {
    display_name: string;
    theme: string;
    locale: string;
}

export default function ProfilePage() {
    const { user, checkAuth } = useAuth();
    const [isSaving, setIsSaving] = useState(false);
    const [isResending, setIsResending] = useState(false);

    const { register, handleSubmit, reset } = useForm<ProfileFormData>();

    useEffect(() => {
        if (user) {
            reset({
                display_name: user.display_name || "",
                // Default values which can be customized
                theme: "dark",
                locale: "en-US",
            });
        }
    }, [user, reset]);

    const onSubmitProfile = async (data: ProfileFormData) => {
        setIsSaving(true);
        try {
            // Update display name via profile service backend update router
            await authClient.put("/profile/metadata", {
                display_name: data.display_name,
            });

            // Update system settings (theme and locale)
            await authClient.put("/profile/settings", {
                theme: data.theme,
                locale: data.locale,
            });

            toast.success("Profile preferences successfully updated!");
            await checkAuth(); // Refresh Zustand session user instance
        } catch {
            toast.error("Failed to update profile configurations");
        } finally {
            setIsSaving(false);
        }
    };

    const handleResendVerification = async () => {
        if (!user?.email) return;
        setIsResending(true);
        try {
            await authClient.post("/auth/resend-verification", null, {
                params: { email: user.email },
            });
            toast.success("Verification email successfully resent to registered address.");
        } catch {
            toast.error("Failed to resend verification email.");
        } finally {
            setIsResending(false);
        }
    };

    if (!user) return null;

    return (
        <div className="max-w-4xl mx-auto space-y-8 px-4 py-8">
            {/* Page Title */}
            <div>
                <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">Profile Settings</h1>
                <p className="text-sm text-slate-550 dark:text-slate-400 mt-1">
                    Identity management, account metadata, security status, and active token session tracking.
                </p>
            </div>

            {/* Email Verification Banner */}
            {!user.email_verified && (
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl bg-amber-50 dark:bg-amber-955/20 border border-amber-200 dark:border-amber-950 text-amber-800 dark:text-amber-400">
                    <div className="flex gap-3">
                        <ShieldAlert className="h-5.5 w-5.5 flex-shrink-0 text-amber-500" />
                        <div>
                            <div className="font-semibold text-sm">Verify your email address</div>
                            <p className="text-xs text-amber-700 dark:text-amber-500 mt-0.5">
                                Your account is currently unverified. Some developer workspace features require registered email verification.
                            </p>
                        </div>
                    </div>
                    <button
                        onClick={handleResendVerification}
                        disabled={isResending}
                        className="flex-shrink-0 text-xs font-semibold px-3 py-1.5 bg-amber-500 hover:bg-amber-600 text-white rounded-lg transition-colors disabled:opacity-50"
                    >
                        {isResending ? "Resending..." : "Resend Link"}
                    </button>
                </div>
            )}

            {/* Primary configuration cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* Left Side: Avatar & core stats */}
                <div className="md:col-span-1 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 rounded-xl p-5 flex flex-col items-center justify-center text-center space-y-4">
                    <div className="h-20 w-20 rounded-full bg-slate-100 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 flex items-center justify-center">
                        {user.avatar_url ? (
                            // eslint-disable-next-line @next/next/no-img-element
                            <img src={user.avatar_url} alt="Avatar" className="h-full w-full rounded-full object-cover" />
                        ) : (
                            <UserIcon className="h-10 w-10 text-slate-400" />
                        )}
                    </div>
                    <div>
                        <h2 className="font-bold text-lg text-slate-900 dark:text-slate-100">
                            {user.display_name || user.username}
                        </h2>
                        <p className="text-xs text-slate-500 dark:text-slate-400">@{user.username}</p>
                    </div>
                    <span className="flex items-center gap-1 text-[11px] font-semibold bg-violet-50 dark:bg-violet-950/30 text-violet-650 dark:text-violet-400 px-2 py-0.5 rounded-full">
                        Role: {user.role || "User"}
                    </span>
                </div>

                {/* Right Side: Account metadata and security updating */}
                <form onSubmit={handleSubmit(onSubmitProfile)} className="md:col-span-2 space-y-6">
                    <div className="border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 rounded-xl p-6 space-y-4">
                        <h3 className="text-md font-semibold text-slate-900 dark:text-slate-100 pb-2 border-b border-slate-100 dark:border-slate-900">
                            Account Attributes
                        </h3>

                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <div>
                                <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1.5">
                                    Display Name
                                </label>
                                <input
                                    type="text"
                                    {...register("display_name")}
                                    className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-sm text-slate-905 dark:text-slate-105 placeholder:text-slate-400 focus:outline-none focus:ring-1 focus:ring-violet-600 focus:border-violet-600 transition-shadow"
                                />
                            </div>

                            <div>
                                <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1.5">
                                    Email Address
                                </label>
                                <div className="relative">
                                    <input
                                        type="email"
                                        disabled
                                        value={user.email}
                                        className="w-full pl-3 pr-8 py-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900 text-sm text-slate-500 dark:text-slate-400 cursor-not-allowed"
                                    />
                                    <div className="absolute right-2.5 top-1/2 -translate-y-1/2">
                                        {user.email_verified ? (
                                            <span title="Verified">
                                                <ShieldCheck className="h-4 w-4 text-emerald-500" />
                                            </span>
                                        ) : (
                                            <span title="Unverified">
                                                <ShieldAlert className="h-4 w-4 text-rose-500" />
                                            </span>
                                        )}
                                    </div>
                                </div>
                            </div>

                            <div>
                                <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1.5 flex items-center gap-1">
                                    <Paintbrush className="h-3.5 w-3.5" /> Core Theme
                                </label>
                                <select
                                    {...register("theme")}
                                    className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-sm text-slate-905 dark:text-slate-105 focus:outline-none focus:ring-1 focus:ring-violet-600"
                                >
                                    <option value="light">Light Mode</option>
                                    <option value="dark">Dark Mode</option>
                                    <option value="system">System Preference</option>
                                </select>
                            </div>

                            <div>
                                <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1.5 flex items-center gap-1">
                                    <Globe className="h-3.5 w-3.5" /> Language / Locale
                                </label>
                                <select
                                    {...register("locale")}
                                    className="w-full px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-sm text-slate-905 dark:text-slate-105 focus:outline-none focus:ring-1 focus:ring-violet-600"
                                >
                                    <option value="en-US">English (US)</option>
                                    <option value="es-ES">Español (ES)</option>
                                    <option value="zh-CN">Chinese (CN)</option>
                                    <option value="de-DE">Deutsch (DE)</option>
                                </select>
                            </div>
                        </div>

                        <div className="flex justify-end pt-2">
                            <button
                                type="submit"
                                disabled={isSaving}
                                className="text-xs font-semibold px-4 py-2 bg-gradient-to-r from-violet-600 to-indigo-650 hover:from-violet-500 hover:to-indigo-550 text-white rounded-lg shadow transition-all disabled:opacity-50"
                            >
                                {isSaving ? "Saving Settings..." : "Save Preferences"}
                            </button>
                        </div>
                    </div>
                </form>
            </div>

            <div className="border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 rounded-xl p-6">
                <SessionManager />
            </div>
        </div>
    );
}
