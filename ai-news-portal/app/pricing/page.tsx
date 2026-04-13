"use client";

import { useState } from "react";
import { Check, Sparkles, Zap, Crown, Loader2, Shield, Brain, Lock, Eye, FileText, Users } from "lucide-react";
import Link from "next/link";
import { motion } from "framer-motion";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Plan {
    id: number;
    name: string;
    displayName: string;
    tagline: string;
    price: number;
    priceYearly?: number;
    features: string[];
    icon: typeof Zap;
    featured: boolean;
    color: string;
    gradient: string;
    borderColor: string;
    buttonStyle: string;
}

const PLANS: Plan[] = [
    {
        id: 0,
        name: "free",
        displayName: "Free",
        tagline: "Essential AI News",
        price: 0,
        features: [
            "3 weekly newsletters (Mon/Wed/Fri)",
            "AI Tech, General AI, Human+AI topics",
            "Full article archive access",
            "Community discussions",
            "Email delivery"
        ],
        icon: Users,
        featured: false,
        color: "text-slate-400",
        gradient: "from-slate-800/50 to-slate-900",
        borderColor: "border-slate-700",
        buttonStyle: "bg-slate-700 text-white hover:bg-slate-600"
    },
    {
        id: 1,
        name: "custom",
        displayName: "Custom Builder",
        tagline: "Personalized AI Intelligence",
        price: 4.99,
        priceYearly: 49,
        features: [
            "Everything in Free, plus:",
            "Choose your categories (8 topics)",
            "Personalized Saturday digest",
            "Interactive Knowledge Graphs",
            "1 custom AI research request/month",
            "Priority email support"
        ],
        icon: Zap,
        featured: true,
        color: "text-amber-400",
        gradient: "from-amber-900/30 to-slate-900",
        borderColor: "border-amber-500/50",
        buttonStyle: "bg-gradient-to-r from-amber-500 to-orange-500 text-white hover:from-amber-400 hover:to-orange-400"
    },
    {
        id: 2,
        name: "premium",
        displayName: "Grand Master",
        tagline: "Ultimate AI Research Suite",
        price: 9.99,
        priceYearly: 99,
        features: [
            "Everything in Custom Builder, plus:",
            "Exclusive editorial synthesis content",
            "PDF downloads of all articles",
            "Full agent transparency backlog",
            "5 custom AI research requests/month",
            "Early access to new features"
        ],
        icon: Crown,
        featured: false,
        color: "text-purple-400",
        gradient: "from-purple-900/30 to-slate-900",
        borderColor: "border-purple-500/50",
        buttonStyle: "bg-gradient-to-r from-purple-600 to-pink-600 text-white hover:from-purple-500 hover:to-pink-500"
    }
];

const TRUST_FEATURES = [
    {
        icon: Shield,
        title: "Anti-Hallucination Guardrails",
        description: "Every article passes rigorous quality control with source verification and fact-checking systems.",
        color: "text-green-400",
        bgColor: "bg-green-500/10"
    },
    {
        icon: Lock,
        title: "Complete Data Privacy",
        description: "Your data never leaves our secure servers. No third-party tracking, no data selling. Ever.",
        color: "text-blue-400",
        bgColor: "bg-blue-500/10"
    },
    {
        icon: Brain,
        title: "Multi-Agent Quality Control",
        description: "10+ specialized AI agents collaborate, cross-check, and validate every piece of content.",
        color: "text-purple-400",
        bgColor: "bg-purple-500/10"
    },
    {
        icon: Eye,
        title: "Full Transparency",
        description: "Premium users see exactly how articles were researched and written. Complete agent backlog access.",
        color: "text-amber-400",
        bgColor: "bg-amber-500/10"
    }
];

