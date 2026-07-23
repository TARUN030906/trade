export type NotificationCategory = 'alert' | 'trade' | 'news' | 'system' | 'ai';
export type NotificationPriority = 'low' | 'medium' | 'high' | 'critical';

export interface Notification {
    id: string;
    title: string;
    body: string;
    category: NotificationCategory;
    priority: NotificationPriority;
    read: boolean;
    pinned: boolean;
    timestamp: Date;
    action?: {
        label: string;
        href: string;
    };
    metadata?: Record<string, unknown>;
}
