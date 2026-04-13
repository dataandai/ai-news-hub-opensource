"use client";

import { useState, useEffect } from "react";
import { NewsCard } from "@/components/NewsCard";
import { Users, Brain } from "lucide-react";
import { fetchArticles, Article } from "@/lib/api";

export default function SocialSciencePageClient() {
    const [articles, setArticles] = useState<Article[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function loadArticles() {
            setLoading(true);
            try {
                const data = await fetchArticles();
                const socialArticles = data.filter(a =>
                    (a.category === "Psychology" || a.category === "Sociology" || a.category === "Social Science" || a.category === "Insights") && a.source === "Social Science Crew"
                );
                setArticles(socialArticles);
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
                    <Users className="h-10 w-10 text-pink-400" />
                    <h1 className="text-4xl font-extrabold text-white">Social Science</h1>
                </div>
                <p className="text-lg text-slate-400">
                    AI's impact on society and human behavior through psychology and sociology
                </p>
            </div>

            {articles.length === 0 ? (
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-12 text-center">
                    <Brain className="mx-auto mb-4 h-12 w-12 text-slate-600" />
                    <h3 className="mb-2 text-xl font-bold text-white">No Social Science Articles Yet</h3>
                    <p className="text-slate-400">
                        Our Social Science Crew is synthesizing the latest research. Check back soon!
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
