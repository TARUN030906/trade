'use client';

import { useEffect } from 'react';
import Link from 'next/link';
import { AlertTriangle, RefreshCw } from 'lucide-react';

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
    useEffect(() => {
        console.error('AlphaForge AI Error:', error);
    }, [error]);

    return (
        <div className="flex min-h-screen items-center justify-center bg-background">
            <div className="max-w-md text-center px-6">
                <div className="mb-4 flex justify-center">
                    <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-destructive/15">
                        <AlertTriangle className="h-8 w-8 text-destructive" />
                    </div>
                </div>
                <h1 className="mb-2 text-2xl font-bold">Something went wrong</h1>
                <p className="mb-2 text-muted-foreground">
                    An unexpected error occurred. Our team has been notified.
                </p>
                {error.digest && (
                    <p className="mb-6 text-[11px] font-mono text-muted-foreground/60">
                        Error ID: {error.digest}
                    </p>
                )}
                <div className="flex justify-center gap-3">
                    <button
                        onClick={reset}
                        className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
                    >
                        <RefreshCw className="h-3.5 w-3.5" />
                        Try Again
                    </button>
                    <Link
                        href="/dashboard"
                        className="inline-flex items-center gap-2 rounded-lg border border-border px-4 py-2.5 text-sm font-medium hover:bg-accent transition-colors"
                    >
                        Dashboard
                    </Link>
                </div>
            </div>
        </div>
    );
}
