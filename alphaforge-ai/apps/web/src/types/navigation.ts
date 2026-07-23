export type UserRole = 'admin' | 'user' | 'viewer';

export interface NavItem {
    id: string;
    label: string;
    href: string;
    icon: string;
    badge?: string | number;
    badgeVariant?: 'default' | 'success' | 'warning' | 'danger';
    requiredRole?: UserRole;
    children?: NavItem[];
    isNew?: boolean;
    isPinned?: boolean;
}

export interface NavGroup {
    id: string;
    label: string;
    items: NavItem[];
}

export interface BreadcrumbItem {
    label: string;
    href?: string;
}
