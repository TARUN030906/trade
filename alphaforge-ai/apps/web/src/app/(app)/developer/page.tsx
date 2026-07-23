import React from 'react';
import DeveloperPortal from '@/components/developer/DeveloperPortal';

export const metadata = {
    title: 'Developer Integrations & APIs - AlphaForge AI',
    description: 'Provisions developer API Keys, rotates credentials, configures HMAC live webhooks, and views proxy explorer console.',
};

export default function DeveloperPage() {
    return <DeveloperPortal />;
}
