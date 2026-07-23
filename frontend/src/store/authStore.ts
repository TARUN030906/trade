import { create } from "zustand";

interface User {
    id: string;
    username: string;
    email: string;
}

interface AuthState {
    user: User | null;
    accessToken: string | null;
    setAuth: (user: User, accessToken: string) => void;
    clearAuth: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
    user: null,
    accessToken: null,
    setAuth: (user, accessToken) => {
        // If running in browser, store access token in localStorage
        if (typeof window !== "undefined") {
            localStorage.setItem("accessToken", accessToken);
        }
        set({ user, accessToken });
    },
    clearAuth: () => {
        if (typeof window !== "undefined") {
            localStorage.removeItem("accessToken");
        }
        set({ user: null, accessToken: null });
    },
}));
