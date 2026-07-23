import type { Metadata } from 'next';
import { DecisionDashboard } from '../../../components/decision/DecisionDashboard';

export const metadata: Metadata = {
    title: 'AI Decision Support'
};

export default function DecisionPage() {
    return (
        <div className="h-full flex flex-col bg-[#09090b]">
            <DecisionDashboard symbol="BTCUSDT" timeframe="1m" />
        </div>
    );
}
