import React from 'react';
import OperationsConsole from '@/components/observability/OperationsConsole';

export const metadata = {
    title: 'Operations Dashboard & Telemetry Explorer - AlphaForge AI',
    description: 'Tracks OpenTelemetry traces, checks dependency health states, monitors availability SLO targets, and inspects K8s capacity projections.',
};

export default function ObservabilityPage() {
    return <OperationsConsole />;
}
