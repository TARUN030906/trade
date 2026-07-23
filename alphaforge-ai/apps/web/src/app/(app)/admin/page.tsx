import type { Metadata } from 'next';
import AdminLayout from '@/components/admin/AdminLayout';

export const metadata: Metadata = { title: 'Admin' };

export default function AdminPage() {
    return <AdminLayout />;
}
