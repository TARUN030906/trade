'use client';

import { useNotificationStore } from '../store/notification-store';

export function useNotifications() {
    const store = useNotificationStore();

    const filteredNotifications = store.notifications.filter((n) => {
        if (store.filter === 'unread') return !n.read;
        if (store.filter === 'pinned') return n.pinned;
        return true;
    });

    return {
        notifications: filteredNotifications,
        allNotifications: store.notifications,
        unreadCount: store.unreadCount,
        filter: store.filter,
        markAsRead: store.markAsRead,
        markAllAsRead: store.markAllAsRead,
        pinNotification: store.pinNotification,
        unpinNotification: store.unpinNotification,
        dismiss: store.dismissNotification,
        dismissAll: store.dismissAll,
        setFilter: store.setFilter,
    };
}
