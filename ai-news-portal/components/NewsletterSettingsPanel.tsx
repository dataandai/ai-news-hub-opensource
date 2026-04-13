"use client";

import { useState, useEffect } from "react";
import {
    Crown, Zap, Check, Star, Sparkles,
    Brain, FileText, Clock, Send, Loader2,
    ChevronRight, AlertCircle
} from "lucide-react";
import { cn } from "@/lib/utils";
import { motion, AnimatePresence } from "framer-motion";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Available categories for selection
const CATEGORIES = [
    { id: "Coding", name: "Coding & Development", icon: "💻", description: "Latest coding tools and frameworks" },
    { id: "Science", name: "AI Science", icon: "🔬", description: "Research breakthroughs and papers" },
    { id: "Medical AI", name: "Medical AI", icon: "🏥", description: "Healthcare and medical innovations" },
    { id: "Chemistry", name: "AI in Chemistry", icon: "⚗️", description: "Drug discovery and molecular AI" },
    { id: "arXiv", name: "arXiv Papers", icon: "📄", description: "Academic preprints and research" },
    { id: "China AI", name: "China AI News", icon: "🇨🇳", description: "Chinese AI industry updates" },
    { id: "Social Science", name: "Social Science", icon: "👥", description: "AI's societal impact" },
    { id: "Editorial", name: "Editorial Synthesis", icon: "✍️", description: "Cross-domain analysis" },
];

// Subscription tiers
const TIERS = {
    free: { name: "Free", icon: Star, color: "text-gray-400", bgColor: "bg-gray-800" },
    custom: { name: "Custom Builder", icon: Zap, color: "text-amber-400", bgColor: "bg-amber-900/20" },
    premium: { name: "Grand Master", icon: Crown, color: "text-purple-400", bgColor: "bg-purple-900/20" },
};

interface TierInfo {
    tier: string;
    tier_name: string;
    tier_features: string[];
    custom_categories: string[];
    has_knowledge_graph: boolean;
    has_pdf_download: boolean;
    has_backlog_access: boolean;
    subscription_status: string;
    agent_request: {
        status: string | null;
        topic: string | null;
        submitted_at: string | null;
        can_submit: boolean;
    };
}

interface Props {
    email: string;
    onUpgrade?: () => void;
}

