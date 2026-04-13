"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import {
    Mail, Settings, Crown, ArrowLeft,
    Loader2, AlertCircle, LogIn
} from "lucide-react";
import { motion } from "framer-motion";
import NewsletterSettingsPanel from "@/components/NewsletterSettingsPanel";
import BacklogViewer from "@/components/BacklogViewer";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function NewsletterSettingsPage() {
    const router = useRouter();
    const [email, setEmail] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<"settings" | "backlogs">("settings");
    const [isPremium, setIsPremium] = useState(false);

    useEffect(() => {
        // Check if user is logged in using access_token
        const token = localStorage.getItem("access_token");

        if (token) {
            try {
                // Decode JWT to get email
                const payload = JSON.parse(atob(token.split('.')[1]));
                const userEmail = payload.email || payload.sub;
                if (userEmail) {
                    setEmail(userEmail);
                    checkTier(userEmail);
                }
            } catch (e) {
                console.error("Failed to decode token:", e);
            }
        }
        setLoading(false);
    }, []);

    const checkTier = async (userEmail: string) => {
        try {
            const response = await fetch(`${API_URL}/api/newsletter/tier/${encodeURIComponent(userEmail)}`);
            if (response.ok) {
                const data = await response.json();
                setIsPremium(data.tier === "premium");
            }
        } catch (err) {
            console.error("Failed to check tier:", err);
        }
    };

    const handleUpgrade = () => {
        router.push("/pricing");
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-900 flex items-center justify-center">
                <Loader2 className="w-8 h-8 animate-spin text-purple-400" />
            </div>
        );
    }

    if (!email) {
        return (
            <div className="min-h-screen bg-gray-900 flex items-center justify-center p-4">
                <div className="max-w-md w-full text-center">
                    <Mail className="w-16 h-16 text-purple-400 mx-auto mb-4" />
                    <h1 className="text-2xl font-bold text-white mb-2">
                        Newsletter Settings
                    </h1>
                    <p className="text-gray-400 mb-6">
                        Please log in to manage your newsletter preferences
                    </p>
                    <button
                        onClick={() => router.push("/login")}
                        className="px-6 py-3 bg-purple-600 hover:bg-purple-700 rounded-lg text-white font-medium transition-colors flex items-center gap-2 mx-auto"
                    >
                        <LogIn className="w-5 h-5" />
                        Sign In
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-900">
            {/* Header */}
            <div className="bg-gray-800/50 border-b border-gray-700">
                <div className="max-w-4xl mx-auto px-4 py-6">
                    <button
                        onClick={() => router.back()}
                        className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors mb-4"
                    >
                        <ArrowLeft className="w-4 h-4" />
                        Back
                    </button>

                    <div className="flex items-center gap-4">
                        <div className="p-3 bg-purple-900/30 rounded-xl">
                            <Mail className="w-8 h-8 text-purple-400" />
                        </div>
                        <div>
                            <h1 className="text-2xl font-bold text-white">Newsletter Settings</h1>
                            <p className="text-gray-400">{email}</p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Tabs (only show backlogs tab for premium) */}
            {isPremium && (
                <div className="max-w-4xl mx-auto px-4 pt-6">
                    <div className="flex gap-2 p-1 bg-gray-800 rounded-lg w-fit">
                        <button
                            onClick={() => setActiveTab("settings")}
                            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2 ${activeTab === "settings"
                                ? "bg-purple-600 text-white"
                                : "text-gray-400 hover:text-white"
                                }`}
                        >
                            <Settings className="w-4 h-4" />
                            Settings
                        </button>
                        <button
                            onClick={() => setActiveTab("backlogs")}
                            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2 ${activeTab === "backlogs"
                                ? "bg-purple-600 text-white"
                                : "text-gray-400 hover:text-white"
                                }`}
                        >
                            <Crown className="w-4 h-4" />
                            Research Backlogs
                        </button>
                    </div>
                </div>
            )}

            {/* Content */}
            <div className="max-w-4xl mx-auto px-4 py-8">
                <motion.div
                    key={activeTab}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.2 }}
                >
                    {activeTab === "settings" ? (
                        <NewsletterSettingsPanel email={email} onUpgrade={handleUpgrade} />
                    ) : (
                        <BacklogViewer email={email} />
                    )}
                </motion.div>
            </div>
        </div>
    );
}
