"use client";

import { useState, useEffect } from "react";
import { Archive, Search, ToggleLeft, ToggleRight } from "lucide-react";
import Link from "next/link";

interface ArchiveArticle {
    id: number;
    title: string;
    author: string;
    lead: string;
    keywords: string;
    category: string;
    timestamp: string;
}

export default function ArchivePage() {
    const [articles, setArticles] = useState<ArchiveArticle[]>([]);
    const [loading, setLoading] = useState(false);
    const [query, setQuery] = useState("");
    const [searchType, setSearchType] = useState<"text" | "vector">("text");

    const searchArchive = async () => {
        setLoading(true);
        try {
            let url: string;
            if (query.trim()) {
                // Use search endpoint when query is provided
                url = `/api/search?q=${encodeURIComponent(query)}&limit=20`;
            } else {
                // Use archive endpoint for listing all articles
                url = `/api/archive?limit=20`;
            }
            const response = await fetch(url);
            const data = await response.json();
            // Handle different response formats
            const articleList = data.results || data.articles || (Array.isArray(data) ? data : []);
            setArticles(articleList);
        } catch (error) {
            console.error("Failed to search archive:", error);
            setArticles([]);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        searchArchive(); // Load initial results
    }, []);

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        searchArchive();
    };

    return (
        <div className="space-y-8">
            <div className="flex items-center space-x-4 border-b border-slate-800 pb-6">
                <div className="rounded-lg bg-blue-500/10 p-3">
                    <Archive className="h-8 w-8 text-blue-400" />
                </div>
                <div>
                    <h1 className="text-3xl font-bold tracking-tight text-white">
                        Article <span className="text-blue-400">Archive</span>
                    </h1>
                    <p className="text-slate-400">
                        Search by keyword or text, switch simply to AI-based search.
                    </p>
                </div>
            </div>

            {/* Search Interface */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <form onSubmit={handleSearch} className="space-y-4">
                    <div className="flex flex-col space-y-4 md:flex-row md:space-y-0 md:space-x-4">
                        <div className="flex-1">
                            <input
                                type="text"
                                placeholder="Search articles..."
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                                className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 text-white placeholder-slate-500 focus:border-primary focus:outline-none"
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={loading}
                            className="flex items-center justify-center space-x-2 rounded-lg bg-primary px-6 py-3 font-medium text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-50"
                        >
                            <Search className="h-5 w-5" />
                            <span>{loading ? "Searching..." : "Search"}</span>
                        </button>
                    </div>

                    {/* Search Type Toggle */}
                    <div className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-800 p-4">
                        <div className="flex items-center space-x-3">
                            {searchType === "text" ? (
                                <ToggleLeft className="h-6 w-6 text-slate-400" />
                            ) : (
                                <ToggleRight className="h-6 w-6 text-primary" />
                            )}
                            <span className="text-white font-medium">Search Mode:</span>
                            <span className={searchType === "text" ? "text-white" : "text-slate-500"}>
                                Classic Text Search
                            </span>
                            <span className="text-slate-600">|</span>
                            <span className={searchType === "vector" ? "text-primary" : "text-slate-500"}>
                                AI Vector Search
                            </span>
                        </div>
                        <button
                            type="button"
                            onClick={() => setSearchType(searchType === "text" ? "vector" : "text")}
                            className="rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-sm text-slate-300 transition-colors hover:bg-slate-700"
                        >
                            Switch Mode
                        </button>
                    </div>
                </form>

                <div className="mt-4 text-sm text-slate-500">
                    {searchType === "text" && "🔍 Classic search looks for exact keyword matches in titles and content."}
                    {searchType === "vector" && "🤖 Vector search uses AI to find semantically similar articles powered by Qdrant."}
                </div>
            </div>

            {/* Results */}
            <div className="space-y-4">
                {loading || articles.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-12 text-slate-500">
                        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent mb-3"></div>
                        <span>Search by keyword or switch to AI-based search above</span>
                    </div>
                ) : (
                    <div>
                        <p className="mb-4 text-slate-400">{articles.length} articles found</p>
                        <div className="grid grid-cols-1 gap-4">
                            {articles.map((article) => (
                                <Link
                                    key={article.id}
                                    href={`/articles/${article.id}`}
                                    className="rounded-lg border border-slate-800 bg-slate-900/30 p-6 transition-all hover:border-primary/50 hover:bg-slate-900/50"
                                >
                                    <div className="mb-2 flex items-center justify-between">
                                        <span className="rounded-full bg-blue-500/10 px-3 py-1 text-xs font-medium text-blue-400">
                                            {article.category}
                                        </span>
                                        <span className="text-sm text-slate-500">{article.timestamp}</span>
                                    </div>
                                    <h3 className="mb-2 text-xl font-bold text-white">{article.title}</h3>
                                    <p className="mb-3 text-slate-400">{article.lead}</p>
                                    <div className="flex items-center text-sm text-slate-500">
                                        <span className="mr-3">By {article.author}</span>
                                        <span className="text-slate-700">•</span>
                                        <span className="ml-3">{article.keywords}</span>
                                    </div>
                                </Link>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
