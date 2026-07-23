import type { Metadata } from 'next';

export const metadata: Metadata = { title: 'Backtesting' };

function PlaceholderPage({ icon, title, description }: { icon: string; title: string; description: string }) {
    return (
        <div className="flex h-full items-center justify-center p-8">
            <div className="max-w-md text-center">
                <div className="mb-4 text-5xl">{icon}</div>
                <h1 className="mb-2 text-2xl font-bold">{title}</h1>
                <p className="text-muted-foreground">{description}</p>
                <div className="mt-6 rounded-xl border border-dashed border-border p-6 text-sm text-muted-foreground/60">
                    Module under construction — Architecture & shell complete.
                </div>
            </div>
        </div>
    );
}

export default function BacktestingPage() {
    return <PlaceholderPage icon="🧪" title="Backtesting" description="Run historical simulations of your strategies with tick-accurate data and performance attribution." />;
}
