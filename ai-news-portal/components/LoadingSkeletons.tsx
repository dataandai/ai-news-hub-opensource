export function ArticleCardSkeleton() {
    return (
        <div className="animate-pulse rounded-xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 h-4 w-20 rounded bg-slate-800"></div>
            <div className="mb-4 h-6 w-full rounded bg-slate-800"></div>
            <div className="mb-4 h-4 w-full rounded bg-slate-800"></div>
            <div className="h-4 w-3/4 rounded bg-slate-800"></div>
        </div>
    );
}

export function ArticleGridSkeleton() {
    return (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {Array.from({ length: 8 }).map((_, i) => (
                <ArticleCardSkeleton key={i} />
            ))}
        </div>
    );
}
