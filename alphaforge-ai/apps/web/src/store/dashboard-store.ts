import { create } from 'zustand';
import { toast } from 'sonner';

interface DashboardState {
    data: any | null;
    isConnected: boolean;
    ws: WebSocket | null;

    // Actions
    connect: (userId: string) => void;
    disconnect: () => void;
    refresh: () => void;
    saveLayout: (userId: string, name: string, layoutGrid: any, widgets: any[]) => Promise<void>;
}

export const useDashboardStore = create<DashboardState>((set, get) => {
    return {
        data: null,
        isConnected: false,
        ws: null,

        connect: (userId) => {
            const currentWs = get().ws;
            if (currentWs) {
                if (currentWs.readyState === WebSocket.OPEN || currentWs.readyState === WebSocket.CONNECTING) {
                    return;
                }
            }

            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            // In dev environment, FastAPI runs on localhost:8000 or similar
            const host = window.location.hostname === 'localhost' ? 'localhost:8000' : window.location.host;
            const wsUrl = `${protocol}//${host}/api/dashboard/ws/${userId}`;

            logger_log(`Connecting to WebSocket: ${wsUrl}`);
            const socket = new WebSocket(wsUrl);

            socket.onopen = () => {
                set({ isConnected: true });
                logger_log('WebSocket connected successfully.');
            };

            socket.onmessage = (event) => {
                try {
                    const payload = JSON.parse(event.data);
                    if (payload && payload.data) {
                        set({ data: payload.data });
                    }
                } catch (e) {
                    logger_log('Error parsing WebSocket message content: ' + String(e));
                }
            };

            socket.onclose = () => {
                set({ isConnected: false, ws: null });
                logger_log('WebSocket disconnected.');
                // Reconnect attempt after delay
                setTimeout(() => {
                    const { ws } = get();
                    if (!ws) {
                        get().connect(userId);
                    }
                }, 3000);
            };

            socket.onerror = () => {
                set({ isConnected: false });
            };

            set({ ws: socket });
        },

        disconnect: () => {
            const socket = get().ws;
            if (socket) {
                socket.close();
            }
            set({ ws: null, isConnected: false, data: null });
        },

        refresh: () => {
            const socket = get().ws;
            if (socket && socket.readyState === WebSocket.OPEN) {
                socket.send('refresh');
            }
        },

        saveLayout: async (userId, name, layoutGrid, widgets) => {
            try {
                // Save layout configuration to the REST API endpoint
                const res = await fetch(`http://localhost:8000/api/dashboard/layout`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        user_id: userId,
                        name,
                        layout_grid: layoutGrid,
                        widgets,
                    }),
                });
                if (res.ok) {
                    toast.success('Dashboard configuration saved successfully.');
                    get().refresh();
                } else {
                    toast.error('Failed to save dashboard configuration.');
                }
            } catch (e) {
                toast.error('Failed to contact backend API.');
            }
        }
    };
});

function logger_log(msg: string) {
    if (typeof window !== 'undefined') {
        console.log(`[DashboardWebSocket] ${msg}`);
    }
}
