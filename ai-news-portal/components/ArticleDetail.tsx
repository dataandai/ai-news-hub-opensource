"use client";

import { useState } from "react";
import {
    ArrowLeft,
    Bookmark,
    ExternalLink,
    MessageSquare,
    Bot,
    ThumbsUp,
    ThumbsDown
} from "lucide-react";
import Link from "next/link";
import { CommentSection } from "@/components/CommentSection";
import { ShareButtons } from "@/components/ShareButtons";
import { Breadcrumbs } from "@/components/Breadcrumbs";
import { PDFDownloadButton } from "@/components/PDFDownloadButton";

// Helper function to convert URLs in text to clickable links
function linkifyUrls(text: string) {
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    const parts = text.split(urlRegex);

    return parts.map((part, index) => {
        if (part.match(urlRegex)) {
            return (
                <a
                    key={index}
                    href={part}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary hover:text-primary/80 underline inline-flex items-center gap-1"
                >
                    {part}
                    <ExternalLink className="h-3 w-3 inline" />
                </a>
            );
        }
        return part;
    });
}

interface ArticleDetailProps {
    article: any;
}

export function ArticleDetail({ article }: ArticleDetailProps) {
    const [helpfulCount, setHelpfulCount] = useState(article.helpful_count || 0);
    const [hasLiked, setHasLiked] = useState(() => {
        // Check localStorage for persisted like state
        if (typeof window !== 'undefined') {
            return localStorage.getItem(`article_${article.id}_liked`) === 'true';
        }
        return false;
    });
    const [likeLoading, setLikeLoading] = useState(false);

    const handleLikeToggle = async () => {
        if (likeLoading) return;

        setLikeLoading(true);
        try {
            const endpoint = hasLiked
                ? `${process.env.NEXT_PUBLIC_API_URL || ''}/api/articles/${article.id}/unlike`
                : `${process.env.NEXT_PUBLIC_API_URL || ''}/api/articles/${article.id}/like`;

            const response = await fetch(endpoint, {
                method: "POST"
            });
            const data = await response.json();

            if (hasLiked) {
                // Unliking
                if (data.status === "unliked") {
                    setHelpfulCount(data.helpful_count);
                    setHasLiked(false);
                    localStorage.removeItem(`article_${article.id}_liked`);
                }
            } else {
                // Liking
                if (data.status === "liked") {
                    setHelpfulCount(data.helpful_count);
                    setHasLiked(true);
                    localStorage.setItem(`article_${article.id}_liked`, 'true');
                } else if (data.status === "already_liked") {
                    setHasLiked(true);
                    localStorage.setItem(`article_${article.id}_liked`, 'true');
                }
            }
        } catch (error) {
            console.error("Failed to toggle like:", error);
        } finally {
            setLikeLoading(false);
        }
    };

    const scrollToComments = () => {
        document.getElementById('comments-section')?.scrollIntoView({ behavior: 'smooth' });
    };

    if (!article) {
        return (
            <div className="flex items-center justify-center min-h-[50vh]">
                <div className="text-center">
                    <h2 className="text-2xl font-bold text-white mb-2">Article Not Found</h2>
                    <p className="text-slate-400 mb-6">The requested intelligence could not be retrieved.</p>
                    <Link href="/" className="text-primary hover:underline">
                        Return to Dashboard
                    </Link>
                </div>
            </div>
        );
    }

    // TL;DR points are now in article.tldrPoints if parsed, or we fallback
    const tldrPoints = article.tldrPoints && article.tldrPoints.length > 0
        ? article.tldrPoints
        : [article.summary.split("\n")[0]];

    const mainContent = article.summary;

    // Schema.org JSON-LD for NewsArticle
    const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';
    const articleSchema = {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": article.title,
        "image": [
            `${siteUrl}/og-image.png`
        ],
        "datePublished": new Date().toISOString(),
        "dateModified": new Date().toISOString(),
        "author": [{
            "@type": "Organization",
            "name": "The AI News Hub",
            "url": siteUrl
        }],
        "publisher": {
            "@type": "Organization",
            "name": "The AI News Hub",
            "logo": {
                "@type": "ImageObject",
                "url": `${siteUrl}/logo.png`
            }
        },
        "description": article.summary
    };

    return (
        <div className="mx-auto max-w-4xl">
            <script
                type="application/ld+json"
                dangerouslySetInnerHTML={{ __html: JSON.stringify(articleSchema) }}
            />

            <Breadcrumbs items={[
                { label: "Home", href: "/" },
                { label: article.category, href: `/${article.category.toLowerCase().replace(' ', '-')}` },
                { label: article.title, href: `/articles/${article.id}` }
            ]} />

            {/* Navigation & Actions */}
            <div className="mb-8 flex items-center justify-between">
                <Link
                    href="/"
                    className="flex items-center text-slate-400 hover:text-white transition-colors"
                >
                    <ArrowLeft className="mr-2 h-4 w-4" />
                    Back to Feed
                </Link>
                <div className="flex items-center space-x-3">
                    <PDFDownloadButton articleId={article.id} articleTitle={article.title} />
                    <button className="rounded-full bg-slate-800 p-2 text-slate-400 hover:bg-slate-700 hover:text-white transition-colors">
                        <Bookmark className="h-4 w-4" />
                    </button>
                    <ShareButtons articleId={article.id} title={article.title} />
                </div>
            </div>

            {/* Header */}
            <header className="mb-10">
                <div className="mb-4 flex items-center space-x-4">
                    <span className="rounded-full bg-green-500/10 px-3 py-1 text-xs font-medium text-green-400 border border-green-500/20">
                        {article.category}
                    </span>
                    <span className="text-sm text-slate-500">{article.timestamp}</span>
                    <span className="text-sm text-slate-500">•</span>
                    <span className="text-sm text-slate-500">AI Analysis</span>
                </div>
                <h1 className="mb-6 text-4xl font-bold leading-tight text-white md:text-5xl">
                    {article.title}
                </h1>
                <div className="flex items-center space-x-3">
                    <div className="h-10 w-10 rounded-full bg-slate-700 flex items-center justify-center font-bold text-white">
                        AI
                    </div>
                    <div>
                        <div className="font-medium text-white">Source: {article.source}</div>
                        <div className="text-xs text-slate-400">Curated by Scout Agent</div>
                    </div>
                </div>
            </header>

            {/* TL;DR Box */}
            <div className="mb-12 rounded-xl border border-primary/30 bg-primary/5 p-6 relative overflow-hidden">
                <div className="absolute top-0 right-0 p-4 opacity-10">
                    <Bot className="h-24 w-24 text-primary" />
                </div>
                <h3 className="mb-4 flex items-center text-lg font-bold text-primary">
                    <Bot className="mr-2 h-5 w-5" />
                    AI Summary (TL;DR)
                </h3>
                <ul className="space-y-2">
                    {tldrPoints.map((item: string, index: number) => (
                        <li key={index} className="flex items-start text-slate-300">
                            <span className="mr-2 mt-1.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-primary" />
                            {item}
                        </li>
                    ))}
                </ul>
            </div>

            {/* Main Content */}
            <div className="grid grid-cols-1 gap-12 lg:grid-cols-3">
                <article className="lg:col-span-2">
                    <div className="prose prose-invert max-w-none text-slate-300 leading-relaxed">
                        {linkifyUrls(mainContent)}
                    </div>

                    <div className="mt-8 flex items-center justify-between border-t border-slate-800 pt-8">
                        <div className="flex items-center space-x-4">
                            <span className="text-sm text-slate-500">Was this helpful?</span>
                            <button
                                onClick={handleLikeToggle}
                                disabled={likeLoading}
                                className={`flex items-center space-x-2 rounded-lg px-4 py-2 transition-all ${hasLiked
                                    ? 'bg-green-500/20 text-green-400 border border-green-500/30'
                                    : 'text-slate-400 hover:bg-green-500/10 hover:text-green-400'
                                    }`}
                            >
                                <ThumbsUp className={`h-5 w-5 ${hasLiked ? 'fill-green-400' : ''}`} />
                                <span className="text-sm font-medium">{helpfulCount}</span>
                            </button>
                            <button
                                onClick={scrollToComments}
                                className="flex items-center space-x-2 rounded-lg px-4 py-2 text-slate-400 transition-all hover:bg-primary/10 hover:text-primary"
                            >
                                <MessageSquare className="h-5 w-5" />
                                <span className="text-sm font-medium">Comment</span>
                            </button>
                        </div>
                    </div>
                </article>

                {/* Sidebar: Expert Opinions */}
                <aside className="space-y-6">
                    <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                        <h3 className="mb-6 flex items-center text-lg font-bold text-white">
                            <MessageSquare className="mr-2 h-5 w-5 text-secondary" />
                            Expert Opinions
                        </h3>
                        <div className="space-y-6">
                            {/* Placeholder for expert opinions */}
                            <div className="relative">
                                <div className="mb-2 flex items-center space-x-3">
                                    <div className="h-8 w-8 rounded-full bg-slate-700 flex items-center justify-center text-xs font-bold text-white">
                                        EX
                                    </div>
                                    <div>
                                        <div className="font-medium text-white text-sm">Industry Expert</div>
                                        <div className="text-xs text-slate-500">Analysis</div>
                                    </div>
                                </div>
                                <div className="relative rounded-lg bg-slate-800/50 p-3 text-sm text-slate-300 italic">
                                    "This development signifies a major shift in the landscape..."
                                    <div className="absolute -right-1 -top-1 h-3 w-3 rounded-full border-2 border-slate-900 bg-blue-500" />
                                </div>
                            </div>
                        </div>
                    </div>
                </aside>
            </div>

            {/* Comments Section */}
            <div id="comments-section">
                <CommentSection articleId={article.id} />
            </div>
        </div>
    );
}
