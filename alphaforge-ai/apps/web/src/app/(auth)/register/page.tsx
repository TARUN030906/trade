"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { authClient } from "../../../lib/auth-client";
import { useAuthStore } from "../../../store/auth-store";
import { OAuthButtons } from "../../../components/auth/OAuthButtons";
import { toast } from "sonner";
import { Eye, EyeOff, ShieldAlert } from "lucide-react";

// Use Zod custom method helper since hookform resolver handles z.object
const registerSchema = z.object({
    username: z.string()
        .min(3, "Username must be at least 3 characters")
        .max(30, "Username must be at most 30 characters")
        .regex(/^[a-zA-Z0-9_\-]+$/, "Username can only contain letters, numbers, underscores and hyphens"),
    email: z.string().email("Invalid email address"),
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

type RegisterFormValues = z.infer<typeof registerSchema>;

export default function RegisterPage() {
    const router = useRouter();
    const { setUser } = useAuthStore();
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<RegisterFormValues>({
        resolver: zodResolver(registerSchema),
    });

    const onSubmit = async (data: RegisterFormValues) => {
        setIsLoading(true);
        setErrorMsg(null);
        try {
            const response = await authClient.post("/auth/register", {
                username: data.username,
                email: data.email,
                password: data.password,
            });

            // Register automatically registers and initiates email verification workflow
            toast.success("Account successfully created! Verification email has been sent.");
            router.push("/login");
        } catch (err: any) {
            const detail = err.response?.data?.detail || "Registration failed. Please try again.";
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
                    Create Account
                </h2>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                    Get started with your custom quantum workspaces.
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
                        Username
                    </label>
                    <input
                        type="text"
                        disabled={isLoading}
                        placeholder="trader_john"
                        {...register("username")}
                        className="w-full px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                    />
                    {errors.username && (
                        <p className="text-xs text-red-500 mt-1 font-medium">{errors.username.message}</p>
                    )}
                </div>

                <div>
                    <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
                        Email Address
                    </label>
                    <input
                        type="email"
                        disabled={isLoading}
                        placeholder="john@example.com"
                        {...register("email")}
                        className="w-full px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-600/20 focus:border-violet-600 transition-shadow disabled:opacity-50"
                    />
                    {errors.email && (
                        <p className="text-xs text-red-500 mt-1 font-medium">{errors.email.message}</p>
                    )}
                </div>

                <div>
                    <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
                        Password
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
                    className="w-full py-2.5 px-4 rounded-xl font-semibold text-white bg-gradient-to-r from-violet-600 to-indigo-650 hover:from-violet-500 hover:to-indigo-550 shadow-md hover:shadow-lg transition-all disabled:opacity-50 flex items-center justify-center gap-2"
                >
                    {isLoading ? "Creating Account..." : "Create Account"}
                </button>
            </form>

            <OAuthButtons isLoading={isLoading} />

            <p className="text-center text-xs text-slate-500 dark:text-slate-400">
                Already have an account?{" "}
                <Link href="/login" className="font-semibold text-violet-650 hover:text-violet-500 transition-colors">
                    Sign In
                </Link>
            </p>
        </div>
    );
}
