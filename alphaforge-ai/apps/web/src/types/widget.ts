export type WidgetType =
    | 'market-overview'
    | 'watchlist'
    | 'news'
    | 'alerts'
    | 'portfolio-summary'
    | 'ai-insights'
    | 'risk-summary'
    | 'recent-activity'
    | 'performance-summary'
    | 'calendar';

export interface WidgetLayout {
    i: string;      // widget instance id
    x: number;
    y: number;
    w: number;
    h: number;
    minW?: number;
    minH?: number;
    maxW?: number;
    maxH?: number;
    static?: boolean;
}

export interface WidgetConfig {
    id: string;           // instance id
    type: WidgetType;
    title: string;
    collapsed: boolean;
    settings?: Record<string, unknown>;
}

export interface WidgetDefinition {
    type: WidgetType;
    label: string;
    description: string;
    icon: string;
    defaultW: number;
    defaultH: number;
    minW: number;
    minH: number;
}
