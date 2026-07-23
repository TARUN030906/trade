import React from 'react';
import BillingDashboard from '@/components/billing/BillingDashboard';

export const metadata = {
    title: 'Billing & Subscriptions - AlphaForge AI',
    description: 'Manage subscription plans, check entitlement snapshot quotas, allocate licenses, and review invoicing.',
};

export default function BillingPage() {
    return <BillingDashboard />;
}
