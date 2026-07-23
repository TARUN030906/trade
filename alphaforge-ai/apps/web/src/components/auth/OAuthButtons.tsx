"use client";

import React from "react";
import { Chrome, GitBranch, Terminal } from "lucide-react";

interface OAuthButtonsProps {
    isLoading?: boolean;
}

export const OAuthButtons: React.FC<OAuthButtonsProps> = ({ isLoading }) => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

    const handleOAuthLogin = (provider: string) => {
        // Redirect to the FastAPI OAuth login gateway endpoint
        window.location.href = `${API_URL}/auth/oauth/${provider}/login`;
    };

    return (
        <div className="space-y-3 w-full">
            <div className="relative my-4">
                <div className="absolute inset-0 flex items-center">
                    <div className="w-full border-t border-slate-200 dark:border-slate-800"></div>
                </div>
                <div className="relative flex justify-center text-xs uppercase">
                    <span className="bg-white dark:bg-slate-950 px-2 text-slate-500 dark:text-slate-400">
                        or continue with
                    </span>
                </div>
            </div>

            <div className="grid grid-cols-3 gap-3">
                <button
                    type="button"
                    onClick={() => handleOAuthLogin("google")}
                    disabled={isLoading}
                    className="flex items-center justify-center py-2.5 px-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors disabled:opacity-50"
                    title="Sign in with Google"
                >
                    <Chrome className="h-5 w-5 text-red-500" />
                </button>

                <button
                    type="button"
                    onClick={() => handleOAuthLogin("github")}
                    disabled={isLoading}
                    className="flex items-center justify-center py-2.5 px-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors disabled:opacity-50"
                    title="Sign in with GitHub"
                >
                    <GitBranch className="h-5 w-5 text-slate-900 dark:text-slate-100" />
                </button>

                <button
                    type="button"
                    onClick={() => handleOAuthLogin("microsoft")}
                    disabled={isLoading}
                    className="flex items-center justify-center py-2.5 px-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors disabled:opacity-50"
                    title="Sign in with Microsoft"
                >
                    <Terminal className="h-5 w-5 text-blue-500" />
                </button>
            </div>
        </div>
    );
};
