export interface Workspace {
    id: string;
    name: string;
    description?: string;
    icon?: string;
    createdAt: Date;
    updatedAt: Date;
    isPinned: boolean;
    isFavorite: boolean;
}

export interface WorkspacePreferences {
    defaultRoute: string;
    sidebarCollapsed: boolean;
    theme: 'dark' | 'light' | 'system';
    density: 'compact' | 'comfortable' | 'spacious';
}
