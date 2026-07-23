import './globals.css';
import React from 'react';
import { Providers } from '../components/Providers';

export const metadata = {
    title: {
        template: '%s | AlphaForge AI',
        default: 'AlphaForge AI — Institutional Trading Intelligence',
    },
    description: 'Production-grade AI-powered trading platform with real-time market intelligence, portfolio analytics, and strategy automation.',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
    return (
        <html lang="en" suppressHydrationWarning>
            <body className="bg-background text-foreground antialiased">
                <Providers>
                    {children}
                </Providers>
            </body>
        </html>
    );
}
