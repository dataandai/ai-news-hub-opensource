"use client";

import { motion } from "framer-motion";
import { ArrowUpRight, MessageSquare, Clock, Users, Brain, Sparkles, Zap, Layers, AlertTriangle } from "lucide-react";
import { cn } from "@/lib/utils";
import Link from "next/link";
import Image from "next/image";
import { useState, useMemo } from "react";
import { relativeTime, exactTime } from "@/utils/timeUtils";
import { getAgentPersona } from "@/components/agent-personas";

interface NewsCardProps {
    id: number;
    title: string;
    summary: string;
    category: string;
    source: string;
    timestamp: string;
    expertCount?: number;
    featured?: boolean;
    hasKnowledgeGraph?: boolean;
    imageUrl?: string;
}

const categoryColors: Record<string, string> = {
    Business: "text-purple-400 border-purple-400/20 bg-purple-400/10",
    Science: "text-cyan-400 border-cyan-400/20 bg-cyan-400/10",
    Coding: "text-green-400 border-green-400/20 bg-green-400/10",
    Research: "text-blue-400 border-blue-400/20 bg-blue-400/10",
    "China AI": "text-red-400 border-red-400/20 bg-red-400/10",
    Editorial: "text-yellow-400 border-yellow-400/20 bg-yellow-400/10",
    "Editorial Synthesis": "text-amber-400 border-amber-400/30 bg-gradient-to-br from-amber-500/20 via-orange-500/10 to-rose-500/20",
    Insights: "text-orange-400 border-orange-400/20 bg-orange-400/10",
    "Medical Science": "text-rose-400 border-rose-400/20 bg-rose-400/10",
};

// Category gradient backgrounds for card images
const categoryGradients: Record<string, string> = {
    Business: "from-purple-900/80 via-purple-800/60 to-indigo-900/80",
    Science: "from-cyan-900/80 via-blue-800/60 to-teal-900/80",
    Coding: "from-green-900/80 via-emerald-800/60 to-teal-900/80",
    Research: "from-blue-900/80 via-indigo-800/60 to-purple-900/80",
    "China AI": "from-red-900/80 via-rose-800/60 to-orange-900/80",
    Editorial: "from-yellow-900/80 via-amber-800/60 to-orange-900/80",
    "Editorial Synthesis": "from-amber-900/80 via-orange-800/60 to-rose-900/80",
    Insights: "from-orange-900/80 via-amber-800/60 to-yellow-900/80",
    "Medical Science": "from-rose-900/80 via-pink-800/60 to-red-900/80",
};

