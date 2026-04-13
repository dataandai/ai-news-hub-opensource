"use client";

import { useAuth } from "@/lib/AuthContext";
import { User } from "@/lib/api";
import { useEffect, useState } from "react";
import { Loader2, TrendingUp, BookOpen, Bookmark, Zap, Settings, Shield, Crown, Sparkles, LogOut, HelpCircle } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";
import SubscriberCategoryPicker from "./SubscriberCategoryPicker";
import AgentRequestPanel from "./AgentRequestPanel";
import GeneratedContentList from "./GeneratedContentList";
import SavedArticlesList from "./SavedArticlesList";
import RecommendedArticles from "./RecommendedArticles";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface TierInfo {
    tier: string;
    tier_name: string;
    custom_categories: string[];
    agent_request: {
        status: string | null;
        topic: string | null;
        submitted_at: string | null;
        can_submit: boolean;
    };
}

export default function PersonalizedDashboard() {
    const { user, isLoading } = useAuth();
    const [dailyTopics, setDailyTopics] = useState<string[]>([]);
    const [tierInfo, setTierInfo] = useState<TierInfo | null>(null);
    const [tierLoading, setTierLoading] = useState(true);
    const [stats, setStats] = useState({
        readToday: 0,
        savedCount: 0,
        streak: 0
    });

    useEffect(() => {
        if (user) {
            fetchTierInfo(user.email);
            fetchTrackingStats();
        }
    }, [user]);

    const fetchTrackingStats = async () => {
        try {
            const token = localStorage.getItem("access_token");
            if (!token) return;

            const response = await fetch(`${API_URL}/api/tracking/stats`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (response.ok) {
                const data = await response.json();
                setStats({
                    readToday: data.articles_read_today || 0,
                    savedCount: data.saved_articles_count || 0,
                    streak: data.streak_days || 0
                });
            }
        } catch (err) {
            console.error("Failed to load tracking stats:", err);
        }
    };

    useEffect(() => {
        fetchTopics();
    }, []);

    const fetchTopics = () => {
        fetch(`${API_URL}/api/daily-topics`)
            .then(res => res.json())
            .then(data => {
                if (data.topics && Array.isArray(data.topics)) {
                    setDailyTopics(data.topics);
                }
            })
            .catch(err => console.error("Failed to load topics", err));
    };

    const fetchTierInfo = async (email: string) => {
        try {
            setTierLoading(true);
            const response = await fetch(`${API_URL}/api/newsletter/tier/${encodeURIComponent(email)}`);
            if (response.ok) {
                const data = await response.json();
                setTierInfo(data);
            }
        } catch (err) {
            console.error("Failed to load tier info:", err);
        } finally {
            setTierLoading(false);
        }
    };

    if (isLoading) {
        return (
            <div className="flex min-h-[50vh] items-center justify-center">
                <Loader2 className="h-8 w-8 animate-spin text-primary" />
            </div>
        );
    }

    if (!user) {
        return null;
    }

    const greeting = () => {
        const hour = new Date().getHours();
        if (hour < 12) return "Good morning";
        if (hour < 18) return "Good afternoon";
        return "Good evening";
    };

    const tier = tierInfo?.tier || user.tier || "free";
    const isPaid = tier === "custom" || tier === "premium";
    const isPremium = tier === "premium";

    const getTierBadge = () => {
        if (tier === "premium") {
            return (
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-gradient-to-r from-purple-500/20 to-pink-500/20 text-purple-400 border border-purple-500/30 uppercase tracking-wider flex items-center">
                    <Crown className="w-3 h-3 mr-1" /> Grand Master
                </span>
            );
        }
        if (tier === "custom") {
            return (
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30 uppercase tracking-wider flex items-center">
                    <Sparkles className="w-3 h-3 mr-1" /> Custom Builder
                </span>
            );
        }
        return (
            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-primary/20 text-primary border border-primary/30 uppercase tracking-wider">
                Free Plan
            </span>
        );
    };

    return (
        <div className="space-y-8 animate-in fade-in duration-500">
            {/* 1. Welcome Header */}
            <div className="rounded-2xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800 p-8 shadow-2xl">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                    <div>
                        <div className="flex items-center space-x-3 mb-2">
                            <h1 className="text-3xl font-bold text-white tracking-tight">
                                {greeting()}, <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary to-purple-400">{user.display_name || user.email.split('@')[0]}</span>
                            </h1>
                            {user.is_superuser && (
                                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-red-500/20 text-red-400 border border-red-500/30 uppercase tracking-wider flex items-center">
                                    <Shield className="w-3 h-3 mr-1" /> Admin
                                </span>
                            )}
                            {getTierBadge()}
                        </div>
                        <p className="text-slate-400">
                            Here is your personalized intelligence briefing for today.
                        </p>
                    </div>

                    <div className="flex items-center space-x-3">
                        <Link href="/newsletter/settings" className="p-2 rounded-full border border-slate-700 bg-slate-800 text-slate-400 hover:text-white hover:border-slate-600 transition-all" title="Settings">
                            <Settings className="w-5 h-5" />
                        </Link>
                        <button
                            onClick={() => {
                                localStorage.removeItem('access_token');
                                localStorage.removeItem('refresh_token');
                                window.location.href = '/login';
                            }}
                            className="flex items-center gap-2 px-4 py-2 rounded-full border border-red-500/30 bg-red-500/10 text-red-400 hover:bg-red-500/20 hover:text-red-300 transition-all"
                        >
                            <LogOut className="w-4 h-4" />
                            <span className="text-sm font-medium">Sign Out</span>
                        </button>
                    </div>
                </div>
            </div>

            {/* 2. Quick Stats Row */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                    <div className="flex items-center justify-between mb-4">
                        <div className="p-2 rounded-lg bg-blue-500/10">
                            <BookOpen className="w-6 h-6 text-blue-400" />
                        </div>
                        <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">Today's Reading</span>
                    </div>
                    <div className="flex items-baseline space-x-2">
                        <span className="text-3xl font-bold text-white">{stats.readToday}</span>
                        <span className="text-sm text-slate-500">articles</span>
                    </div>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                    <div className="flex items-center justify-between mb-4">
                        <div className="p-2 rounded-lg bg-purple-500/10">
                            <Bookmark className="w-6 h-6 text-purple-400" />
                        </div>
                        <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">Saved</span>
                    </div>
                    <div className="flex items-baseline space-x-2">
                        <span className="text-3xl font-bold text-white">{stats.savedCount}</span>
                        <span className="text-sm text-slate-500">for later</span>
                    </div>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                    <div className="flex items-center justify-between mb-4">
                        <div className="p-2 rounded-lg bg-yellow-500/10">
                            <Zap className="w-6 h-6 text-yellow-400" />
                        </div>
                        <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">Streak</span>
                    </div>
                    <div className="flex items-baseline space-x-2">
                        <span className="text-3xl font-bold text-white">{stats.streak}</span>
                        <span className="text-sm text-slate-500">days active</span>
                    </div>
                </div>
            </div>

            {/* Saved Articles Section */}
            {stats.savedCount > 0 && (
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                    <h3 className="text-lg font-bold text-white mb-4 flex items-center">
                        <Bookmark className="w-5 h-5 mr-2 text-purple-400" />
                        Your Saved Articles
                    </h3>
                    <SavedArticlesList />
                </div>
            )}

            {/* Recommendations Section - for paid users */}
            {isPaid && (
                <RecommendedArticles />
            )}

            {/* 3. Paid Subscriber Sections */}
            {isPaid && !tierLoading && (
                <div className="space-y-6">
                    {/* How To Use Guide */}
                    <details className="rounded-xl border border-slate-800 bg-slate-900/50 overflow-hidden group">
                        <summary className="p-5 cursor-pointer flex items-center justify-between hover:bg-slate-900/80 transition-colors">
                            <div className="flex items-center gap-3">
                                <div className="p-2 rounded-lg bg-blue-500/20">
                                    <HelpCircle className="w-5 h-5 text-blue-400" />
                                </div>
                                <div>
                                    <h3 className="font-bold text-white">How To Use Your {tier === "premium" ? "Grand Master" : "Custom Builder"} Features</h3>
                                    <p className="text-xs text-slate-400">Click to expand the guide</p>
                                </div>
                            </div>
                            <span className="text-slate-500 group-open:rotate-180 transition-transform">▼</span>
                        </summary>
                        <div className="p-5 pt-0 space-y-4 text-sm text-slate-300 border-t border-slate-800">
                            <div className="grid md:grid-cols-2 gap-4 mt-4">
                                <div className="p-4 rounded-lg bg-slate-800/50">
                                    <h4 className="font-bold text-amber-400 mb-2">📁 1. Select Your Categories</h4>
                                    <p className="text-slate-400">Choose the topics you're interested in. You'll receive personalized weekly summaries for these categories in your inbox.</p>
                                </div>
                                <div className="p-4 rounded-lg bg-slate-800/50">
                                    <h4 className="font-bold text-amber-400 mb-2">✨ 2. Submit AI Research Request</h4>
                                    <p className="text-slate-400">Enter a topic and custom prompt. Our AI agent will research and write a personalized article for you. (1 request/month)</p>
                                </div>
                                <div className="p-4 rounded-lg bg-slate-800/50">
                                    <h4 className="font-bold text-amber-400 mb-2">📄 3. View Generated Content</h4>
                                    <p className="text-slate-400">Your AI-generated articles appear below. Click to read, view the Knowledge Graph, or download PDF{tier === "premium" && " (Premium)"}.
                                    </p>
                                </div>
                                <div className="p-4 rounded-lg bg-slate-800/50">
                                    <h4 className="font-bold text-amber-400 mb-2">📧 4. Receive in Newsletter</h4>
                                    <p className="text-slate-400">Your personalized content is also sent to your email as part of your weekly newsletter.</p>
                                </div>
                            </div>
                            {tier === "premium" && (
                                <div className="p-4 rounded-lg bg-purple-500/10 border border-purple-500/20">
                                    <h4 className="font-bold text-purple-400 mb-2">👑 Premium Features</h4>
                                    <ul className="text-slate-400 space-y-1">
                                        <li>• Download articles as PDF</li>
                                        <li>• View full AI research backlog</li>
                                        <li>• Priority processing</li>
                                    </ul>
                                </div>
                            )}
                        </div>
                    </details>

                    {/* Category Picker */}
                    <SubscriberCategoryPicker
                        email={user.email}
                        initialCategories={tierInfo?.custom_categories || []}
                    />

                    {/* Agent Request Panel */}
                    <AgentRequestPanel
                        email={user.email}
                        requestStatus={tierInfo?.agent_request || { status: null, topic: null, submitted_at: null, can_submit: true }}
                        isPremium={isPremium}
                        onSubmit={() => fetchTierInfo(user.email)}
                    />

                    {/* Generated Content */}
                    <div>
                        <h2 className="text-xl font-bold text-white mb-4 flex items-center">
                            <Sparkles className="w-5 h-5 mr-2 text-amber-400" />
                            Your Generated Content
                        </h2>
                        <GeneratedContentList
                            email={user.email}
                            isPremium={isPaid}
                        />
                    </div>
                </div>
            )}


            {/* 4. Daily Topics / Agenda - hidden for premium users */}
            {!isPremium && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                    <div className="lg:col-span-2 space-y-6">
                        <div className="flex items-center justify-between">
                            <h2 className="text-xl font-bold text-white flex items-center">
                                <TrendingUp className="w-5 h-5 mr-2 text-primary" />
                                Editor's Agenda
                            </h2>
                        </div>

                        {dailyTopics.length > 0 ? (
                            <div className="grid gap-4 sm:grid-cols-2">
                                {dailyTopics.map((topic, i) => (
                                    <div key={i} className="flex items-start space-x-3 p-4 rounded-xl border border-slate-800 bg-slate-900/30 hover:bg-slate-900/50 transition-colors">
                                        <div className="mt-1.5 w-1.5 h-1.5 rounded-full bg-primary flex-shrink-0 animate-pulse" />
                                        <span className="text-sm text-slate-300 font-medium leading-relaxed">{topic}</span>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="p-8 rounded-xl border border-slate-800 bg-slate-900/20 text-center">
                                <Loader2 className="w-6 h-6 text-slate-600 animate-spin mx-auto mb-3" />
                                <p className="text-sm text-slate-500">Connecting to newsroom...</p>
                            </div>
                        )}
                    </div>

                    {/* Sidebar / Upgrade CTA */}
                    <div className="space-y-6">
                        {tier === "premium" ? (
                            // Premium (Grand Master) - Show status only
                            <div className="rounded-xl border border-purple-500/30 bg-gradient-to-b from-purple-900/20 to-slate-950 p-6">
                                <h3 className="font-bold text-white mb-2 flex items-center">
                                    <Crown className="w-4 h-4 mr-2 text-purple-400" />
                                    Grand Master
                                </h3>
                                <p className="text-sm text-slate-400 mb-4">
                                    You have full access to all premium features.
                                </p>
                                <Link
                                    href="/newsletter/settings"
                                    className="block w-full py-2 rounded-lg bg-slate-800 text-center text-sm font-medium text-white hover:bg-slate-700 transition-colors"
                                >
                                    Manage Settings
                                </Link>
                            </div>
                        ) : tier === "custom" ? (
                            // Custom Builder - Show upgrade to Premium option
                            <div className="rounded-xl border border-purple-500/30 bg-gradient-to-b from-purple-900/20 to-slate-950 p-6">
                                <h3 className="font-bold text-white mb-2 flex items-center">
                                    <Crown className="w-4 h-4 mr-2 text-purple-400" />
                                    Upgrade to Premium
                                </h3>
                                <p className="text-sm text-slate-400 mb-4">
                                    Get PDF downloads, full research backlogs, and priority access.
                                </p>
                                <Link
                                    href="/pricing"
                                    className="block w-full py-2 rounded-lg bg-gradient-to-r from-purple-500 to-pink-500 text-center text-sm font-medium text-white hover:opacity-90 transition-opacity"
                                >
                                    Upgrade Now
                                </Link>
                            </div>
                        ) : (
                            // Free tier - Show View Plans
                            <div className="rounded-xl border border-slate-800 bg-gradient-to-b from-slate-900 to-slate-950 p-6">
                                <h3 className="font-bold text-white mb-2 flex items-center">
                                    <Sparkles className="w-4 h-4 mr-2 text-amber-400" />
                                    Unlock More
                                </h3>
                                <p className="text-sm text-slate-400 mb-4">
                                    Get personalized category summaries, custom AI research, and more.
                                </p>
                                <Link
                                    href="/pricing"
                                    className="block w-full py-2 rounded-lg bg-gradient-to-r from-amber-500 to-orange-500 text-center text-sm font-medium text-white hover:opacity-90 transition-opacity"
                                >
                                    View Plans
                                </Link>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
