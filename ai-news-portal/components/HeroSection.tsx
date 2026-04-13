"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import Image from "next/image";
import { ArrowRight, Clock, User, ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { relativeTime, exactTime } from "@/utils/timeUtils";
import { motion, AnimatePresence } from "framer-motion";

interface HeroArticle {
    id: number;
    title: string;
    summary: string;
    category: string;
    source: string;
    timestamp: string;
    featured?: number;
    image_url?: string;
}

interface HeroSectionProps {
    articles: HeroArticle[];
    autoRotateInterval?: number; // ms, default 8000
}

// Color gradients for background animation
const categoryGradients: Record<string, string> = {
    'research': 'from-purple-500/30 via-blue-500/20 to-indigo-500/30',
    'business': 'from-emerald-500/30 via-teal-500/20 to-green-500/30',
    'editorial': 'from-amber-500/30 via-orange-500/20 to-rose-500/30',
    'medical science': 'from-rose-500/30 via-red-500/20 to-pink-500/30',
    'science': 'from-blue-500/30 via-indigo-500/20 to-purple-500/30',
    'coding': 'from-green-500/30 via-emerald-500/20 to-cyan-500/30',
    'editorial synthesis': 'from-amber-500/30 via-orange-500/20 to-yellow-500/30',
    'default': 'from-cyan-500/30 via-blue-500/20 to-purple-500/30',
};

export function HeroSection({ articles, autoRotateInterval = 8000 }: HeroSectionProps) {
    const [currentIndex, setCurrentIndex] = useState(0);
    const [isPaused, setIsPaused] = useState(false);

    // Take max 3 articles for carousel
    const heroArticles = articles?.slice(0, 3) || [];
    const hasMultiple = heroArticles.length > 1;

    // Get current article (with fallback)
    const article = heroArticles[currentIndex] || heroArticles[0];

    // Navigation functions
    const goToNext = useCallback(() => {
        if (heroArticles.length > 1) {
            setCurrentIndex((prev) => (prev + 1) % heroArticles.length);
        }
    }, [heroArticles.length]);

    const goToPrev = useCallback(() => {
        if (heroArticles.length > 1) {
            setCurrentIndex((prev) => (prev - 1 + heroArticles.length) % heroArticles.length);
        }
    }, [heroArticles.length]);

    // Auto-rotate effect - MUST be after all hooks
    useEffect(() => {
        if (isPaused || !hasMultiple) return;

        const timer = setInterval(() => {
            setCurrentIndex((prev) => (prev + 1) % heroArticles.length);
        }, autoRotateInterval);

        return () => clearInterval(timer);
    }, [isPaused, hasMultiple, heroArticles.length, autoRotateInterval]);

    // Image error state for fallback
    const [heroImageError, setHeroImageError] = useState(false);

    // Reset image error when article changes
    useEffect(() => {
        setHeroImageError(false);
    }, [currentIndex]);

    // Early return after all hooks
    if (!article || heroArticles.length === 0) {
        return null;
    }

    const gradient = categoryGradients[article.category?.toLowerCase()] || categoryGradients.default;

    return (
        <section
            className="relative mb-12 overflow-hidden rounded-2xl border border-slate-800 bg-slate-900 group"
            onMouseEnter={() => setIsPaused(true)}
            onMouseLeave={() => setIsPaused(false)}
        >
            {/* Animated Background Gradient */}
            <AnimatePresence mode="wait">
                <motion.div
                    key={`bg-${currentIndex}`}
                    initial={{ opacity: 0, scale: 1.1 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                    transition={{ duration: 0.7, ease: "easeInOut" }}
                    className={cn(
                        "absolute inset-0 bg-gradient-to-br",
                        gradient
                    )}
                />
            </AnimatePresence>

            {/* Animated glow effect */}
            <motion.div
                key={`glow-${currentIndex}`}
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.6 }}
                transition={{ duration: 1 }}
                className="absolute inset-0 bg-gradient-to-t from-slate-900 via-transparent to-transparent"
            />

            {/* Article Content */}
            <AnimatePresence mode="wait">
                <motion.div
                    key={article.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -20 }}
                    transition={{ duration: 0.5, ease: "easeOut" }}
                    className="relative z-10 grid gap-8 p-8 md:grid-cols-2 lg:p-12"
                >
                    <div className="flex flex-col justify-center space-y-6">
                        <div className="flex items-center space-x-3">
                            {/* Category badge with glow */}
                            <span className="rounded-full bg-primary/20 px-3 py-1 text-xs font-bold uppercase tracking-wider text-primary shadow-lg shadow-primary/20">
                                {article.category || "Breaking News"}
                            </span>
                            {/* Timestamp with pulse for new */}
                            {(() => {
                                const time = relativeTime(article.timestamp);
                                return (
                                    <span
                                        className={cn(
                                            "flex items-center text-xs",
                                            time.isNew ? "text-red-400" : "text-slate-400"
                                        )}
                                        title={exactTime(article.timestamp)}
                                    >
                                        {time.isNew && (
                                            <span className="mr-1.5 h-2 w-2 rounded-full bg-red-500 animate-pulse" />
                                        )}
                                        <Clock className="mr-1 h-3 w-3" />
                                        {time.text}
                                    </span>
                                );
                            })()}
                        </div>

                        <Link href={`/articles/${article.id}`} className="group/title">
                            <h1 className="text-3xl md:text-4xl lg:text-5xl font-extrabold leading-tight text-white transition-all duration-300 group-hover/title:text-primary">
                                {article.title}
                            </h1>
                        </Link>

                        <p className="line-clamp-3 text-lg text-slate-300">
                            {article.summary?.split('\n')[0] || ""}
                        </p>

                        <div className="flex items-center justify-between pt-4">
                            <div className="flex items-center space-x-2 text-sm text-slate-400">
                                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-800 border border-slate-700">
                                    <User className="h-4 w-4" />
                                </div>
                                <span>By <span className="font-medium text-slate-200">{article.source}</span></span>
                            </div>

                            <Link
                                href={`/articles/${article.id}`}
                                className="flex items-center space-x-2 rounded-lg bg-primary px-6 py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 hover:scale-105 shadow-lg shadow-primary/30"
                            >
                                <span>Read Full Story</span>
                                <ArrowRight className="h-4 w-4" />
                            </Link>
                        </div>
                    </div>

                    {/* Article Image or Visual placeholder */}
                    <motion.div
                        initial={{ opacity: 0, x: 30 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ duration: 0.6, delay: 0.2 }}
                        className="relative hidden min-h-[300px] overflow-hidden rounded-xl bg-slate-800/50 md:block border border-slate-700/50"
                    >
                        {article.image_url && !heroImageError ? (
                            /* Actual generated article image */
                            <>
                                <Image
                                    src={article.image_url.startsWith('http') ? article.image_url : `https://theainewshub.com${article.image_url}`}
                                    alt={article.title}
                                    fill
                                    priority
                                    quality={50}
                                    sizes="(max-width: 640px) 50vw, (max-width: 1024px) 40vw, 400px"
                                    className="object-cover"
                                    loading="eager"
                                    onError={() => setHeroImageError(true)}
                                />
                                <div className="absolute inset-0 bg-gradient-to-t from-slate-900/80 to-transparent" />
                            </>
                        ) : (
                            /* Gradient placeholder when no image */
                            <>
                                <div className={cn("absolute inset-0 bg-gradient-to-br opacity-50", gradient)} />
                                <div className="absolute inset-0 flex items-center justify-center">
                                    <div className="text-center">
                                        <motion.div
                                            animate={{ rotate: 360 }}
                                            transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                                            className="mx-auto mb-4 h-20 w-20 rounded-full bg-gradient-to-br from-primary/30 to-cyan-500/30 flex items-center justify-center border border-primary/30"
                                        >
                                            <span className="text-3xl font-bold text-primary">AI</span>
                                        </motion.div>
                                        <p className="text-sm font-medium uppercase tracking-widest text-slate-400">Generated Visual</p>
                                    </div>
                                </div>
                                <div className="absolute inset-0 bg-gradient-to-t from-slate-900/80 to-transparent" />
                            </>
                        )}
                    </motion.div>
                </motion.div>
            </AnimatePresence>

            {/* Navigation Controls - Only show if multiple articles */}
            {hasMultiple && (
                <>
                    {/* Progress dots */}
                    <div className="absolute bottom-4 left-1/2 -translate-x-1/2 z-20 flex items-center space-x-2">
                        {heroArticles.map((_, idx) => (
                            <button
                                key={idx}
                                onClick={() => setCurrentIndex(idx)}
                                className={cn(
                                    "min-h-[44px] min-w-[44px] flex items-center justify-center",
                                )}
                                aria-label={`Go to article ${idx + 1}`}
                            >
                                <span className={cn(
                                    "h-3 rounded-full transition-all duration-500",
                                    idx === currentIndex
                                        ? "w-8 bg-primary shadow-lg shadow-primary/50"
                                        : "w-3 bg-slate-600 hover:bg-slate-500"
                                )} />
                            </button>
                        ))}
                    </div>

                    {/* Auto-rotate indicator */}
                    {!isPaused && (
                        <motion.div
                            key={`progress-${currentIndex}`}
                            className="absolute bottom-0 left-0 h-1 bg-gradient-to-r from-primary to-cyan-400"
                            initial={{ width: "0%" }}
                            animate={{ width: "100%" }}
                            transition={{ duration: autoRotateInterval / 1000, ease: "linear" }}
                        />
                    )}

                    {/* Arrow buttons - visible on hover */}
                    <button
                        onClick={goToPrev}
                        className="absolute left-4 top-1/2 -translate-y-1/2 z-20 p-3 rounded-full bg-slate-900/80 border border-slate-700 text-slate-400 hover:text-white hover:bg-slate-800 hover:border-primary/50 transition-all opacity-0 group-hover:opacity-100"
                        aria-label="Previous article"
                    >
                        <ChevronLeft className="h-5 w-5" />
                    </button>
                    <button
                        onClick={goToNext}
                        className="absolute right-4 top-1/2 -translate-y-1/2 z-20 p-3 rounded-full bg-slate-900/80 border border-slate-700 text-slate-400 hover:text-white hover:bg-slate-800 hover:border-primary/50 transition-all opacity-0 group-hover:opacity-100"
                        aria-label="Next article"
                    >
                        <ChevronRight className="h-5 w-5" />
                    </button>
                </>
            )}
        </section>
    );
}
