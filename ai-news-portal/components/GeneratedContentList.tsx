"use client";

import { useState, useEffect } from "react";
import {
    FileText, Brain, Download, ChevronRight,
    Clock, Loader2, ExternalLink, Sparkles
} from "lucide-react";
import { cn } from "@/lib/utils";
import { KnowledgeGraphModal } from "./KnowledgeGraphModal";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface GeneratedContent {
    id: number;
    content_type: string;
    generated_at: string;
    agent_article_title: string | null;
    agent_article_summary: string | null;
    agent_article_content: string | null;
    agent_article_knowledge_graph: any | null;
    category_summaries: Record<string, any> | null;
    pdf_path: string | null;
}

interface Props {
    email: string;
    isPremium?: boolean;
}

export default function GeneratedContentList({ email, isPremium = false }: Props) {
    const [contents, setContents] = useState<GeneratedContent[]>([]);
    const [loading, setLoading] = useState(true);
    const [selectedContent, setSelectedContent] = useState<GeneratedContent | null>(null);
    const [showKG, setShowKG] = useState(false);
    const [downloadingPdf, setDownloadingPdf] = useState<number | null>(null);

    useEffect(() => {
        fetchContents();
    }, [email]);

    const fetchContents = async () => {
        try {
            setLoading(true);
            const response = await fetch(`${API_URL}/api/newsletter/my-content/${encodeURIComponent(email)}`);
            if (!response.ok) throw new Error("Failed to fetch");
            const data = await response.json();
            setContents(data.content || []);
        } catch (err) {
            console.error("Failed to load generated content:", err);
        } finally {
            setLoading(false);
        }
    };

    const downloadPdf = async (contentId: number) => {
        try {
            setDownloadingPdf(contentId);

            // Direct download from PDF endpoint
            const response = await fetch(
                `${API_URL}/api/newsletter/pdf/${contentId}?email=${encodeURIComponent(email)}`
            );

            if (!response.ok) {
                const error = await response.json().catch(() => ({ detail: "PDF generation failed" }));
                throw new Error(error.detail || "PDF download failed");
            }

            // Create blob and download
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `ai_research_${contentId}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
        } catch (err) {
            console.error("PDF download error:", err);
            alert(err instanceof Error ? err.message : "PDF download failed");
        } finally {
            setDownloadingPdf(null);
        }
    };

    const formatDate = (dateStr: string) => {
        return new Date(dateStr).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric"
        });
    };

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-8 text-center">
                <Loader2 className="w-8 h-8 animate-spin text-primary mx-auto" />
            </div>
        );
    }

    if (contents.length === 0) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-8 text-center">
                <Sparkles className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                <h3 className="font-bold text-white mb-2">No Generated Content Yet</h3>
                <p className="text-sm text-slate-400">
                    Submit a research request above, and your personalized articles will appear here.
                </p>
            </div>
        );
    }

    return (
        <>
            <div className="space-y-4">
                {contents.map((content) => (
                    <div
                        key={content.id}
                        className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 hover:border-slate-700 transition-all"
                    >
                        <div className="flex items-start justify-between gap-4">
                            <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-2 mb-2">
                                    <span className={cn(
                                        "px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider",
                                        content.content_type === "agent_request"
                                            ? "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                                            : "bg-purple-500/20 text-purple-400 border border-purple-500/30"
                                    )}>
                                        {content.content_type === "agent_request" ? "AI Research" : "Weekly Summary"}
                                    </span>
                                    <span className="text-xs text-slate-500 flex items-center gap-1">
                                        <Clock className="w-3 h-3" />
                                        {formatDate(content.generated_at)}
                                    </span>
                                </div>

                                {content.agent_article_title ? (
                                    <>
                                        <h4 className="font-bold text-white mb-1 truncate">
                                            {content.agent_article_title}
                                        </h4>
                                        <p className="text-sm text-slate-400 line-clamp-2">
                                            {content.agent_article_summary}
                                        </p>
                                    </>
                                ) : (
                                    <p className="text-sm text-slate-400">
                                        Weekly category summaries for your selected topics
                                    </p>
                                )}
                            </div>

                            <div className="flex items-center gap-2 flex-shrink-0">
                                {/* Knowledge Graph Button */}
                                {content.agent_article_knowledge_graph && (
                                    <button
                                        onClick={() => {
                                            setSelectedContent(content);
                                            setShowKG(true);
                                        }}
                                        className="p-2 rounded-lg bg-purple-500/10 text-purple-400 hover:bg-purple-500/20 transition-colors"
                                        title="View Knowledge Graph"
                                    >
                                        <Brain className="w-5 h-5" />
                                    </button>
                                )}

                                {/* PDF Download (Premium only) */}
                                {isPremium && (
                                    <button
                                        onClick={() => downloadPdf(content.id)}
                                        disabled={downloadingPdf === content.id}
                                        className="p-2 rounded-lg bg-slate-800 text-slate-400 hover:text-white hover:bg-slate-700 transition-colors"
                                        title="Download PDF"
                                    >
                                        {downloadingPdf === content.id ? (
                                            <Loader2 className="w-5 h-5 animate-spin" />
                                        ) : (
                                            <Download className="w-5 h-5" />
                                        )}
                                    </button>
                                )}

                                {/* Backlog Download (Premium only) */}
                                {isPremium && (
                                    <button
                                        onClick={() => {
                                            // Download backlog as JSON
                                            const link = document.createElement("a");
                                            link.href = `${API_URL}/api/newsletter/backlog-download/${content.id}?email=${encodeURIComponent(email)}`;
                                            link.download = `backlog_${content.id}.json`;
                                            link.click();
                                        }}
                                        className="p-2 rounded-lg bg-purple-900/30 text-purple-400 hover:text-purple-300 hover:bg-purple-900/50 transition-colors"
                                        title="Download Research Backlog (JSON)"
                                    >
                                        <FileText className="w-5 h-5" />
                                    </button>
                                )}

                                {/* View Button */}
                                <button
                                    onClick={() => setSelectedContent(content)}
                                    className="p-2 rounded-lg bg-primary/10 text-primary hover:bg-primary/20 transition-colors"
                                    title="View Full Article"
                                >
                                    <ChevronRight className="w-5 h-5" />
                                </button>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {/* Full Article Modal */}
            {selectedContent && !showKG && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
                    <div className="relative w-full max-w-4xl max-h-[90vh] overflow-auto bg-slate-900 rounded-2xl border border-slate-700 shadow-2xl">
                        <div className="sticky top-0 bg-slate-900 border-b border-slate-700 p-6 flex items-center justify-between">
                            <h2 className="text-xl font-bold text-white">
                                {selectedContent.agent_article_title || "Content Details"}
                            </h2>
                            <button
                                onClick={() => setSelectedContent(null)}
                                className="p-2 rounded-lg bg-slate-800 text-slate-400 hover:text-white"
                            >
                                ✕
                            </button>
                        </div>

                        <div className="p-6">
                            {selectedContent.agent_article_content ? (
                                <div
                                    className="prose prose-invert prose-slate max-w-none"
                                    dangerouslySetInnerHTML={{ __html: selectedContent.agent_article_content }}
                                />
                            ) : selectedContent.category_summaries ? (
                                <div className="space-y-6">
                                    {Object.entries(selectedContent.category_summaries).map(([cat, data]: [string, any]) => (
                                        <div key={cat} className="p-4 rounded-xl bg-slate-800/50 border border-slate-700">
                                            <h3 className="font-bold text-white mb-2">{cat}</h3>
                                            <p className="text-slate-300 text-sm">{data.summary}</p>
                                        </div>
                                    ))}
                                </div>
                            ) : (
                                <p className="text-slate-400">No content available</p>
                            )}
                        </div>

                        {/* Footer with actions */}
                        <div className="sticky bottom-0 bg-slate-900 border-t border-slate-700 p-4 flex justify-end gap-3">
                            {selectedContent.agent_article_knowledge_graph && (
                                <button
                                    onClick={() => setShowKG(true)}
                                    className="px-4 py-2 rounded-lg bg-purple-500/20 text-purple-400 flex items-center gap-2"
                                >
                                    <Brain className="w-4 h-4" />
                                    View Knowledge Graph
                                </button>
                            )}
                            {isPremium && (
                                <button
                                    onClick={() => downloadPdf(selectedContent.id)}
                                    className="px-4 py-2 rounded-lg bg-slate-800 text-white flex items-center gap-2"
                                >
                                    <Download className="w-4 h-4" />
                                    Download PDF
                                </button>
                            )}
                        </div>
                    </div>
                </div>
            )}

            {/* Knowledge Graph Modal */}
            {showKG && selectedContent?.agent_article_knowledge_graph && (
                <KnowledgeGraphModal
                    isOpen={showKG}
                    onClose={() => setShowKG(false)}
                    data={selectedContent.agent_article_knowledge_graph}
                    title={selectedContent.agent_article_title || "Knowledge Graph"}
                />
            )}
        </>
    );
}
