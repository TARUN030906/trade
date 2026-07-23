"use client";

import React from "react";
import Link from "next/link";
import { Shield } from "lucide-react";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
    return (
        <div className="min-h-screen grid grid-cols-1 lg:grid-cols-12 bg-slate-50 dark:bg-slate-950 transition-colors duration-300">
            {/* Left side: branding pane (hidden on mobile) */}
            <div className="hidden lg:flex lg:col-span-5 relative bg-slate-900 dark:bg-slate-950 border-r border-slate-800 flex-col justify-between p-12 overflow-hidden">
                {/* Glow Effects */}
                <div className="absolute top-[-20%] left-[-20%] w-[80%] h-[80%] rounded-full bg-violet-600/10 blur-[120px] pointer-events-none" />
                <div className="absolute bottom-[-20%] right-[-20%] w-[80%] h-[80%] rounded-full bg-emerald-500/10 blur-[120px] pointer-events-none" />

                <div className="flex items-center gap-2 z-10">
                    <div className="p-2 bg-gradient-to-tr from-violet-600 to-emerald-500 rounded-lg shadow-lg">
                        <Shield className="h-6 w-6 text-white" />
                    </div>
                    <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-200">
                        AlphaForge Identity
                    </span>
                </div>

                <div className="space-y-6 z-10">
                    <h1 className="text-4xl font-extrabold tracking-tight text-white leading-tight">
                        Security. Scalability. Complete Control.
                    </h1>
                    <p className="text-slate-400 text-lg leading-relaxed">
                        Protecting your quantitative pipelines and machine learning algorithms with military-grade credentials rotation, multi-device session checking, and RBAC-enabled workspaces.
                    </p>
                </div>

                <div className="text-xs text-slate-500 dark:text-slate-600 z-10 flex justify-between">
                    <span>&copy; {new Date().getFullYear()} AlphaForge AI Inc.</span>
                    <Link href="/terms" className="hover:text-slate-300 transition-colors">
                        Terms of Use
                    </Link>
                </div>
            </div>

            {/* Right side: form area */}
            <div className="lg:col-span-7 flex items-center justify-center p-6 sm:p-12 md:p-20 relative">
                <div className="absolute top-10 right-10 flex gap-2">
                    {/* Theme custom triggers can be added here if needed */}
                </div>
                <div className="w-full max-w-[460px] space-y-8">{children}</div>
            </div>
        </div>
    );
}
