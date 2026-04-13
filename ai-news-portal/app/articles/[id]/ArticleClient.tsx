"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import Image from "next/image";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeRaw from "rehype-raw";
import {
    ArrowLeft,
    Calendar,
    Clock,
    Share2,
    Bookmark,
    MessageSquare,
    ThumbsUp,
    Zap,
    Cpu,
    Globe,
    ExternalLink,
    BarChart3,
    AlertTriangle
} from "lucide-react";
import { fetchArticleById, Article } from "@/lib/api";
import { getAgentPersona } from "@/components/agent-personas";
import { LanguageSelector } from "@/components/LanguageSelector";
import { CommentSection } from "@/components/CommentSection";
import { KnowledgeGraphModal } from "@/components/KnowledgeGraphModal";
import { PDFDownloadButton } from "@/components/PDFDownloadButton";
import { Brain } from "lucide-react";

interface ArticleClientProps {
    initialArticle: Article | null;
}

export default function ArticleClient({ initialArticle }: ArticleClientProps) {
    const params = useParams();
    const [article, setArticle] = useState<Article | null>(initialArticle);
    const [loading, setLoading] = useState(!initialArticle);
    const [readingTime, setReadingTime] = useState(5);

    // Translation state
    const [currentLanguage, setCurrentLanguage] = useState("en");
    const [isTranslating, setIsTranslating] = useState(false);
    const [translatedData, setTranslatedData] = useState<{ title: string, content: string } | null>(null);
    const [showKnowledgeGraph, setShowKnowledgeGraph] = useState(false);

    // Tracking state
    const [isSaved, setIsSaved] = useState(false);
    const [isSaving, setIsSaving] = useState(false);
    const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

    // Track article read when page loads
    useEffect(() => {
        if (article?.id) {
            const token = localStorage.getItem("access_token");
            if (token) {
                fetch(`${API_URL}/api/tracking/read`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: `Bearer ${token}`,
                    },
                    body: JSON.stringify({ article_id: article.id }),
                }).catch(err => console.error("Read tracking failed:", err));
            }
        }
    }, [article?.id, API_URL]);

    const handleSaveArticle = async () => {
        if (!article?.id) return;
        const token = localStorage.getItem("access_token");
        if (!token) {
            alert("Please log in to save articles");
            return;
        }

        setIsSaving(true);
        try {
            if (isSaved) {
                // Unsave
                await fetch(`${API_URL}/api/tracking/save/${article.id}`, {
                    method: "DELETE",
                    headers: { Authorization: `Bearer ${token}` },
                });
                setIsSaved(false);
            } else {
                // Save
                await fetch(`${API_URL}/api/tracking/save/${article.id}`, {
                    method: "POST",
                    headers: { Authorization: `Bearer ${token}` },
                });
                setIsSaved(true);
            }
        } catch (err) {
            console.error("Save failed:", err);
        } finally {
            setIsSaving(false);
        }
    };

    useEffect(() => {
        if (initialArticle && initialArticle.id === Number(params.id)) {
            if (initialArticle.summary) {
                const words = initialArticle.summary.split(/\s+/).length;
                setReadingTime(Math.max(1, Math.ceil(words / 200)));
            }
            setLoading(false);
            return;
        }

        async function loadArticle() {
            if (!params.id) return;
            setLoading(true);
            try {
                const id = parseInt(params.id as string);
                const data = await fetchArticleById(id);
                setArticle(data);

                // Calculate reading time roughly
                if (data?.summary) {
                    const words = data.summary.split(/\s+/).length;
                    setReadingTime(Math.max(1, Math.ceil(words / 200)));
                }
            } catch (e) {
                console.error("Failed to load article", e);
            } finally {
                setLoading(false);
            }
        }
        loadArticle();
    }, [params.id, initialArticle]);

    const handleLanguageChange = async (langCode: string) => {
        if (langCode === currentLanguage) return;

        if (langCode === "en") {
            setCurrentLanguage("en");
            setTranslatedData(null);
            return;
        }

        setIsTranslating(true);
        try {
            const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
            const response = await fetch(`${API_BASE_URL}/api/translate`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    article_id: article?.id,
                    target_language: langCode,
                }),
            });

            if (!response.ok) throw new Error("Translation failed");

            const data = await response.json();
            setTranslatedData({
                title: data.translated_title,
                content: data.translated_summary
            });
            setCurrentLanguage(langCode);
        } catch (error) {
            console.error("Translation error:", error);
            // Optional: Show error toast
        } finally {
            setIsTranslating(false);
        }
    };

    if (loading) {
        return (
            <div className="flex min-h-screen items-center justify-center">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            </div>
        );
    }

    if (!article) {
        return (
            <div className="flex min-h-screen flex-col items-center justify-center space-y-4 text-slate-400">
                <h1 className="text-2xl font-bold text-white">Article not found</h1>
                <Link href="/" className="text-primary hover:underline">
                    Return to Home
                </Link>
            </div>
        );
    }

    // Determine content to display (Original or Translated)
    let displayTitle = article.title;
    let displayContent = article.summary;

    if (currentLanguage !== "en" && translatedData) {
        displayTitle = translatedData.title;
        displayContent = translatedData.content;
    }

    // Parse JSON content if it exists in the summary (for structured articles)
    let tldr = [];
    let references = [];

    if (currentLanguage === "en") {
        try {
            if (displayContent.trim().startsWith('{') && displayContent.includes('"TL;DR"')) {
                const parsed = JSON.parse(displayContent);
                displayContent = parsed.Summary || displayContent;
                tldr = parsed["TL;DR"] || [];
                references = parsed.References || [];
            }
        } catch (e) { }
    } else {
        try {
            if (article.summary.trim().startsWith('{') && article.summary.includes('"TL;DR"')) {
                const parsed = JSON.parse(article.summary);
                references = parsed.References || [];
            }
        } catch (e) { }
    }

    return (
        <div className="mx-auto max-w-5xl px-4 pt-24 pb-8 md:px-8">
            {/* Navigation */}
            <Link
                href="/"
                className="mb-8 flex items-center text-sm font-medium text-slate-400 transition-colors hover:text-primary"
            >
                <ArrowLeft className="mr-2 h-4 w-4" />
                Back to Feed
            </Link>

            {/* Header Section */}
            <header className="mb-12">
                <div className="mb-6 flex flex-wrap items-center gap-3">
                    <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-bold uppercase tracking-wider text-primary">
                        {article.category}
                    </span>
                    <span className="flex items-center text-xs text-slate-400">
                        <Clock className="mr-1 h-3 w-3" />
                        {readingTime} min read
                    </span>
                    <span className="flex items-center text-xs text-slate-400">
                        <Calendar className="mr-1 h-3 w-3" />
                        {article.timestamp}
                    </span>
                </div>

                <h1 className="mb-6 text-4xl font-extrabold leading-tight tracking-tight text-white md:text-5xl lg:text-6xl transition-all duration-300">
                    {displayTitle}
                </h1>

                {/* Cover Image */}
                {article.image_url && (
                    <div className="mb-8 relative h-64 w-full overflow-hidden rounded-2xl border border-slate-800 md:h-96">
                        {/* eslint-disable-next-line @next/next/no-img-element */}
                        <img
                            src={article.image_url}
                            alt={article.title}
                            className="h-full w-full object-cover"
                            loading="eager"
                        />
                    </div>
                )}

                <div className="flex items-center justify-between border-y border-slate-800 py-6">
                    {(() => {
                        const persona = getAgentPersona(article.category);
                        return (
                            <div className="flex items-center space-x-4">
                                <div className="h-10 w-10 overflow-hidden rounded-full bg-gradient-to-tr from-primary to-secondary p-[1px]">
                                    <div className="flex h-full w-full items-center justify-center rounded-full bg-slate-950 text-xl">
                                        {persona.avatar}
                                    </div>
                                </div>
                                <div>
                                    <div className="font-bold text-white">{persona.signature}</div>
                                    <div className="text-xs text-slate-400">{persona.role}</div>
                                </div>
                            </div>
                        );
                    })()}

                    <div className="flex items-center space-x-2">
                        <PDFDownloadButton articleId={article.id} articleTitle={article.title} />
                        <button
                            onClick={handleSaveArticle}
                            disabled={isSaving}
                            className={`rounded-full p-2 transition-colors ${isSaved
                                    ? 'bg-purple-500/20 text-purple-400 hover:bg-purple-500/30'
                                    : 'bg-slate-800 text-slate-400 hover:bg-slate-700 hover:text-white'
                                }`}
                            title={isSaved ? 'Remove from saved' : 'Save for later'}
                        >
                            <Bookmark className={`h-5 w-5 ${isSaved ? 'fill-current' : ''}`} />
                        </button>
                        <button
                            onClick={async () => {
                                const shareUrl = `${window.location.origin}/articles/${article.id}`;
                                const shareData = {
                                    title: article.title,
                                    text: article.summary?.substring(0, 100) + '...',
                                    url: shareUrl
                                };

                                if (navigator.share) {
                                    try {
                                        await navigator.share(shareData);
                                    } catch (err) {
                                        console.log('Share cancelled');
                                    }
                                } else {
                                    // Fallback: copy to clipboard
                                    await navigator.clipboard.writeText(shareUrl);
                                    alert('Link copied to clipboard!');
                                }
                            }}
                            className="rounded-full bg-slate-800 p-2 text-slate-400 transition-colors hover:bg-slate-700 hover:text-white"
                            title="Share article"
                        >
                            <Share2 className="h-5 w-5" />
                        </button>
                    </div>
                </div>
            </header>

            <div className="grid grid-cols-1 gap-12 lg:grid-cols-12">
                {/* Main Content */}
                <article className="lg:col-span-8">
                    {/* TL;DR Section */}
                    {currentLanguage === "en" && tldr.length > 0 && (
                        <div className="mb-10 rounded-xl border border-primary/20 bg-primary/5 p-6 md:p-8">
                            <div className="mb-4 flex items-center space-x-2">
                                <Zap className="h-5 w-5 text-yellow-400" />
                                <h3 className="text-lg font-bold text-white">Executive Summary</h3>
                            </div>
                            <ul className="space-y-3">
                                {tldr.map((point: string, i: number) => (
                                    <li key={i} className="flex items-start text-slate-300">
                                        <span className="mr-3 mt-1.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-primary"></span>
                                        <span>{point}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}

                    {/* Source Verification Warning - No Knowledge Graph */}
                    {!(article as any).knowledge_graph && (
                        <div className="mb-10 rounded-xl border border-amber-500/30 bg-amber-500/10 p-6">
                            <div className="flex items-start gap-4">
                                <AlertTriangle className="h-6 w-6 text-amber-400 flex-shrink-0 mt-0.5" />
                                <div>
                                    <h4 className="font-bold text-amber-300 mb-2">Source Verification Pending</h4>
                                    <p className="text-sm text-amber-200/80 leading-relaxed">
                                        This article passed our quality control checks, but the sources could not be
                                        independently verified through our Knowledge Graph system. While the content
                                        has been reviewed for accuracy, we recommend verifying critical information
                                        from primary sources before making important decisions.
                                    </p>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Markdown Content */}
                    <div className={`prose prose-invert prose-lg max-w-none prose-headings:font-bold prose-headings:tracking-tight prose-a:text-primary prose-img:rounded-xl transition-opacity duration-300 ${isTranslating ? 'opacity-50' : 'opacity-100'}`}>
                        {isTranslating ? (
                            <div className="space-y-4 animate-pulse">
                                <div className="h-4 bg-slate-800 rounded w-3/4"></div>
                                <div className="h-4 bg-slate-800 rounded w-full"></div>
                                <div className="h-4 bg-slate-800 rounded w-5/6"></div>
                                <div className="h-4 bg-slate-800 rounded w-full"></div>
                            </div>
                        ) : (
                            <ReactMarkdown
                                remarkPlugins={[remarkGfm]}
                                rehypePlugins={[rehypeRaw]}
                                components={{
                                    p: ({ node, ...props }) => <p className="text-justify mb-4 leading-relaxed" {...props} />
                                }}
                            >
                                {displayContent}
                            </ReactMarkdown>
                        )}
                    </div>

                    {/* Engagement Bar */}
                    <div className="mt-12 flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                        <div className="flex items-center space-x-6">
                            <button className="flex items-center space-x-2 text-slate-400 hover:text-primary transition-colors">
                                <ThumbsUp className="h-5 w-5" />
                                <span className="font-medium">Helpful</span>
                            </button>
                            <button className="flex items-center space-x-2 text-slate-400 hover:text-blue-400 transition-colors">
                                <MessageSquare className="h-5 w-5" />
                                <span className="font-medium">Discuss</span>
                            </button>
                        </div>
                        <div className="text-sm text-slate-500">
                            AI-generated content. Verify important details.
                        </div>
                    </div>

                    {/* Language Selector */}
                    <LanguageSelector
                        currentLanguage={currentLanguage}
                        onLanguageChange={handleLanguageChange}
                        isLoading={isTranslating}
                    />

                </article>

                {/* Sidebar */}
                <aside className="space-y-8 lg:col-span-4">
                    {/* Context Card */}
                    <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="flex items-center text-sm font-bold uppercase tracking-wider text-slate-400">
                                <BarChart3 className="mr-2 h-4 w-4" />
                                Impact Analysis
                            </h3>

                            {/* Knowledge Graph Button */}
                            {(article as any).knowledge_graph && (
                                <button
                                    onClick={() => setShowKnowledgeGraph(true)}
                                    className="flex items-center gap-2 rounded-lg bg-purple-500/10 px-3 py-1.5 text-sm font-medium text-purple-400 border border-purple-500/20 hover:bg-purple-500/20 transition-all hover:scale-105"
                                    title="View Agent Research Path"
                                >
                                    <Brain className="h-4 w-4" />
                                    <span>Research Path</span>
                                </button>
                            )}
                        </div>
                        <div className="space-y-4">
                            <div>
                                <div className="mb-1 flex justify-between text-sm">
                                    <span className="text-slate-300">Technical Complexity</span>
                                    <span className="text-primary">High</span>
                                </div>
                                <div className="h-2 w-full rounded-full bg-slate-800">
                                    <div className="h-full w-3/4 rounded-full bg-primary"></div>
                                </div>
                            </div>
                            <div>
                                <div className="mb-1 flex justify-between text-sm">
                                    <span className="text-slate-300">Market Impact</span>
                                    <span className="text-secondary">Medium</span>
                                </div>
                                <div className="h-2 w-full rounded-full bg-slate-800">
                                    <div className="h-full w-1/2 rounded-full bg-secondary"></div>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* References */}
                    {references.length > 0 && (
                        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                            <h3 className="mb-4 flex items-center text-sm font-bold uppercase tracking-wider text-slate-400">
                                <Globe className="mr-2 h-4 w-4" />
                                Sources
                            </h3>
                            <ul className="space-y-3">
                                {references.map((ref: string, i: number) => (
                                    <li key={i}>
                                        <a
                                            href={ref}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="flex items-start text-sm text-slate-400 hover:text-primary transition-colors group"
                                        >
                                            <ExternalLink className="mr-2 mt-0.5 h-3 w-3 flex-shrink-0 opacity-50 group-hover:opacity-100" />
                                            <span className="break-all line-clamp-2">{ref}</span>
                                        </a>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </aside>
            </div>

            {/* Knowledge Graph Modal */}
            {
                (article as any).knowledge_graph && (
                    <KnowledgeGraphModal
                        isOpen={showKnowledgeGraph}
                        onClose={() => setShowKnowledgeGraph(false)}
                        data={(article as any).knowledge_graph}
                        title={article.title}
                    />
                )
            }

            {/* Comments Section */}
            <div id="comments-section" className="mt-12">
                <CommentSection articleId={article.id} />
            </div>
        </div >
    );
}
