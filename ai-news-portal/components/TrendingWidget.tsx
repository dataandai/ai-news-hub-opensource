"use client";

import { useState, useEffect } from "react";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface TrendingTopic {
    tag: string;
    mentions: number;
    change: number;
}

export function TrendingWidget() {
    const [trending, setTrending] = useState<TrendingTopic[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchTrending = async () => {
            try {
                const res = await fetch(`${API_URL}/api/trending?limit=5`);
                const data = await res.json();
                setTrending(data.topics || []);
                setLoading(false);
            } catch (error) {
                console.error('Failed to fetch trending topics:', error);
            }
        };

        // Initial fetch
        fetchTrending();

        // Refresh every 60 seconds
        const interval = setInterval(fetchTrending, 60000);
        return () => clearInterval(interval);
    }, []);

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent mx-auto"></div>
            </div>
        );
    }

    if (trending.length === 0) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                <h2 className="mb-4 flex items-center text-lg font-bold text-white">
                    🔥 Also Trending
                </h2>
                <p className="text-sm text-slate-400 text-center py-4">
                    No trending topics yet
                </p>
            </div>
        );
    }

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
            <h2 className="mb-4 flex items-center text-lg font-bold text-white">
                🔥 Also Trending
            </h2>
            <div className="space-y-4">
                {trending.map((topic) => (
                    <div key={topic.tag} className="border-b border-slate-800 pb-3 last:border-0">
                        <div className="flex items-center justify-between mb-1">
                            <span className="font-medium text-primary">#{topic.tag}</span>
                            <span className="flex items-center text-xs text-slate-400">
                                {topic.change > 0 && (
                                    <>
                                        <TrendingUp className="h-3 w-3 mr-1 text-green-400" />
                                        <span className="text-green-400">+{topic.change}%</span>
                                    </>
                                )}
                                {topic.change < 0 && (
                                    <>
                                        <TrendingDown className="h-3 w-3 mr-1 text-red-400" />
                                        <span className="text-red-400">{topic.change}%</span>
                                    </>
                                )}
                                {topic.change === 0 && (
                                    <>
                                        <Minus className="h-3 w-3 mr-1 text-slate-400" />
                                        <span>Stable</span>
                                    </>
                                )}
                            </span>
                        </div>
                        <p className="text-sm text-slate-400">
                            {topic.mentions.toLocaleString()} mentions today
                        </p>
                    </div>
                ))}
            </div>
        </div>
    );
}