export default function NewsletterSettingsPanel({ email, onUpgrade }: Props) {
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [tierInfo, setTierInfo] = useState<TierInfo | null>(null);
    const [selectedCategories, setSelectedCategories] = useState<string[]>([]);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState<string | null>(null);

    // Agent request state
    const [requestTopic, setRequestTopic] = useState("");
    const [requestDescription, setRequestDescription] = useState("");
    const [submittingRequest, setSubmittingRequest] = useState(false);

    useEffect(() => {
        fetchTierInfo();
    }, [email]);

    const fetchTierInfo = async () => {
        try {
            setLoading(true);
            const response = await fetch(`${API_URL}/api/newsletter/tier/${encodeURIComponent(email)}`);
            if (!response.ok) throw new Error("Failed to fetch tier info");
            const data = await response.json();
            setTierInfo(data);
            setSelectedCategories(data.custom_categories || []);
        } catch (err) {
            setError("Could not load your subscription info");
        } finally {
            setLoading(false);
        }
    };

    const saveCategories = async () => {
        if (!tierInfo || tierInfo.tier === "free") return;

        try {
            setSaving(true);
            setError(null);

            const response = await fetch(`${API_URL}/api/newsletter/custom-categories`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, categories: selectedCategories }),
            });

            if (!response.ok) throw new Error("Failed to save categories");

            setSuccess("Categories saved successfully!");
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            setError("Failed to save categories");
        } finally {
            setSaving(false);
        }
    };

    const submitAgentRequest = async () => {
        if (!requestTopic.trim() || !requestDescription.trim()) {
            setError("Please fill in both topic and description");
            return;
        }

        try {
            setSubmittingRequest(true);
            setError(null);

            const response = await fetch(`${API_URL}/api/newsletter/agent-request`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email,
                    topic: requestTopic,
                    description: requestDescription,
                    source_count: 3,
                }),
            });

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.detail || "Failed to submit request");
            }

            setSuccess("Research request submitted! You'll receive results in your next newsletter.");
            setRequestTopic("");
            setRequestDescription("");
            fetchTierInfo(); // Refresh to update can_submit status
        } catch (err: any) {
            setError(err.message || "Failed to submit request");
        } finally {
            setSubmittingRequest(false);
        }
    };

    const toggleCategory = (categoryId: string) => {
        setSelectedCategories(prev =>
            prev.includes(categoryId)
                ? prev.filter(c => c !== categoryId)
                : [...prev, categoryId]
        );
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center p-12">
                <Loader2 className="w-8 h-8 animate-spin text-purple-400" />
            </div>
        );
    }

    const tier = tierInfo?.tier || "free";
    const tierConfig = TIERS[tier as keyof typeof TIERS] || TIERS.free;
    const TierIcon = tierConfig.icon;

    return (
        <div className="space-y-6">
            {/* Tier Badge */}
            <div className={cn(
                "rounded-xl p-6 border",
                tierConfig.bgColor,
                tier === "premium" ? "border-purple-500/30" :
                    tier === "custom" ? "border-amber-500/30" : "border-gray-700"
            )}>
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className={cn("p-3 rounded-lg", tierConfig.bgColor)}>
                            <TierIcon className={cn("w-6 h-6", tierConfig.color)} />
                        </div>
                        <div>
                            <h3 className={cn("text-xl font-bold", tierConfig.color)}>
                                {tierConfig.name}
                            </h3>
                            <p className="text-sm text-gray-400">
                                {tierInfo?.subscription_status === "active" ? "Active subscription" : "Current tier"}
                            </p>
                        </div>
                    </div>

                    {tier === "free" && onUpgrade && (
                        <button
                            onClick={onUpgrade}
                            className="px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity flex items-center gap-2"
                        >
                            <Sparkles className="w-4 h-4" />
                            Upgrade
                        </button>
                    )}
                </div>

                {/* Features List */}
                <div className="mt-4 grid grid-cols-2 gap-2">
                    {tierInfo?.tier_features?.map((feature, i) => (
                        <div key={i} className="flex items-center gap-2 text-sm text-gray-300">
                            <Check className="w-4 h-4 text-green-400" />
                            {feature}
                        </div>
                    ))}
                </div>
            </div>

            {/* Error/Success Messages */}
            <AnimatePresence>
                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0 }}
                        className="p-4 bg-red-900/20 border border-red-500/30 rounded-lg flex items-center gap-3"
                    >
                        <AlertCircle className="w-5 h-5 text-red-400" />
                        <span className="text-red-300">{error}</span>
                    </motion.div>
                )}
                {success && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0 }}
                        className="p-4 bg-green-900/20 border border-green-500/30 rounded-lg flex items-center gap-3"
                    >
                        <Check className="w-5 h-5 text-green-400" />
                        <span className="text-green-300">{success}</span>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Category Selector (Custom/Premium only) */}
            {(tier === "custom" || tier === "premium") && (
                <div className="rounded-xl bg-gray-800/50 border border-gray-700 p-6">
                    <h3 className="text-lg font-semibold text-white mb-2 flex items-center gap-2">
                        <Brain className="w-5 h-5 text-purple-400" />
                        Your Category Preferences
                    </h3>
                    <p className="text-sm text-gray-400 mb-4">
                        Select categories to receive personalized weekly summaries
                    </p>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                        {CATEGORIES.map((cat) => (
                            <button
                                key={cat.id}
                                onClick={() => toggleCategory(cat.id)}
                                className={cn(
                                    "p-3 rounded-lg border transition-all text-left",
                                    selectedCategories.includes(cat.id)
                                        ? "bg-purple-900/30 border-purple-500/50 text-white"
                                        : "bg-gray-800/50 border-gray-700 text-gray-400 hover:border-gray-600"
                                )}
                            >
                                <span className="text-xl">{cat.icon}</span>
                                <p className="text-sm font-medium mt-1">{cat.name}</p>
                            </button>
                        ))}
                    </div>

                    <button
                        onClick={saveCategories}
                        disabled={saving}
                        className="mt-4 px-6 py-2 bg-purple-600 hover:bg-purple-700 disabled:opacity-50 rounded-lg text-white font-medium transition-colors flex items-center gap-2"
                    >
                        {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Check className="w-4 h-4" />}
                        Save Preferences
                    </button>
                </div>
            )}

            {/* Agent Request Form (Custom/Premium only) */}
            {(tier === "custom" || tier === "premium") && (
                <div className="rounded-xl bg-gray-800/50 border border-gray-700 p-6">
                    <h3 className="text-lg font-semibold text-white mb-2 flex items-center gap-2">
                        <Send className="w-5 h-5 text-amber-400" />
                        Monthly Research Request
                    </h3>

                    {tierInfo?.agent_request?.status === "pending" || tierInfo?.agent_request?.status === "processing" ? (
                        <div className="p-4 bg-amber-900/20 border border-amber-500/30 rounded-lg">
                            <div className="flex items-center gap-3">
                                <Clock className="w-5 h-5 text-amber-400 animate-pulse" />
                                <div>
                                    <p className="text-amber-300 font-medium">Request in progress</p>
                                    <p className="text-sm text-gray-400">
                                        Topic: {tierInfo?.agent_request?.topic}
                                    </p>
                                </div>
                            </div>
                        </div>
                    ) : !tierInfo?.agent_request?.can_submit ? (
                        <div className="p-4 bg-gray-800 rounded-lg">
                            <p className="text-gray-400">
                                You've used your monthly request. Next available after your billing cycle resets.
                            </p>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            <p className="text-sm text-gray-400">
                                Request a custom research report from our AI agent (1 per month)
                            </p>

                            <div>
                                <label className="block text-sm font-medium text-gray-300 mb-1">
                                    Research Topic
                                </label>
                                <input
                                    type="text"
                                    value={requestTopic}
                                    onChange={(e) => setRequestTopic(e.target.value)}
                                    placeholder="e.g., Latest developments in AI-powered drug discovery"
                                    className="w-full px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none"
                                    maxLength={200}
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-300 mb-1">
                                    Description
                                </label>
                                <textarea
                                    value={requestDescription}
                                    onChange={(e) => setRequestDescription(e.target.value)}
                                    placeholder="Describe what you want to learn about..."
                                    rows={3}
                                    className="w-full px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none resize-none"
                                    maxLength={2000}
                                />
                            </div>

                            <button
                                onClick={submitAgentRequest}
                                disabled={submittingRequest || !requestTopic.trim() || !requestDescription.trim()}
                                className="px-6 py-2 bg-gradient-to-r from-amber-500 to-orange-500 hover:opacity-90 disabled:opacity-50 rounded-lg text-white font-medium transition-opacity flex items-center gap-2"
                            >
                                {submittingRequest ? (
                                    <Loader2 className="w-4 h-4 animate-spin" />
                                ) : (
                                    <Send className="w-4 h-4" />
                                )}
                                Submit Request
                            </button>
                        </div>
                    )}
                </div>
            )}

            {/* Premium Features Highlight */}
            {tier === "premium" && (
                <div className="rounded-xl bg-gradient-to-r from-purple-900/30 to-pink-900/30 border border-purple-500/30 p-6">
                    <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                        <Crown className="w-5 h-5 text-purple-400" />
                        Premium Features
                    </h3>

                    <div className="grid md:grid-cols-3 gap-4">
                        <div className="flex items-start gap-3">
                            <FileText className="w-5 h-5 text-purple-400 mt-0.5" />
                            <div>
                                <p className="font-medium text-white">PDF Downloads</p>
                                <p className="text-sm text-gray-400">Download all content as PDF</p>
                            </div>
                        </div>
                        <div className="flex items-start gap-3">
                            <Brain className="w-5 h-5 text-purple-400 mt-0.5" />
                            <div>
                                <p className="font-medium text-white">Knowledge Graphs</p>
                                <p className="text-sm text-gray-400">Interactive visualizations</p>
                            </div>
                        </div>
                        <div className="flex items-start gap-3">
                            <Clock className="w-5 h-5 text-purple-400 mt-0.5" />
                            <div>
                                <p className="font-medium text-white">Agent Transparency</p>
                                <p className="text-sm text-gray-400">Full research backlog access</p>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Upgrade CTA for Free Tier */}
            {tier === "free" && (
                <div className="rounded-xl bg-gradient-to-r from-gray-800 to-gray-900 border border-gray-700 p-6 text-center">
                    <Sparkles className="w-10 h-10 text-purple-400 mx-auto mb-3" />
                    <h3 className="text-xl font-bold text-white mb-2">
                        Unlock Personalized AI News
                    </h3>
                    <p className="text-gray-400 mb-4">
                        Get custom category summaries, monthly research requests, and more
                    </p>
                    <button
                        onClick={onUpgrade}
                        className="px-6 py-3 bg-gradient-to-r from-purple-600 to-pink-600 rounded-lg text-white font-bold hover:opacity-90 transition-opacity"
                    >
                        View Plans
                    </button>
                </div>
            )}
        </div>
    );
}
