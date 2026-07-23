"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { authClient } from "../../../lib/auth-client";
import { useAuthStore } from "../../../store/auth-store";
import { OAuthButtons } from "../../../components/auth/OAuthButtons";
import { toast } from "sonner";
import { Eye, EyeOff, ShieldAlert } from "lucide-react";

const loginSchema = z.object({
    username: z.string().min(1, "Username or Email is required"),
    password: z.string().min(1, "Password is required"),
    remember_me: z.boolean().default(false),
});

type LoginFormValues = z.infer<typeof loginSchema>;

export default function LoginPage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const redirectPath = searchParams.get("redirect") || "/dashboard";

    const { setUser, setActiveWorkspaceId } = useAuthStore();
    const [showPassword, setShowPassword] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<LoginFormValues>({
        resolver: zodResolver(loginSchema),
    });

    const onSubmit = async (data: LoginFormValues) => {
        setIsLoading(true);
        setErrorMsg(null);
        try {
            // Build form-urlencoded request as standard OAuth2 password flow expects
            const formData = new URLSearchParams();
            formData.append("username", data.username);
            formData.append("password", data.password);
            formData.append("remember_me", String(data.remember_me));

            await authClient.post("/auth/login", formData, {
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                },
            });

            // Query current user details on success
            const userRes = await authClient.get("/auth/me");
            setUser(userRes.data);

            // Verify active workspace
            try {
                const wsResponse = await authClient.get("/workspaces/active-id");
                setActiveWorkspaceId(wsResponse.data.active_id);
            } catch {
                // Safe to bypass workspace retrieval if not initialized
            }

            toast.success("Successfully logged in!");
            router.push(redirectPath);
        } catch (err: any) {
            const detail = err.response?.data?.detail || "Invalid credentials or login failure";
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
                    Sign In
                </h2>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                    Access your AlphaForge dashboard and workspaces.
                </p>
            </div>

            {errorMsg && (
                <div className="flex gap-2.5 p-4 rounded-xl bg-red-50 dark:bg-rose-950/20 border border-red-200 dark:border-rose-950 text-red-600 dark:text-rose-400">
                    <ShieldAlert className="h-5.5 w-5.5 flex-shrink-0" />
                    <div className="text-sm font-medium">{errorMsg}</div>
                </div>
            )}

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                <div>
                    <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
                        Username or Email
                    </label>
                    <input
                        type="text"
                        disabled={isLoading}
                        placeholder="e.g. quant_trader"
                        {...register("username")}
                        className="w-full px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                    />
                    {errors.username && (
                        <p className="text-xs text-red-500 mt-1 font-medium">{errors.username.message}</p>
                    )}
                </div>

                <div>
                    <div className="flex items-center justify-between mb-1.5">
                        <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300">
                            Password
                        </label>
                        <Link
                            href="/forgot-password"
                            className="text-xs font-semibold text-violet-600 hover:text-violet-500 transition-colors"
                        >
                            Forgot password?
                        </Link>
                    </div>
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

                <div className="flex items-center justify-between py-1">
                    <label className="flex items-center gap-2 cursor-pointer select-none">
                        <input
                            type="checkbox"
                            {...register("remember_me")}
                            className="h-4.5 w-4.5 rounded border-slate-200 dark:border-slate-800 text-violet-600 focus:ring-violet-500 bg-white dark:bg-slate-950 transition-colors cursor-pointer"
                        />
                        <span className="text-xs text-slate-650 dark:text-slate-400 font-medium">
                            Remember me on this device
                        </span>
                    </label>
                </div>

                <button
                    type="submit"
                    disabled={isLoading}
                    className="w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-gradient-to-r from-violet-600 to-indigo-650 hover:from-violet-500 hover:to-indigo-550 shadow-md hover:shadow-lg transition-all disabled:opacity-50 flex items-center justify-center gap-2"
                >
                    {isLoading ? "Signing In..." : "Sign In"}
                </button>
            </form>

            <OAuthButtons isLoading={isLoading} />

            <p className="text-center text-xs text-slate-500 dark:text-slate-400">
                Don&apos;t have an account?{" "}
                <Link href="/register" className="font-semibold text-violet-650 hover:text-violet-500 transition-colors">
                    Create Account
                </Link>
            </p>
        </div>
    );
}
