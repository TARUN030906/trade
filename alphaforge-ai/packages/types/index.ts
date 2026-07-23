export interface TickData {
    symbol: string;
    price: number;
    volume: number;
    timestamp: number;
}

export interface Heartbeat {
    status: string;
    uptime_seconds: number;
    timestamp: number;
    checks: Record<string, string>;
}

export interface APIErrorResponse {
    success: boolean;
    error: {
        code: string;
        message: string;
        details?: any;
    };
    timestamp: number;
}

export interface UserSession {
    userId: string;
    email: string;
    roles: string[];
    isActive: boolean;
}
