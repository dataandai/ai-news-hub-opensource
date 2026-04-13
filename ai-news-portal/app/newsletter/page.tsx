"use client";

import { NewsletterSignupEnhanced } from "@/components/NewsletterSignupEnhanced";
import Link from "next/link";
import { ArrowLeft, Mail, Settings } from "lucide-react";

export default function NewsletterPage() {
    return (
        <div className="min-h-screen bg-slate-950 text-white">
            <div className="max-w-3xl mx-auto px-4 py-12">
                {/* Header */}
                <Link href="/" className="inline-flex items-center text-slate-400 hover:text-white mb-8">
                    <ArrowLeft className="h-4 w-4 mr-2" />
                    Back to Home
                </Link>

                <div className="text-center mb-12">
                    <div className="flex justify-center mb-4">
                        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/20">
                            <Mail className="h-8 w-8 text-primary" />
                        </div>
                    </div>
                    <h1 className="text-4xl font-bold mb-4">AI Newsletter</h1>
                    <p className="text-xl text-slate-400 max-w-xl mx-auto">
                        Stay ahead with weekly AI insights. Hand-picked news, delivered to your inbox.
                    </p>
                </div>

                {/* Enhanced Signup Form */}
                <NewsletterSignupEnhanced />

                {/* Features */}
                <div className="mt-12 grid gap-6 md:grid-cols-3">
                    <div className="p-6 rounded-xl bg-slate-900/50 border border-slate-800">
                        <div className="text-3xl mb-3">🤖</div>
                        <h3 className="font-semibold mb-2">AI-Curated</h3>
                        <p className="text-sm text-slate-400">
                            Our AI agents scan hundreds of sources to bring you the most relevant news.
                        </p>
                    </div>
                    <div className="p-6 rounded-xl bg-slate-900/50 border border-slate-800">
                        <div className="text-3xl mb-3">🎯</div>
                        <h3 className="font-semibold mb-2">Topic Focused</h3>
                        <p className="text-sm text-slate-400">
                            Choose your interests: Tech, General AI, or AI & Human perspectives.
                        </p>
                    </div>
                    <div className="p-6 rounded-xl bg-slate-900/50 border border-slate-800">
                        <div className="text-3xl mb-3">🔒</div>
                        <h3 className="font-semibold mb-2">GDPR Compliant</h3>
                        <p className="text-sm text-slate-400">
                            Your data is secure. Unsubscribe anytime with one click.
                        </p>
                    </div>
                </div>

                {/* Manage Link */}
                <div className="mt-12 text-center">
                    <Link
                        href="/newsletter/preferences"
                        className="inline-flex items-center gap-2 text-primary hover:underline"
                    >
                        <Settings className="h-4 w-4" />
                        Already subscribed? Manage your preferences
                    </Link>
                </div>
            </div>
        </div>
    );
}