export default function PricingPage() {
    const [billingCycle, setBillingCycle] = useState<"monthly" | "yearly">("monthly");
    const [loadingPlan, setLoadingPlan] = useState<string | null>(null);

    const handleSubscribe = async (planId: number, planName: string) => {
        if (planName === "free") {
            // Redirect to newsletter signup
            window.location.href = "/newsletter";
            return;
        }

        setLoadingPlan(planName);

        try {
            const token = localStorage.getItem("access_token");

            if (!token) {
                window.location.href = "/login?redirect=/pricing";
                return;
            }

            const response = await fetch(`${API_URL}/api/subscriptions/checkout`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({
                    plan_id: planId,
                    billing_cycle: billingCycle
                })
            });

            if (response.status === 401) {
                localStorage.removeItem("access_token");
                alert("Session expired. Please login again.");
                window.location.href = "/login?redirect=/pricing";
                return;
            }

            if (!response.ok) {
                const error = await response.json();
                alert(error.detail || "Unable to start checkout");
                return;
            }

            const data = await response.json();
            window.location.href = data.checkout_url;

        } catch (error) {
            console.error("Checkout error:", error);
            alert("Something went wrong. Please try again.");
        } finally {
            setLoadingPlan(null);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950">
            <div className="mx-auto max-w-7xl py-16 px-4 sm:px-6 lg:px-8">

                {/* Hero Header */}
                <motion.section
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="text-center space-y-6 mb-16"
                >
                    <div className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-purple-500/20 to-pink-500/20 px-6 py-2 text-sm font-medium text-purple-300 border border-purple-500/30">
                        <Sparkles className="h-4 w-4" />
                        Trusted by AI Enthusiasts Worldwide
                    </div>
                    <h1 className="text-4xl font-extrabold tracking-tight text-white md:text-6xl">
                        AI News <span className="bg-gradient-to-r from-purple-400 via-pink-400 to-amber-400 bg-clip-text text-transparent">Without Compromise</span>
                    </h1>
                    <p className="mx-auto max-w-3xl text-xl text-slate-400">
                        Expert-quality AI journalism powered by multi-agent orchestration.
                        <span className="text-white font-medium"> No hallucinations. No data leaks. Just facts.</span>
                    </p>
                </motion.section>

                {/* Trust Badges - Above Pricing */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.1 }}
                    className="flex flex-wrap justify-center gap-4 mb-12"
                >
                    <div className="flex items-center gap-2 rounded-full bg-green-500/10 px-4 py-2 text-sm text-green-400 border border-green-500/30">
                        <Shield className="h-4 w-4" />
                        Quality Controlled
                    </div>
                    <div className="flex items-center gap-2 rounded-full bg-blue-500/10 px-4 py-2 text-sm text-blue-400 border border-blue-500/30">
                        <Lock className="h-4 w-4" />
                        GDPR Compliant
                    </div>
                    <div className="flex items-center gap-2 rounded-full bg-purple-500/10 px-4 py-2 text-sm text-purple-400 border border-purple-500/30">
                        <Brain className="h-4 w-4" />
                        Multi-Agent Verified
                    </div>
                </motion.div>

                {/* Billing Toggle */}
                <div className="flex justify-center mb-12">
                    <div className="inline-flex items-center rounded-full bg-slate-800/80 p-1.5 border border-slate-700">
                        <button
                            onClick={() => setBillingCycle("monthly")}
                            className={`rounded-full px-8 py-2.5 text-sm font-medium transition-all ${billingCycle === "monthly"
                                ? "bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-lg"
                                : "text-slate-400 hover:text-white"
                                }`}
                        >
                            Monthly
                        </button>
                        <button
                            onClick={() => setBillingCycle("yearly")}
                            className={`rounded-full px-8 py-2.5 text-sm font-medium transition-all flex items-center gap-2 ${billingCycle === "yearly"
                                ? "bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-lg"
                                : "text-slate-400 hover:text-white"
                                }`}
                        >
                            Yearly
                            <span className="rounded-full bg-green-500 px-2 py-0.5 text-xs text-white font-bold">
                                -17%
                            </span>
                        </button>
                    </div>
                </div>

                {/* Pricing Cards */}
                <motion.div
                    initial={{ opacity: 0, y: 30 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2 }}
                    className="grid gap-8 md:grid-cols-3 mb-20"
                >
                    {PLANS.map((plan, index) => {
                        const price = billingCycle === "yearly" && plan.priceYearly
                            ? plan.priceYearly
                            : plan.price;
                        const isLoading = loadingPlan === plan.name;

                        return (
                            <motion.div
                                key={plan.name}
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: 0.1 * index }}
                                className={`relative overflow-hidden rounded-3xl border-2 transition-all duration-300 ${plan.borderColor} ${plan.featured ? "scale-105 shadow-2xl shadow-amber-500/20" : "hover:scale-[1.02]"}`}
                            >
                                {/* Featured Badge */}
                                {plan.featured && (
                                    <div className="absolute top-0 left-0 right-0 bg-gradient-to-r from-amber-500 to-orange-500 py-2 text-center text-sm font-bold text-slate-900">
                                        ⭐ MOST POPULAR
                                    </div>
                                )}

                                {/* Gradient Background */}
                                <div className={`absolute inset-0 bg-gradient-to-b ${plan.gradient} opacity-50 pointer-events-none`} />

                                <div className={`relative p-8 ${plan.featured ? "pt-14" : ""}`}>
                                    {/* Plan Icon & Name */}
                                    <div className="mb-6 flex items-center gap-4">
                                        <div className={`rounded-2xl bg-slate-800/80 p-4 ${plan.color} border border-slate-700`}>
                                            <plan.icon className="h-8 w-8" />
                                        </div>
                                        <div>
                                            <h3 className="text-2xl font-bold text-white">{plan.displayName}</h3>
                                            <p className="text-sm text-slate-400">{plan.tagline}</p>
                                        </div>
                                    </div>

                                    {/* Price */}
                                    <div className="mb-8">
                                        <div className="flex items-baseline gap-2">
                                            {price === 0 ? (
                                                <span className="text-5xl font-extrabold text-white">Free</span>
                                            ) : (
                                                <>
                                                    <span className="text-5xl font-extrabold text-white">
                                                        €{price}
                                                    </span>
                                                    <span className="text-slate-400">
                                                        /{billingCycle === "yearly" ? "year" : "month"}
                                                    </span>
                                                </>
                                            )}
                                        </div>
                                        {billingCycle === "yearly" && price > 0 && (
                                            <p className="mt-2 text-sm text-green-400">
                                                That's €{(price / 12).toFixed(2)}/month
                                            </p>
                                        )}
                                    </div>

                                    {/* Features */}
                                    <ul className="mb-8 space-y-4">
                                        {plan.features.map((feature) => (
                                            <li key={feature} className="flex items-start gap-3">
                                                <Check className={`h-5 w-5 shrink-0 mt-0.5 ${plan.color}`} />
                                                <span className="text-sm text-slate-300">{feature}</span>
                                            </li>
                                        ))}
                                    </ul>

                                    {/* CTA Button */}
                                    <button
                                        onClick={() => handleSubscribe(plan.id, plan.name)}
                                        disabled={isLoading}
                                        className={`w-full rounded-xl py-4 text-center font-bold transition-all shadow-lg ${plan.buttonStyle} disabled:opacity-50`}
                                    >
                                        {isLoading ? (
                                            <span className="flex items-center justify-center gap-2">
                                                <Loader2 className="h-5 w-5 animate-spin" />
                                                Processing...
                                            </span>
                                        ) : plan.price === 0 ? "Get Started Free" : "Subscribe Now"}
                                    </button>
                                </div>
                            </motion.div>
                        );
                    })}
                </motion.div>

                {/* Trust Section - Eye-catching */}
                <motion.section
                    initial={{ opacity: 0, y: 30 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.3 }}
                    className="relative rounded-3xl border-2 border-slate-700 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-12 mb-16 overflow-hidden"
                >
                    {/* Decorative Gradient Orbs */}
                    <div className="absolute top-0 left-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl pointer-events-none" />
                    <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl pointer-events-none" />

                    <div className="relative">
                        <div className="text-center mb-12">
                            <h2 className="text-3xl font-bold text-white mb-4">
                                Why Trust <span className="text-purple-400">The AI News Hub</span>?
                            </h2>
                            <p className="text-slate-400 max-w-2xl mx-auto">
                                We've built enterprise-grade safeguards to ensure every article meets the highest standards of accuracy and privacy.
                            </p>
                        </div>

                        <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-4">
                            {TRUST_FEATURES.map((feature, index) => (
                                <motion.div
                                    key={feature.title}
                                    initial={{ opacity: 0, y: 20 }}
                                    animate={{ opacity: 1, y: 0 }}
                                    transition={{ delay: 0.4 + 0.1 * index }}
                                    className="relative group"
                                >
                                    <div className="rounded-2xl bg-slate-800/50 border border-slate-700 p-6 h-full transition-all group-hover:border-slate-600 group-hover:bg-slate-800">
                                        <div className={`mb-4 inline-flex h-14 w-14 items-center justify-center rounded-xl ${feature.bgColor} ${feature.color}`}>
                                            <feature.icon className="h-7 w-7" />
                                        </div>
                                        <h3 className="mb-2 font-bold text-white text-lg">{feature.title}</h3>
                                        <p className="text-sm text-slate-400 leading-relaxed">
                                            {feature.description}
                                        </p>
                                    </div>
                                </motion.div>
                            ))}
                        </div>
                    </div>
                </motion.section>

                {/* Privacy Highlight Banner */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.5 }}
                    className="rounded-2xl bg-gradient-to-r from-blue-900/50 via-purple-900/50 to-blue-900/50 border border-blue-500/30 p-8 mb-12 text-center"
                >
                    <div className="flex items-center justify-center gap-3 mb-4">
                        <Lock className="h-8 w-8 text-blue-400" />
                        <h3 className="text-2xl font-bold text-white">Your Privacy is Sacred</h3>
                    </div>
                    <p className="text-slate-300 max-w-3xl mx-auto text-lg">
                        Unlike other AI services, <span className="text-blue-400 font-semibold">your data never leaves our servers</span>.
                        We don't train on your preferences. We don't sell your reading habits.
                        We just deliver excellent AI journalism.
                    </p>
                </motion.div>

                {/* Back Link */}
                <div className="text-center">
                    <Link href="/" className="inline-flex items-center gap-2 text-slate-400 hover:text-purple-400 transition-colors">
                        ← Back to News Portal
                    </Link>
                </div>
            </div>
        </div>
    );
}
