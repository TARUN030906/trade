'use client';

import React from 'react';
import { OrderTicket } from '../../../components/oms/OrderTicket';
import { OMSAdminDashboard } from '../../../components/oms/OMSAdminDashboard';

export default function OMSPage() {
    return (
        <div className="container mx-auto p-6 space-y-6">
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 items-start">
                <div className="space-y-6">
                    <OrderTicket />
                </div>
                <div className="xl:col-span-2">
                    <OMSAdminDashboard />
                </div>
            </div>
        </div>
    );
}
