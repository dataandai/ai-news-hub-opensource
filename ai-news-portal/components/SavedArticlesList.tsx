"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Bookmark, ExternalLink, Trash2, Loader2 } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface SavedArticle {
    id: number;
    article_id: number;
    title: string;
    category: string | null;
    saved_at: string;
}

export default function SavedArticlesList() {
    const [articles, setArticles] = useState<SavedArticle[]>([]);
    const [loading, setLoading] = useState(true);
    const [removing, setRemoving] = useState<number | null>(null);

    const fetchSavedArticles = async () => {
        try {
            const token = localStorage.getItem("access_token");
            if (!token) return;

            const response = await fetch(`${API_URL}/api/tracking/saved`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (response.ok) {
                const data = await response.json();
                setArticles(data);
            }
        } catch (error) {
            console.error("Failed to fetch saved articles:", error);
        } finally {
            setLoading(false);
        }
    };

    const handleRemove = async (articleId: number) => {
        try {
            setRemoving(articleId);
            const token = localStorage.getItem("access_token");
            if (!token) return;

            const response = await fetch(`${API_URL}/api/tracking/save/${articleId}`, {
                method: "DELETE",
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (response.ok) {
                setArticles(articles.filter(a => a.article_id !== articleId));
            }
        } catch (error) {
            console.error("Failed to remove article:", error);
        } finally {
            setRemoving(null);
        }
    };

    useEffect(() => {
        fetchSavedArticles();
    }, []);

    if (loading) {
        return (
            <div className="flex items-center justify-center py-8">
                <Loader2 className="w-6 h-6 text-purple-400 animate-spin" />
            </div>
        );
    }

    if (articles.length === 0) {
        return (
            <div className="text-center py-8 text-slate-500">
                <Bookmark className="w-8 h-8 mx-auto mb-2 opacity-50" />
                <p className="text-sm">No saved articles yet</p>
                <p className="text-xs mt-1">Bookmark articles to read them later</p>
            </div>
        );
    }

    return (
        <div className="space-y-2">
            {articles.slice(0, 5).map((article) => (
                <div
                    key={article.id}
                    className="flex items-center justify-between p-3 rounded-lg border border-slate-800 bg-slate-900/30 hover:bg-slate-900/50 transition-all group"
                >
                    <div className="flex-1 min-w-0">
                        <Link
                            href={`/articles/${article.article_id}`}
                            className="text-sm font-medium text-white hover:text-purple-400 transition-colors flex items-center gap-2 truncate"
                        >
                            <span className="truncate">{article.title}</span>
                            <ExternalLink className="w-3 h-3 flex-shrink-0 opacity-0 group-hover:opacity-100 transition-opacity" />
                        </Link>
                        {article.category && (
                            <span className="text-xs text-slate-500">{article.category}</span>
                        )}
                    </div>
                    <button
                        onClick={() => handleRemove(article.article_id)}
                        disabled={removing === article.article_id}
                        className="ml-2 p-1.5 rounded text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-all"
                        title="Remove from saved"
                    >
                        {removing === article.article_id ? (
                            <Loader2 className="w-4 h-4 animate-spin" />
                        ) : (
                            <Trash2 className="w-4 h-4" />
                        )}
                    </button>
                </div>
            ))}
            {articles.length > 5 && (
                <p className="text-xs text-center text-slate-500 pt-2">
                    +{articles.length - 5} more saved articles
                </p>
            )}
        </div>
    );
}
