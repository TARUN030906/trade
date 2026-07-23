'use client';

import React, { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ThemeProvider } from 'next-themes';
import { Toaster } from 'sonner';

export function Providers({ children }: { children: React.ReactNode }) {
    const [queryClient] = useState(
        () =>
            new QueryClient({
                defaultOptions: {
                    queries: {
                        refetchOnWindowFocus: false,
                        staleTime: 60 * 1000,
                        retry: 1,
                    },
                },
            })
    );

    React.useEffect(() => {
        if (typeof window !== 'undefined' && 'serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js')
                .then((reg) => {
                    console.log('[Service Worker] Scope:', reg.scope);

                    // Listen to background sync triggers from Service Worker.
                    navigator.serviceWorker.addEventListener('message', async (event) => {
                        if (event.data && event.data.type === 'SYNC_TRIGGER') {
                            console.log('[Service Worker] Sync trigger received');
                            const { SynchronizationEngine } = await import('../lib/offline/offline-sync');
                            await SynchronizationEngine.triggerSync("default-workspace", {
                                online: navigator.onLine,
                                latency: 15,
                                bandwidth: 10
                            });
                        }
                    });
                })
                .catch((err) => {
                    console.error('[Service Worker] Registration failed:', err);
                });
        }
    }, []);

    return (
        <QueryClientProvider client={queryClient}>
            <ThemeProvider
                attribute="class"
                defaultTheme="dark"
                enableSystem
                disableTransitionOnChange={false}
            >
                {children}
                <Toaster
                    position="bottom-right"
                    theme="dark"
                    richColors
                    closeButton
                    toastOptions={{
                        style: {
                            background: 'hsl(222 47% 8%)',
                            border: '1px solid hsl(220 30% 14%)',
                            color: 'hsl(213 31% 91%)',
                        },
                    }}
                />
            </ThemeProvider>
        </QueryClientProvider>
    );
}
