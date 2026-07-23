import { create } from "zustand";
import { authClient } from "../lib/auth-client";

export interface User {
    id: string;
    username: string;
    email: string;
    display_name: string | null;
    avatar_url: string | null;
    is_active: boolean;
    email_verified: boolean;
    role: string | null;
}

interface AuthState {
    user: User | null;
    isAuthenticated: boolean;
    isLoading: boolean;
    activeWorkspaceId: string | null;
    setUser: (user: User | null) => void;
    setActiveWorkspaceId: (id: string | null) => void;
    checkAuth: () => Promise<void>;
    logout: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set, get) => {
    // Setup listener for refresh token expiration events dispatched from axios
    if (typeof window !== "undefined") {
        window.addEventListener("auth:session-expired", () => {
            set({ user: null, isAuthenticated: false, activeWorkspaceId: null });
        });
    }

    return {
        user: null,
        isAuthenticated: false,
        isLoading: true,
        activeWorkspaceId: null,

        setUser: (user) => {
            set({ user, isAuthenticated: !!user });
        },

        setActiveWorkspaceId: (id) => {
            set({ activeWorkspaceId: id });
        },

        checkAuth: async () => {
            set({ isLoading: true });
            try {
                const response = await authClient.get("/auth/me");
                const user = response.data;

                let activeWsId: string | null = null;
                try {
                    const wsResponse = await authClient.get("/workspaces/active-id");
                    activeWsId = wsResponse.data.active_id;
                } catch {
                    // Fallback if workspaces route not ready or fails
                }

                set({
                    user,
                    isAuthenticated: true,
                    activeWorkspaceId: activeWsId,
                    isLoading: false,
                });
            } catch (err) {
                set({
                    user: null,
                    isAuthenticated: false,
                    activeWorkspaceId: null,
                    isLoading: false,
                });
            }
        },

        logout: async () => {
            set({ isLoading: true });
            try {
                await authClient.post("/auth/logout");
            } catch (err) {
                // Safe to ignore, we still clear local state
            } finally {
                set({
                    user: null,
                    isAuthenticated: false,
                    activeWorkspaceId: null,
                    isLoading: false,
                });
            }
        },
    };
});
