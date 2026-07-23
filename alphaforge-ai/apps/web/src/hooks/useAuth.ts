import { useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useAuthStore } from "../store/auth-store";

export const useAuth = () => {
    const { user, isAuthenticated, isLoading, activeWorkspaceId, checkAuth, logout, setUser, setActiveWorkspaceId } = useAuthStore();

    return {
        user,
        isAuthenticated,
        isLoading,
        activeWorkspaceId,
        checkAuth,
        logout,
        setUser,
        setActiveWorkspaceId,
    };
};

/**
 * Route protection guard hook.
 * Redirects to login screen if the user is not authenticated.
 */
export const useRequireAuth = (redirectTo = "/login") => {
    const { isAuthenticated, isLoading, checkAuth } = useAuthStore();
    const router = useRouter();
    const pathname = usePathname();

    useEffect(() => {
        // Initial mount session verification
        checkAuth();
    }, [checkAuth]);

    useEffect(() => {
        if (!isLoading && !isAuthenticated) {
            // Store checkout redirect state if needed
            const searchParams = new URLSearchParams();
            if (pathname && pathname !== "/" && pathname !== "/dashboard") {
                searchParams.set("redirect", pathname);
            }
            const query = searchParams.toString();
            router.push(query ? `${redirectTo}?${query}` : redirectTo);
        }
    }, [isLoading, isAuthenticated, router, redirectTo, pathname]);

    return { isAuthenticated, isLoading };
};
