import "./globals.css";
import React from "react";

export const metadata = {
    title: "AlphaForge AI — TradeMind Intelligence Portal",
    description: "Production-grade Security Privacy Auditing and Realtime Portfolio Analytics Engine",
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en">
            <body>
                {children}
            </body>
        </html>
    );
}
