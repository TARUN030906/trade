import type { NavGroup } from '../types/navigation';

export const NAV_GROUPS: NavGroup[] = [
    {
        id: 'core',
        label: 'Core',
        items: [
            { id: 'dashboard', label: 'Dashboard', href: '/dashboard', icon: 'LayoutDashboard' },
            { id: 'market', label: 'Market', href: '/market', icon: 'TrendingUp' },
            { id: 'charts', label: 'Charts', href: '/charts', icon: 'BarChart2' },
        ],
    },
    {
        id: 'analysis',
        label: 'Analysis',
        items: [
            { id: 'watchlists', label: 'Watchlists', href: '/watchlists', icon: 'Eye' },
            { id: 'screeners', label: 'Screeners', href: '/screeners', icon: 'Filter' },
            { id: 'option-chain', label: 'Option Chain', href: '/option-chain', icon: 'GitBranch' },
            { id: 'performance-analytics', label: 'Performance Analytics', href: '/analytics', icon: 'TrendingUp', isNew: true },
            { id: 'global-intelligence', label: 'Global Intelligence', href: '/global-intelligence', icon: 'Globe', isNew: true },
        ],
    },
    {
        id: 'trading',
        label: 'Trading',
        items: [
            { id: 'portfolio', label: 'Portfolio', href: '/portfolio', icon: 'Briefcase' },
            { id: 'paper-trading', label: 'Paper Trading', href: '/paper-trading', icon: 'BookOpen' },
            { id: 'strategies', label: 'Strategies', href: '/strategies', icon: 'Cpu' },
            { id: 'live-trading', label: 'Live Trading Cockpit', href: '/trading', icon: 'Activity', isNew: true },
        ],
    },
    {
        id: 'research',
        label: 'Research',
        items: [
            { id: 'backtesting', label: 'Backtesting', href: '/backtesting', icon: 'FlaskConical' },
            { id: 'analytics', label: 'Analytics', href: '/analytics', icon: 'PieChart' },
            { id: 'news', label: 'News', href: '/news', icon: 'Newspaper' },
        ],
    },
    {
        id: 'ai',
        label: 'Intelligence',
        items: [
            { id: 'ai-assistant', label: 'AI Assistant', href: '/ai-assistant', icon: 'Bot' },
            { id: 'agent-workspace', label: 'Agent Workspace', href: '/agents', icon: 'Cpu', isNew: true },
            { id: 'reports', label: 'Reports', href: '/reports', icon: 'FileText' },
        ],
    },
    {
        id: 'management',
        label: 'Management',
        items: [
            { id: 'alerts', label: 'Alerts', href: '/alerts', icon: 'Bell', badge: 3, badgeVariant: 'danger' },
            { id: 'settings', label: 'Settings', href: '/settings', icon: 'Settings' },
            { id: 'admin', label: 'Admin', href: '/admin', icon: 'Shield', requiredRole: 'admin' },
            { id: 'billing', label: 'Billing', href: '/billing', icon: 'CreditCard' },
            { id: 'developer', label: 'Developer Portal', href: '/developer', icon: 'Terminal' },
            { id: 'security', label: 'Security Console', href: '/security', icon: 'Lock' },
            { id: 'observability', label: 'Operations Console', href: '/observability', icon: 'Activity' },
            { id: 'disaster', label: 'Disaster Recovery', href: '/disaster', icon: 'Globe' },
            { id: 'devops', label: 'DevOps Control Room', href: '/devops', icon: 'Cpu', isNew: true },
            { id: 'performance', label: 'Performance Tuning', href: '/performance', icon: 'Gauge', isNew: true },
        ],
    },
];

export const NAV_ITEMS_FLAT = NAV_GROUPS.flatMap((g) => g.items);
