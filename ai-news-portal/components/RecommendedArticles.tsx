"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Sparkles, ExternalLink, Loader2 } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface RecommendedArticle {
    id: number;
    title: string;
    summary: string;
    category: string | null;
    image_url: string | null;
    timestamp: string | null;
    reason: string;
}

export default function RecommendedArticles() {
    const [articles, setArticles] = useState<RecommendedArticle[]>([]);
    const [loading, setLoading] = useState(true);

    const fetchRecommendations = async () => {
        try {
            const token = localStorage.getItem("access_token");
            if (!token) {
                setLoading(false);
                return;
            }

            const response = await fetch(`${API_URL}/api/recommendations/for-you?limit=3`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (response.ok) {
                const data = await response.json();
                setArticles(data);
            }
        } catch (error) {
            console.error("Failed to fetch recommendations:", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchRecommendations();
    }, []);

    if (loading) {
        return (
            <div className="flex items-center justify-center py-8">
                <Loader2 className="w-6 h-6 text-amber-400 animate-spin" />
            </div>
        );
    }

    if (articles.length === 0) {
        return null; // Don't show section if no recommendations
    }

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
            <h3 className="text-lg font-bold text-white mb-4 flex items-center">
                <Sparkles className="w-5 h-5 mr-2 text-amber-400" />
                This might also interest you
            </h3>
            <div className="space-y-3">
                {articles.map((article) => (
                    <Link
                        key={article.id}
                        href={`/articles/${article.id}`}
                        className="block p-4 rounded-lg border border-slate-800 bg-slate-900/30 hover:bg-slate-800/50 transition-all group"
                    >
                        <div className="flex items-start justify-between gap-3">
                            <div className="flex-1 min-w-0">
                                <h4 className="text-sm font-medium text-white group-hover:text-amber-400 transition-colors line-clamp-2">
                                    {article.title}
                                </h4>
                                <p className="text-xs text-slate-500 mt-1 line-clamp-2">
                                    {article.summary}
                                </p>
                                <div className="flex items-center gap-2 mt-2">
                                    {article.category && (
                                        <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-400">
                                            {article.category}
                                        </span>
                                    )}
                                    <span className="text-xs text-amber-500/70 italic">
                                        {article.reason}
                                    </span>
                                </div>
                            </div>
                            <ExternalLink className="w-4 h-4 text-slate-500 group-hover:text-amber-400 flex-shrink-0 transition-colors" />
                        </div>
                    </Link>
                ))}
            </div>
        </div>
    );
}