export function NewsCard({
    id,
    title,
    summary,
    category,
    source,
    timestamp,
    expertCount = 0,
    featured = false,
    hasKnowledgeGraph = false,
    imageUrl
}: NewsCardProps) {
    const isEditorialSynthesis = category === "Editorial Synthesis";

    // Premium styling for Editorial Synthesis
    if (isEditorialSynthesis) {
        return (
            <Link
                href={`/articles/${id}`}
                className="editorial-synthesis-card group relative flex h-full flex-col overflow-hidden rounded-2xl border-2 border-amber-500/30 bg-gradient-to-br from-slate-900 via-amber-950/30 to-orange-950/20 transition-all hover:-translate-y-2 hover:border-amber-400/50 hover:shadow-[0_0_60px_rgba(251,191,36,0.3)]"
            >
                {/* Animated Gradient Overlay */}
                <div className="absolute inset-0 bg-gradient-to-br from-amber-500/10 via-orange-500/5 to-rose-500/10 opacity-50 transition-opacity group-hover:opacity-100" />

                {/* Sparkle Effect */}
                <div className="absolute top-4 right-4 opacity-50 group-hover:opacity-100 transition-opacity">
                    <Sparkles className="h-6 w-6 text-amber-400 animate-pulse" />
                </div>

                {/* Premium Badge */}
                <div className="absolute top-4 left-4 z-10">
                    <div className="flex items-center space-x-2 rounded-full bg-gradient-to-r from-amber-500/90 to-orange-500/90 px-3 py-1.5 backdrop-blur-sm">
                        <Layers className="h-3.5 w-3.5 text-white" />
                        <span className="text-[10px] font-bold uppercase tracking-wider text-white">
                            Synthesis Report
                        </span>
                    </div>
                </div>

                <div className="relative flex flex-1 flex-col p-6 pt-16">
                    {/* Expert Count Badge (8 specialists) */}
                    {expertCount > 0 && (
                        <div className="absolute top-4 right-4 flex items-center space-x-1.5 rounded-full border border-amber-400/30 bg-amber-500/20 px-3 py-1 backdrop-blur-sm">
                            <Users className="h-3.5 w-3.5 text-amber-300" />
                            <span className="text-xs font-bold text-amber-200">{expertCount} Specialists</span>
                        </div>
                    )}

                    {/* Timestamp */}
                    <div className="mb-4 flex items-center text-xs text-amber-400/70">
                        <Clock className="mr-1.5 h-3.5 w-3.5" />
                        {timestamp}
                    </div>

                    {/* Title */}
                    <h3 className="mb-4 text-2xl font-bold leading-tight text-transparent bg-clip-text bg-gradient-to-r from-amber-200 via-orange-200 to-rose-200 group-hover:from-amber-100 group-hover:via-orange-100 group-hover:to-rose-100 transition-all">
                        {title}
                    </h3>

                    {/* Summary */}
                    <p className="mb-6 line-clamp-4 text-sm leading-relaxed text-slate-300">
                        {summary}
                    </p>

                    {/* Footer */}
                    <div className="mt-auto flex items-center justify-between border-t border-amber-500/20 pt-4">
                        <div className="flex items-center text-xs font-medium text-amber-300">
                            <span className="mr-2 text-base">✨</span>
                            The Grand Synthesizer - Professional AI Agent
                        </div>

                        <div className="flex items-center space-x-3">
                            {hasKnowledgeGraph && (
                                <div className="flex items-center text-xs text-purple-300 bg-purple-500/20 px-2 py-1 rounded border border-purple-400/30" title="Knowledge Graph Available">
                                    <Brain className="mr-1 h-3.5 w-3.5" />
                                    <span className="hidden sm:inline font-medium">Meta-KG</span>
                                </div>
                            )}
                            <div className="flex items-center justify-center rounded-full bg-amber-500/20 p-2 transition-transform group-hover:scale-110 group-hover:bg-amber-500/30">
                                <ArrowUpRight className="h-4 w-4 text-amber-300 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                            </div>
                        </div>
                    </div>
                </div>

                {/* Bottom Glow Effect */}
                <div className="absolute bottom-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-amber-500 to-transparent opacity-50 group-hover:opacity-100 transition-opacity" />
            </Link>
        );
    }

    const persona = getAgentPersona(category);
    const [imageError, setImageError] = useState(false);

    // Determine if we should show image or fallback
    const showImage = imageUrl && !imageError;

    // Standard card for all other categories
    return (
        <Link href={`/articles/${id}`} className="article-card group relative flex h-full flex-col overflow-hidden rounded-xl border border-slate-800 bg-slate-900/50 transition-all duration-300 hover:-translate-y-1 hover:border-primary/50 hover:shadow-[0_0_30px_rgba(0,255,255,0.15)]">
            {/* Article Image or Category Gradient Placeholder */}
            <div className={cn(
                "relative aspect-video w-full overflow-hidden transition-transform duration-300 group-hover:scale-[1.02]",
                !showImage && `bg-gradient-to-br ${categoryGradients[category] || "from-slate-800 via-slate-700 to-slate-800"}`
            )}>
                {showImage ? (
                    /* Generated Article Image */
                    <Image
                        src={imageUrl}
                        alt={title}
                        width={320}
                        height={180}
                        quality={50}
                        className="w-full h-full object-cover"
                        sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 320px"
                        onError={() => setImageError(true)}
                    />
                ) : (
                    /* Gradient Placeholder with Pattern */
                    <>
                        {/* Abstract pattern overlay */}
                        <div className="absolute inset-0 opacity-30">
                            <div className="absolute top-1/4 left-1/4 h-32 w-32 rounded-full bg-white/10 blur-3xl" />
                            <div className="absolute bottom-1/4 right-1/4 h-24 w-24 rounded-full bg-white/10 blur-2xl" />
                        </div>
                        {/* Category icon overlay */}
                        <div className="absolute inset-0 flex items-center justify-center">
                            <span className="text-5xl opacity-20">
                                {category === 'Coding' && '💻'}
                                {category === 'Science' && '🔬'}
                                {category === 'Business' && '📊'}
                                {category === 'Research' && '📚'}
                                {category === 'China AI' && '🇨🇳'}
                                {category === 'Editorial' && '✍️'}
                                {category === 'Medical Science' && '🏥'}
                                {category === 'Insights' && '💡'}
                                {!['Coding', 'Science', 'Business', 'Research', 'China AI', 'Editorial', 'Medical Science', 'Insights'].includes(category) && '🤖'}
                            </span>
                        </div>
                    </>
                )}
            </div>

            {/* Gradient Overlay */}
            <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-transparent opacity-0 transition-opacity group-hover:opacity-100" />

            <div className="relative flex flex-1 flex-col p-5">
                {/* Header */}
                <div className="mb-4 flex items-center justify-between">
                    <span className={cn(
                        "rounded-full px-2 py-1 text-[10px] font-bold uppercase tracking-wider",
                        categoryColors[category] || "bg-slate-800 text-slate-400"
                    )}>
                        {category}
                    </span>
                    {(() => {
                        const time = relativeTime(timestamp);
                        return (
                            <div
                                className={cn(
                                    "flex items-center text-xs",
                                    time.isNew ? "text-red-400" : "text-slate-500"
                                )}
                                title={exactTime(timestamp)}
                            >
                                {time.isNew && (
                                    <span className="mr-1.5 h-2 w-2 rounded-full bg-red-500 animate-pulse" />
                                )}
                                <Clock className="mr-1 h-3 w-3" />
                                {time.text}
                            </div>
                        );
                    })()}
                </div>

                {/* Content */}
                <h3 className="mb-3 text-lg font-bold leading-tight text-white group-hover:text-primary transition-colors">
                    {title}
                </h3>
                <p className="mb-4 line-clamp-3 text-sm text-slate-400">
                    {summary}
                </p>

                {/* Footer */}
                <div className="mt-auto flex items-center justify-between border-t border-slate-800 pt-4">
                    <div className="flex items-center text-xs font-medium text-slate-300">
                        <span className="mr-2 text-base">{persona.avatar}</span>
                        {persona.signature}
                    </div>

                    <div className="flex items-center space-x-3">
                        {!hasKnowledgeGraph && (
                            <div className="flex items-center text-xs text-amber-400 bg-amber-400/10 px-1.5 py-0.5 rounded border border-amber-400/20" title="Sources not independently verified - use caution">
                                <AlertTriangle className="mr-1 h-3 w-3" />
                                <span className="hidden sm:inline">Unverified</span>
                            </div>
                        )}
                        {hasKnowledgeGraph && (
                            <div className="flex items-center text-xs text-purple-400 bg-purple-400/10 px-1.5 py-0.5 rounded border border-purple-400/20" title="Knowledge Graph Available">
                                <Brain className="mr-1 h-3 w-3" />
                                <span className="hidden sm:inline">Graph</span>
                            </div>
                        )}
                        {expertCount > 0 && (
                            <div className="flex items-center text-xs text-slate-400" title={`${expertCount} Experts discussing`}>
                                <Users className="mr-1 h-3 w-3" />
                                {expertCount}
                            </div>
                        )}
                        <ArrowUpRight className="h-4 w-4 text-slate-600 transition-transform group-hover:translate-x-1 group-hover:-translate-y-1 group-hover:text-primary" />
                    </div>
                </div>
            </div>
        </Link>
    );
}
