import React from 'react';
import RecoveryCenter from '@/components/disaster/RecoveryCenter';

export const metadata = {
    title: 'Disaster Recovery Console - AlphaForge AI',
    description: 'Manage active-passive disaster recovery pipelines, database promotions, S3 backups, and simulated chaos workloads.',
};

export default function DisasterPage() {
    return <RecoveryCenter />;
}
