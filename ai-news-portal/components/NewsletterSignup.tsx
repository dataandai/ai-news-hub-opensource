"use client";

import Link from "next/link";
import { Mail, ArrowRight } from "lucide-react";

export function NewsletterSignup() {
    return (
        <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-gradient-to-br from-primary/10 via-slate-900 to-slate-950 p-8 md:p-10">
            {/* Background Pattern */}
            <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-5"></div>

            <div className="relative z-10">
                <div className="flex items-center space-x-3 mb-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/20">
                        <Mail className="h-6 w-6 text-primary" />
                    </div>
                    <div>
                        <h3 className="text-2xl font-bold text-white">AI Newsletter</h3>
                        <p className="text-sm text-slate-400">Stay ahead of the curve</p>
                    </div>
                </div>

                <p className="mb-6 text-slate-300">
                    Get the most important AI news, hand-picked by our editor, delivered to your inbox.
                    Choose from 3 topic areas: AI & Tech, Medical AI, and Science.
                </p>

                <Link
                    href="/newsletter"
                    className="group inline-flex items-center gap-2 rounded-lg bg-primary px-6 py-3 font-semibold text-black transition-all hover:bg-primary/90 hover:shadow-[0_0_20px_rgba(0,255,255,0.3)]"
                >
                    Subscribe Now
                    <ArrowRight className="h-5 w-5 transition-transform group-hover:translate-x-1" />
                </Link>

                <p className="mt-4 text-xs text-slate-500">
                    No spam, ever. Unsubscribe anytime with one click.
                </p>
            </div>
        </div>
    );
}

