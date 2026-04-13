"use client";

import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import { User, fetchUser, logoutUser } from "./api";
import { useRouter } from "next/navigation";

interface AuthContextType {
    user: User | null;
    isLoading: boolean;
    isLoggedIn: boolean;
    login: (token: string) => void;
    logout: () => void;
    refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<User | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [isMounted, setIsMounted] = useState(false);
    const router = useRouter();

    // Prevent hydration mismatch: only run auth logic after component mounts on client
    useEffect(() => {
        setIsMounted(true);
    }, []);

    useEffect(() => {
        if (!isMounted) return; // Don't run on server or before mount

        async function initAuth() {
            try {
                const token = typeof window !== 'undefined' ? localStorage.getItem("access_token") : null;
                if (!token) {
                    setIsLoading(false);
                    return;
                }

                await refreshUser();
            } catch (error) {
                console.error("Auth initialization failed:", error);
                setUser(null);
            } finally {
                setIsLoading(false);
            }
        }

        initAuth();
    }, [isMounted]);

    const refreshUser = async () => {
        try {
            const userData = await fetchUser();
            setUser(userData);
        } catch (error) {
            console.error("Failed to refresh user:", error);
            setUser(null);
            // Clear invalid token
            if (typeof window !== 'undefined') {
                localStorage.removeItem("access_token");
            }
        }
    };

    const login = async (token: string) => {
        if (typeof window !== 'undefined') {
            localStorage.setItem("access_token", token);
        }
        await refreshUser();
    };

    const logout = () => {
        logoutUser();
        setUser(null);
        if (typeof window !== 'undefined') {
            localStorage.removeItem("access_token");
        }
        router.push("/");
    };

    // Show nothing during SSR to prevent hydration mismatch
    // The loading state will be handled by individual pages
    if (!isMounted) {
        return (
            <AuthContext.Provider value={{
                user: null,
                isLoading: true,
                isLoggedIn: false,
                login: () => { },
                logout: () => { },
                refreshUser: async () => { }
            }}>
                {children}
            </AuthContext.Provider>
        );
    }

    return (
        <AuthContext.Provider value={{
            user,
            isLoading,
            isLoggedIn: !!user,
            login,
            logout,
            refreshUser
        }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
}
