"use client";

import { useState, useEffect } from "react";
import { NewsCard } from "@/components/NewsCard";
import { Globe2, MapPin, ExternalLink, Shield } from "lucide-react";
import { fetchArticles, Article } from "@/lib/api";

export default function ResearchNexusPage() {
    const [articles, setArticles] = useState<Article[]>([]);
    const [loading, setLoading] = useState(true);

    async function loadArticles() {
        setLoading(true);
        const data = await fetchArticles();
        setArticles(data);
        setLoading(false);
    }

    useEffect(() => {
        loadArticles();
    }, []);

    // Filter articles by source
    const northAmericaArticles = articles.filter(a =>
        a.category === "Research" ||
        a.category === "Science" ||
        a.source?.includes("North America") ||
        a.source?.includes("OpenAI") ||
        a.source?.includes("Anthropic") ||
        a.source?.includes("Meta") ||
        a.source?.includes("Stanford") ||
        a.source?.includes("MIT")
    ).slice(0, 6);

    const chinaArticles = articles.filter(a =>
        a.category === "China AI" ||
        a.source?.includes("China") ||
        a.source?.includes("Tencent") ||
        a.source?.includes("Alibaba") ||
        a.source?.includes("DeepSeek") ||
        a.source?.includes("Zhipu")
    ).slice(0, 6);

    if (loading) {
        return (
            <div className="flex min-h-screen items-center justify-center">
                <div className="h-12 w-12 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            </div>
        );
    }

    return (
        <div className="space-y-12 pb-20">
            {/* Hero Section */}
            <section className="relative overflow-hidden rounded-2xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-950 to-black p-8 md:p-12">
                <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10"></div>
                <div className="relative z-10">
                    <div className="flex items-center space-x-4 mb-4">
                        <Globe2 className="h-12 w-12 md:h-16 md:w-16 text-primary animate-pulse" />
                        <div>
                            <h1 className="heading-hero text-white mb-2">
                                Research Nexus
                            </h1>
                            <p className="text-lg md:text-xl text-slate-300">
                                Where East Meets West: Global AI Research Coverage
                            </p>
                        </div>
                    </div>
                    <p className="text-slate-400 text-sm md:text-base max-w-3xl mt-4">
                        Comprehensive coverage of AI breakthroughs from both hemispheres.
                        Track cutting-edge research from North American labs (OpenAI, Anthropic, Meta, MIT, Stanford)
                        and Chinese powerhouses (Tencent, Alibaba, DeepSeek, Tsinghua).
                        <span className="block mt-2 text-primary font-semibold">
                            <Shield className="inline h-4 w-4 mr-1" />
                            All sources verified with direct links to original publications.
                        </span>
                    </p>
                </div>
            </section>

            {/* Yin-Yang Grid Layout */}
            <div className="grid gap-8 lg:grid-cols-2">
                {/* WEST - North America */}
                <section className="space-y-6">
                    <div className="sticky top-20 z-10 backdrop-blur-md bg-slate-950/80 rounded-xl p-4 border border-blue-500/30">
                        <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-3">
                                <div className="h-10 w-10 rounded-full bg-blue-500/20 flex items-center justify-center">
                                    <span className="text-2xl">🇺🇸</span>
                                </div>
                                <div>
                                    <h2 className="heading-lg text-blue-400">North America</h2>
                                    <p className="text-xs text-slate-400">US & Canada Research</p>
                                </div>
                            </div>
                            <div className="text-right">
                                <div className="text-sm font-mono text-blue-400">{northAmericaArticles.length}</div>
                                <div className="text-xs text-slate-500">articles</div>
                            </div>
                        </div>
                    </div>

                    <div className="space-y-4">
                        {northAmericaArticles.length > 0 ? (
                            northAmericaArticles.map((article) => (
                                <div key={article.id} className="relative group">
                                    {/* Geographic Badge */}
                                    <div className="absolute -top-2 -left-2 z-10">
                                        <div className="flex items-center space-x-1 bg-blue-500 text-white px-2 py-1 rounded-full text-xs font-bold shadow-lg">
                                            <MapPin className="h-3 w-3" />
                                            <span>WEST</span>
                                        </div>
                                    </div>

                                    <div className="border-l-4 border-blue-500 pl-4">
                                        <NewsCard
                                            id={article.id}
                                            title={article.title}
                                            summary={article.summary}
                                            category={article.category}
                                            source={article.source}
                                            timestamp={article.timestamp}
                                            expertCount={article.expert_count}
                                            imageUrl={article.image_url}
                                        />

                                        {/* Source Verification Badge */}
                                        {article.image_url && (
                                            <a
                                                href={article.image_url}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                className="mt-2 inline-flex items-center space-x-2 text-xs text-blue-400 hover:text-blue-300 transition-colors"
                                            >
                                                <ExternalLink className="h-3 w-3" />
                                                <span className="underline">Original Source</span>
                                            </a>
                                        )}
                                    </div>
                                </div>
                            ))
                        ) : (
                            <div className="text-center py-12 text-slate-500">
                                <Globe2 className="h-12 w-12 mx-auto mb-4 opacity-50" />
                                <p>No North American research articles yet.</p>
                                <p className="text-sm mt-2">Check back soon for updates from OpenAI, Meta, Stanford, and more.</p>
                            </div>
                        )}
                    </div>
                </section>

                {/* EAST - China */}
                <section className="space-y-6">
                    <div className="sticky top-20 z-10 backdrop-blur-md bg-slate-950/80 rounded-xl p-4 border border-red-500/30">
                        <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-3">
                                <div className="h-10 w-10 rounded-full bg-red-500/20 flex items-center justify-center">
                                    <span className="text-2xl">🇨🇳</span>
                                </div>
                                <div>
                                    <h2 className="heading-lg text-red-400">China</h2>
                                    <p className="text-xs text-slate-400">Chinese AI Research</p>
                                </div>
                            </div>
                            <div className="text-right">
                                <div className="text-sm font-mono text-red-400">{chinaArticles.length}</div>
                                <div className="text-xs text-slate-500">articles</div>
                            </div>
                        </div>
                    </div>

                    <div className="space-y-4">
                        {chinaArticles.length > 0 ? (
                            chinaArticles.map((article) => (
                                <div key={article.id} className="relative group">
                                    {/* Geographic Badge */}
                                    <div className="absolute -top-2 -left-2 z-10">
                                        <div className="flex items-center space-x-1 bg-red-500 text-white px-2 py-1 rounded-full text-xs font-bold shadow-lg">
                                            <MapPin className="h-3 w-3" />
                                            <span>EAST</span>
                                        </div>
                                    </div>

                                    <div className="border-l-4 border-red-500 pl-4">
                                        <NewsCard
                                            id={article.id}
                                            title={article.title}
                                            summary={article.summary}
                                            category={article.category}
                                            source={article.source}
                                            timestamp={article.timestamp}
                                            expertCount={article.expert_count}
                                            imageUrl={article.image_url}
                                        />

                                        {/* Source Verification Badge */}
                                        {article.image_url && (
                                            <a
                                                href={article.image_url}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                className="mt-2 inline-flex items-center space-x-2 text-xs text-red-400 hover:text-red-300 transition-colors"
                                            >
                                                <ExternalLink className="h-3 w-3" />
                                                <span className="underline">Original Source (Chinese)</span>
                                            </a>
                                        )}
                                    </div>
                                </div>
                            ))
                        ) : (
                            <div className="text-center py-12 text-slate-500">
                                <Globe2 className="h-12 w-12 mx-auto mb-4 opacity-50" />
                                <p>No Chinese AI articles yet.</p>
                                <p className="text-sm mt-2">Check back soon for updates from Tencent, DeepSeek, Tsinghua, and more.</p>
                            </div>
                        )}
                    </div>
                </section>
            </div>

            {/* Info Footer */}
            <div className="mt-12 rounded-xl border border-primary/20 bg-primary/5 p-6">
                <h3 className="flex items-center text-lg font-bold text-primary mb-3">
                    <Shield className="mr-2 h-5 w-5" />
                    Source Verification Policy
                </h3>
                <div className="grid gap-4 md:grid-cols-2 text-sm text-slate-300">
                    <div>
                        <strong className="text-blue-400">Western Sources:</strong>
                        <ul className="mt-2 space-y-1 text-slate-400">
                            <li>• Direct blog posts from research labs</li>
                            <li>• arXiv papers with DOI links</li>
                            <li>• Official company announcements</li>
                            <li>• Peer-reviewed publications</li>
                        </ul>
                    </div>
                    <div>
                        <strong className="text-red-400">Eastern Sources:</strong>
                        <ul className="mt-2 space-y-1 text-slate-400">
                            <li>• Official Chinese lab websites</li>
                            <li>• GitHub repositories and releases</li>
                            <li>• ModelScope and HuggingFace</li>
                            <li>• University research portals</li>
                        </ul>
                    </div>
                </div>
                <p className="mt-4 text-xs text-slate-500">
                    All articles include direct links to original sources. Click "Original Source" to verify claims.
                </p>
            </div>
        </div>
    );
}
