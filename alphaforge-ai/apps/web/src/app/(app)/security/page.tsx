import React from 'react';
import SecurityConsole from '@/components/security/SecurityConsole';

export const metadata = {
    title: 'Security Control Plane & Identity Protection - AlphaForge AI',
    description: 'Triage threat center intrusion alerts, configure adaptive MFA policies, audit active devices, and rotate vault variables.',
};

export default function SecurityPage() {
    return <SecurityConsole />;
}
