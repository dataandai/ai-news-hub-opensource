"use client";

import { cn } from "@/lib/utils";

interface SkeletonProps {
    className?: string;
    animate?: boolean;
}

export function Skeleton({ className, animate = true }: SkeletonProps) {
    return (
        <div
            className={cn(
                "rounded-md bg-slate-800/50",
                animate && "animate-pulse",
                className
            )}
            aria-hidden="true"
        />
    );
}

// Pre-built skeleton patterns
export function NewsCardSkeleton() {
    return (
        <div
            className="rounded-xl border border-slate-800 bg-slate-900/50 p-4 space-y-4"
            role="status"
            aria-label="Loading article"
        >
            {/* Image placeholder */}
            <Skeleton className="aspect-video w-full" />

            {/* Category and time */}
            <div className="flex items-center justify-between">
                <Skeleton className="h-6 w-20" />
                <Skeleton className="h-4 w-16" />
            </div>

            {/* Title */}
            <div className="space-y-2">
                <Skeleton className="h-6 w-full" />
                <Skeleton className="h-6 w-3/4" />
            </div>

            {/* Summary */}
            <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-2/3" />
            </div>

            {/* Author */}
            <div className="flex items-center gap-3 pt-2">
                <Skeleton className="h-8 w-8 rounded-full" />
                <div className="space-y-1">
                    <Skeleton className="h-4 w-24" />
                    <Skeleton className="h-3 w-16" />
                </div>
            </div>

            <span className="sr-only">Loading...</span>
        </div>
    );
}

export function ArticleListSkeleton({ count = 3 }: { count?: number }) {
    return (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: count }).map((_, i) => (
                <NewsCardSkeleton key={i} />
            ))}
        </div>
    );
}

export function HeroSkeleton() {
    return (
        <div
            className="rounded-2xl border border-slate-800 bg-slate-900/50 p-8"
            role="status"
            aria-label="Loading featured articles"
        >
            <Skeleton className="aspect-[21/9] w-full rounded-xl mb-6" />
            <div className="space-y-4">
                <Skeleton className="h-10 w-3/4" />
                <Skeleton className="h-6 w-full" />
                <Skeleton className="h-6 w-2/3" />
            </div>
            <span className="sr-only">Loading featured articles...</span>
        </div>
    );
}
