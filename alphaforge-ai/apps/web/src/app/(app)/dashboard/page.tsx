import type { Metadata } from 'next';
import { DashboardGrid } from '../../../components/dashboard/DashboardGrid';

export const metadata: Metadata = {
    title: 'Dashboard',
    description: 'AlphaForge AI main dashboard with market overview and portfolio widgets.',
};

export default function DashboardPage() {
    return <DashboardGrid />;
}
