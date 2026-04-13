"use client";

import { useSearchParams } from "next/navigation";
import { NewsCard } from "@/components/NewsCard";
import { Search, Frown, Filter, SlidersHorizontal } from "lucide-react";
import { searchArticles, ArchiveArticle } from "@/lib/api";
import { Suspense, useState, useEffect } from "react";

function SearchResults() {
    const searchParams = useSearchParams();
    const query = searchParams.get("q") || "";
    const [results, setResults] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [sortBy, setSortBy] = useState<'latest' | 'oldest' | 'relevance'>('relevance');
    const [filterCategory, setFilterCategory] = useState<string>('all');

    const categories = ['all', 'business', 'science', 'coding', 'editorial', 'research', 'insights'];

    useEffect(() => {
        async function fetchResults() {
            if (!query) return;
            setLoading(true);
            try {
                const data = await searchArticles(query);
                // Ensure we always have an array
                setResults(Array.isArray(data) ? data : []);
            } catch (error) {
                console.error('Search error:', error);
                setResults([]);
            }
            setLoading(false);
        }
        fetchResults();
    }, [query]);

    // Filter and sort results
    const filteredAndSortedResults = results
        .filter(article => filterCategory === 'all' || (article.category && article.category.toLowerCase() === filterCategory))
        .sort((a, b) => {
            try {
                if (sortBy === 'latest') {
                    const dateA = a.timestamp ? new Date(a.timestamp).getTime() : 0;
                    const dateB = b.timestamp ? new Date(b.timestamp).getTime() : 0;
                    return dateB - dateA;
                } else if (sortBy === 'oldest') {
                    const dateA = a.timestamp ? new Date(a.timestamp).getTime() : 0;
                    const dateB = b.timestamp ? new Date(b.timestamp).getTime() : 0;
                    return dateA - dateB;
                }
            } catch (e) {
                console.error('Sort error:', e);
            }
            return 0; // relevance (default order from API)
        });

    return (
        <div className="space-y-8">
            {/* Header */}
            <div className="flex items-center space-x-4 border-b border-slate-800 pb-6">
                <div className="rounded-lg bg-gradient-to-br from-primary/20 to-secondary/20 p-3 border border-primary/30">
                    <Search className="h-8 w-8 text-primary" />
                </div>
                <div className="flex-1">
                    <h1 className="text-3xl font-bold tracking-tight text-white">
                        Search Results
                    </h1>
                    <p className="text-slate-400">
                        {loading ? "Searching..." : `Found ${filteredAndSortedResults.length} results for `}
                        {!loading && <span className="text-primary font-bold">"{query}"</span>}
                    </p>
                </div>
            </div>

            {/* Filters and Sorting */}
            <div className="flex flex-col md:flex-row gap-4 items-start md:items-center justify-between 
                            bg-slate-900/50 border border-slate-800 rounded-lg p-4">
                {/* Category Filter */}
                <div className="flex items-center gap-3 flex-wrap">
                    <div className="flex items-center gap-2 text-sm text-slate-400">
                        <Filter className="h-4 w-4" />
                        <span className="font-medium">Filter by:</span>
                    </div>
                    {categories.map(cat => (
                        <button
                            key={cat}
                            onClick={() => setFilterCategory(cat)}
                            className={`px-3 py-1 rounded-full text-sm font-medium transition-all ${filterCategory === cat
                                ? 'bg-primary/20 text-primary border border-primary/30'
                                : 'bg-slate-800 text-slate-400 hover:text-white hover:bg-slate-700'
                                }`}
                        >
                            {cat === 'all' ? 'All Categories' : cat.charAt(0).toUpperCase() + cat.slice(1)}
                        </button>
                    ))}
                </div>

                {/* Sort Options */}
                <div className="flex items-center gap-3">
                    <div className="flex items-center gap-2 text-sm text-slate-400">
                        <SlidersHorizontal className="h-4 w-4" />
                        <span className="font-medium">Sort by:</span>
                    </div>
                    <select
                        value={sortBy}
                        onChange={(e) => setSortBy(e.target.value as any)}
                        className="bg-slate-800 text-white border border-slate-700 rounded-lg px-3 py-1.5 text-sm
                                   focus:border-primary focus:ring-1 focus:ring-primary focus:outline-none"
                    >
                        <option value="relevance">Relevance</option>
                        <option value="latest">Latest</option>
                        <option value="oldest">Oldest</option>
                    </select>
                </div>
            </div>

            {/* Results */}
            {loading ? (
                <div className="flex flex-col items-center justify-center py-20">
                    <div className="relative">
                        <div className="h-16 w-16 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
                        <Search className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 h-6 w-6 text-primary" />
                    </div>
                    <p className="mt-4 text-slate-400">Searching...</p>
                </div>
            ) : filteredAndSortedResults.length > 0 ? (
                <div>
                    <p className="text-sm text-slate-400 mb-4">
                        Showing top {Math.min(3, filteredAndSortedResults.length)} most relevant {filteredAndSortedResults.length > 3 ? `(of ${results.length} total)` : 'articles'}
                    </p>
                    <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
                        {filteredAndSortedResults.slice(0, 3).map((news) => (
                            <NewsCard
                                key={news.id}
                                id={news.id}
                                title={news.title}
                                summary={news.summary || news.lead || news.title}
                                category={news.category as any}
                                source={news.source || news.author}
                                timestamp={news.timestamp}
                                expertCount={0}
                                featured={false}
                                imageUrl={news.image_url}
                            />
                        ))}
                    </div>
                </div>
            ) : (
                <div className="flex flex-col items-center justify-center py-20 text-slate-500">
                    <div className="relative mb-6">
                        <div className="h-24 w-24 rounded-full bg-slate-900 border-2 border-slate-800 flex items-center justify-center">
                            <Frown className="h-12 w-12 opacity-50" />
                        </div>
                    </div>
                    <h2 className="text-2xl font-medium text-white mb-2">No Results Found</h2>
                    <p className="text-center max-w-md">
                        Try adjusting your search terms, removing filters, or check for typos.
                    </p>
                    <button
                        onClick={() => setFilterCategory('all')}
                        className="mt-6 px-4 py-2 bg-primary/10 hover:bg-primary/20 border border-primary/30 
                                   text-primary rounded-lg transition-colors"
                    >
                        Clear Filters
                    </button>
                </div>
            )}
        </div>
    );
}

export default function SearchPage() {
    return (
        <Suspense fallback={
            <div className="flex justify-center items-center py-20">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            </div>
        }>
            <SearchResults />
        </Suspense>
    );
}
