"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { CheckCircle2, Loader2, ArrowRight, Sparkles } from "lucide-react";
import Link from "next/link";

export default function SubscriptionSuccessPage() {
    const searchParams = useSearchParams();
    const sessionId = searchParams.get("session_id");
    const [status, setStatus] = useState<"loading" | "success" | "error">("loading");

    useEffect(() => {
        // Simulate verification delay
        const timer = setTimeout(() => {
            if (sessionId) {
                setStatus("success");
            } else {
                setStatus("error");
            }
        }, 1500);

        return () => clearTimeout(timer);
    }, [sessionId]);

    if (status === "loading") {
        return (
            <div className="flex min-h-[60vh] items-center justify-center">
                <div className="text-center space-y-4">
                    <Loader2 className="h-12 w-12 animate-spin text-primary mx-auto" />
                    <p className="text-xl text-slate-300">Verifying your subscription...</p>
                </div>
            </div>
        );
    }

    if (status === "error") {
        return (
            <div className="flex min-h-[60vh] items-center justify-center">
                <div className="text-center space-y-4 max-w-md">
                    <div className="mx-auto h-16 w-16 rounded-full bg-red-500/20 flex items-center justify-center">
                        <span className="text-3xl">❌</span>
                    </div>
                    <h1 className="text-2xl font-bold text-white">Something went wrong</h1>
                    <p className="text-slate-400">
                        We couldn't verify your subscription. If you were charged, please contact support.
                    </p>
                    <Link
                        href="/pricing"
                        className="inline-flex items-center gap-2 text-primary hover:text-primary/80"
                    >
                        ← Back to Pricing
                    </Link>
                </div>
            </div>
        );
    }

    return (
        <div className="flex min-h-[60vh] items-center justify-center px-4">
            <div className="text-center space-y-8 max-w-lg">
                {/* Success Animation */}
                <div className="relative">
                    <div className="mx-auto h-24 w-24 rounded-full bg-gradient-to-r from-green-500 to-emerald-600 flex items-center justify-center shadow-lg shadow-green-500/30 animate-pulse">
                        <CheckCircle2 className="h-12 w-12 text-white" />
                    </div>
                    <div className="absolute inset-0 rounded-full bg-green-500/20 animate-ping" />
                </div>

                {/* Message */}
                <div className="space-y-4">
                    <h1 className="text-4xl font-extrabold text-white">
                        Welcome to <span className="text-primary">Grand Master</span>! 🎉
                    </h1>
                    <p className="text-xl text-slate-300">
                        Your subscription is now active. You're ready to generate expert AI articles.
                    </p>
                </div>

                {/* What's Next */}
                <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 text-left space-y-4">
                    <h2 className="font-bold text-white flex items-center gap-2">
                        <Sparkles className="h-5 w-5 text-primary" />
                        What's Next?
                    </h2>
                    <ul className="space-y-3 text-sm text-slate-300">
                        <li className="flex items-start gap-3">
                            <span className="flex h-6 w-6 shrink-0 rounded-full bg-primary/20 text-primary items-center justify-center text-xs font-bold">1</span>
                            <span>Go to your dashboard to generate your first article</span>
                        </li>
                        <li className="flex items-start gap-3">
                            <span className="flex h-6 w-6 shrink-0 rounded-full bg-primary/20 text-primary items-center justify-center text-xs font-bold">2</span>
                            <span>Choose a topic and let our AI agents do the research</span>
                        </li>
                        <li className="flex items-start gap-3">
                            <span className="flex h-6 w-6 shrink-0 rounded-full bg-primary/20 text-primary items-center justify-center text-xs font-bold">3</span>
                            <span>Review, edit, and publish your expert article</span>
                        </li>
                    </ul>
                </div>

                {/* CTA */}
                <Link
                    href="/dashboard"
                    className="inline-flex items-center gap-2 rounded-xl bg-primary px-8 py-4 font-semibold text-slate-900 hover:bg-primary/90 transition-all"
                >
                    Go to Dashboard
                    <ArrowRight className="h-5 w-5" />
                </Link>

                {/* Session ID for debugging */}
                {sessionId && (
                    <p className="text-xs text-slate-500">
                        Session: {sessionId.slice(0, 20)}...
                    </p>
                )}
            </div>
        </div>
    );
}
