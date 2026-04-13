"use client";

import { useState, useRef, useEffect } from "react";
import { Bell, Clock, ArrowRight } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";

interface Article {
    id: number;
    title: string;
    category: string;
    timestamp: string;
    source: string;
}

const categoryColors: Record<string, string> = {
    Business: "bg-purple-400",
    Science: "bg-cyan-400",
    Coding: "bg-green-400",
    Research: "bg-blue-400",
    "China AI": "bg-red-400",
    Editorial: "bg-yellow-400",
    "Editorial Synthesis": "bg-amber-400",
    Insights: "bg-orange-400",
    "Medical Science": "bg-rose-400",
};

export function NotificationDropdown() {
    const [isOpen, setIsOpen] = useState(false);
    const [articles, setArticles] = useState<Article[]>([]);
    const [loading, setLoading] = useState(false);
    const dropdownRef = useRef<HTMLDivElement>(null);

    // Fetch latest articles when dropdown opens
    useEffect(() => {
        if (isOpen && articles.length === 0) {
            setLoading(true);
            // Nginx proxies /articles directly to backend
            fetch(`/articles?limit=5`)
                .then(res => res.json())
                .then(data => {
                    setArticles(Array.isArray(data) ? data.slice(0, 5) : []);
                    setLoading(false);
                })
                .catch(err => {
                    console.error("Failed to fetch articles:", err);
                    setLoading(false);
                });
        }
    }, [isOpen, articles.length]);

    // Close when clicking outside
    useEffect(() => {
        const handleClickOutside = (e: MouseEvent) => {
            if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
                setIsOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    return (
        <div ref={dropdownRef} className="relative">
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="relative rounded-full p-2 text-slate-400 hover:bg-slate-800 hover:text-white transition-colors"
            >
                <Bell className="h-5 w-5" />
                {articles.length > 0 && (
                    <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-primary animate-pulse"></span>
                )}
                {articles.length === 0 && (
                    <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-primary"></span>
                )}
            </button>

            {isOpen && (
                <div className="absolute right-0 top-full mt-2 w-80 sm:w-96 rounded-xl border border-slate-700 bg-slate-900 backdrop-blur-xl shadow-2xl shadow-black/50 overflow-hidden z-50">
                    {/* Header */}
                    <div className="flex items-center justify-between px-4 py-3 border-b border-slate-800 bg-slate-950/50">
                        <h3 className="text-sm font-semibold text-white">Latest Articles</h3>
                        <span className="text-xs text-slate-500">{articles.length} new</span>
                    </div>

                    {/* Articles List */}
                    <div className="max-h-80 overflow-y-auto">
                        {loading ? (
                            <div className="flex items-center justify-center py-8">
                                <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent"></div>
                            </div>
                        ) : articles.length > 0 ? (
                            <div className="divide-y divide-slate-800">
                                {articles.map((article) => (
                                    <Link
                                        key={article.id}
                                        href={`/articles/${article.id}`}
                                        onClick={() => setIsOpen(false)}
                                        className="flex items-start gap-3 px-4 py-3 hover:bg-slate-800/50 transition-colors group"
                                    >
                                        {/* Category Dot */}
                                        <div className={cn(
                                            "mt-1.5 h-2 w-2 rounded-full flex-shrink-0",
                                            categoryColors[article.category] || "bg-slate-500"
                                        )} />

                                        <div className="flex-1 min-w-0">
                                            <p className="text-sm font-medium text-slate-200 line-clamp-2 group-hover:text-primary transition-colors">
                                                {article.title}
                                            </p>
                                            <div className="flex items-center gap-2 mt-1 text-xs text-slate-500">
                                                <span className="truncate">{article.category}</span>
                                                <span>•</span>
                                                <span className="flex items-center">
                                                    <Clock className="h-3 w-3 mr-1" />
                                                    {article.timestamp}
                                                </span>
                                            </div>
                                        </div>

                                        <ArrowRight className="h-4 w-4 text-slate-600 group-hover:text-primary transition-colors flex-shrink-0 mt-1" />
                                    </Link>
                                ))}
                            </div>
                        ) : (
                            <div className="flex flex-col items-center justify-center py-8 text-slate-500">
                                <Bell className="h-8 w-8 mb-2 text-slate-600" />
                                <span className="text-sm">No articles yet</span>
                            </div>
                        )}
                    </div>

                    {/* Footer */}
                    <div className="px-4 py-3 border-t border-slate-800 bg-slate-950/50">
                        <Link
                            href="/archive"
                            onClick={() => setIsOpen(false)}
                            className="flex items-center justify-center text-sm text-primary hover:text-primary/80 transition-colors"
                        >
                            View all articles
                            <ArrowRight className="h-4 w-4 ml-1" />
                        </Link>
                    </div>
                </div>
            )}
        </div>
    );
}
