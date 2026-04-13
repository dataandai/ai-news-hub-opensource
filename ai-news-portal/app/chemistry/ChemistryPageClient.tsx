"use client";

import { useState, useEffect } from "react";
import { NewsCard } from "@/components/NewsCard";
import { Atom, Beaker } from "lucide-react";
import { fetchArticles, Article } from "@/lib/api";

export default function ChemistryPageClient() {
    const [articles, setArticles] = useState<Article[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function loadArticles() {
            setLoading(true);
            try {
                const data = await fetchArticles();
                const chemArticles = data.filter(a =>
                    (a.category === "Chemistry" || a.category === "Science") && a.source === "Chemistry Crew"
                );
                setArticles(chemArticles);
            } catch (error) {
                console.error("Failed to fetch articles:", error);
            } finally {
                setLoading(false);
            }
        }
        loadArticles();
    }, []);

    if (loading) {
        return (
            <div className="flex min-h-screen items-center justify-center">
                <div className="h-12 w-12 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            </div>
        );
    }

    return (
        <div className="space-y-8 pt-24 px-4 md:px-8 max-w-7xl mx-auto">
            <div className="border-b border-slate-800 pb-6">
                <div className="flex items-center space-x-3 mb-3">
                    <Atom className="h-10 w-10 text-purple-400" />
                    <h1 className="text-4xl font-extrabold text-white">Chemistry AI</h1>
                </div>
                <p className="text-lg text-slate-400">
                    AI in chemistry, materials science, and drug discovery
                </p>
            </div>

            {articles.length === 0 ? (
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-12 text-center">
                    <Beaker className="mx-auto mb-4 h-12 w-12 text-slate-600" />
                    <h3 className="mb-2 text-xl font-bold text-white">No Chemistry Articles Yet</h3>
                    <p className="text-slate-400">
                        Our Chemistry Crew is synthesizing the latest research from ChemRxiv. Check back soon!
                    </p>
                </div>
            ) : (
                <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
                    {articles.map((article) => (
                        <NewsCard
                            key={article.id}
                            id={article.id}
                            title={article.title}
                            summary={article.summary}
                            category={article.category as any}
                            source={article.source}
                            timestamp={article.timestamp}
                            expertCount={article.expert_count}
                            featured={article.featured}
                            imageUrl={article.image_url}
                        />
                    ))}
                </div>
            )}
        </div>
    );
}
