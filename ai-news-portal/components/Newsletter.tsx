"use client";

import { useState } from "react";
import { Mail, ArrowRight, CheckCircle2 } from "lucide-react";
import { trackEvent } from "./Analytics";

export function Newsletter() {
    const [email, setEmail] = useState("");
    const [status, setStatus] = useState<"idle" | "loading" | "success">("idle");

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        setStatus("loading");
        // Track event
        trackEvent("Newsletter Signup", { email_domain: email.split('@')[1] });
        // Simulate API call
        setTimeout(() => {
            setStatus("success");
            setEmail("");
        }, 1500);
    };

    if (status === "success") {
        return (
            <div className="rounded-2xl bg-gradient-to-r from-primary/20 to-blue-600/20 p-8 text-center border border-primary/20">
                <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-green-500/20 text-green-400">
                    <CheckCircle2 className="h-6 w-6" />
                </div>
                <h3 className="text-xl font-bold text-white">You're subscribed!</h3>
                <p className="mt-2 text-slate-400">Keep an eye on your inbox for the latest AI insights.</p>
                <button
                    onClick={() => setStatus("idle")}
                    className="mt-4 text-sm text-primary hover:underline"
                >
                    Subscribe another email
                </button>
            </div>
        );
    }

    return (
        <div className="relative overflow-hidden rounded-2xl bg-slate-900 border border-slate-800 p-8 md:p-12">
            <div className="absolute top-0 right-0 -mt-10 -mr-10 h-64 w-64 rounded-full bg-primary/5 blur-3xl" />
            <div className="absolute bottom-0 left-0 -mb-10 -ml-10 h-64 w-64 rounded-full bg-blue-600/5 blur-3xl" />

            <div className="relative z-10 grid gap-8 md:grid-cols-2 md:items-center">
                <div>
                    <h2 className="mb-2 text-2xl font-bold text-white md:text-3xl">
                        Stay ahead of the curve.
                    </h2>
                    <p className="text-slate-400">
                        Get the most important AI news, research breakdowns, and strategic insights delivered to your inbox weekly. No spam, just intelligence.
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="flex flex-col gap-3 sm:flex-row">
                    <div className="relative flex-1">
                        <Mail className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-500" />
                        <input
                            type="email"
                            placeholder="Enter your email address"
                            required
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            className="w-full rounded-lg border border-slate-700 bg-slate-800 py-3 pl-10 pr-4 text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                        />
                    </div>
                    <button
                        type="submit"
                        disabled={status === "loading"}
                        className="flex items-center justify-center space-x-2 rounded-lg bg-primary px-6 py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-70"
                    >
                        <span>{status === "loading" ? "Joining..." : "Subscribe"}</span>
                        {!status && <ArrowRight className="h-4 w-4" />}
                    </button>
                </form>
            </div>
        </div>
    );
}
