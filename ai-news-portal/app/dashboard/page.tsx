"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/AuthContext";
import PersonalizedDashboard from "@/components/PersonalizedDashboard";
import { Loader2 } from "lucide-react";

export default function DashboardPage() {
    const { user, isLoading } = useAuth();
    const router = useRouter();

    useEffect(() => {
        // Redirect to login if not authenticated (after loading)
        if (!isLoading && !user) {
            router.push("/login");
        }
    }, [isLoading, user, router]);

    // Show loading spinner while checking auth
    if (isLoading) {
        return (
            <div className="flex min-h-[60vh] items-center justify-center">
                <Loader2 className="h-10 w-10 animate-spin text-primary" />
            </div>
        );
    }

    // Not logged in - will redirect
    if (!user) {
        return null;
    }

    return <PersonalizedDashboard />;
}
