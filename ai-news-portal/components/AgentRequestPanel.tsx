"use client";

import { useState } from "react";
import { Send, Clock, Check, AlertCircle, Loader2, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface AgentRequestStatus {
    status: string | null;  // pending, processing, completed, null
    topic: string | null;
    submitted_at: string | null;
    can_submit: boolean;
}

interface Props {
    email: string;
    requestStatus: AgentRequestStatus;
    onSubmit?: () => void;
    isPremium?: boolean;
}

export default function AgentRequestPanel({ email, requestStatus, onSubmit, isPremium = false }: Props) {
    const [topic, setTopic] = useState("");
    const [description, setDescription] = useState("");
    const [sourceCount, setSourceCount] = useState<number>(3);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState(false);

    const submitRequest = async () => {
        if (!topic.trim() || !description.trim()) {
            setError("Please fill in both topic and description");
            return;
        }

        try {
            setSubmitting(true);
            setError(null);

            const response = await fetch(`${API_URL}/api/newsletter/agent-request`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email,
                    topic: topic.trim(),
                    description: description.trim(),
                    source_count: sourceCount,
                }),
            });

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.detail || "Failed to submit request");
            }

            setSuccess(true);
            setTopic("");
            setDescription("");
            onSubmit?.();
        } catch (err: any) {
            setError(err.message || "Failed to submit request");
        } finally {
            setSubmitting(false);
        }
    };

    // Request already in progress
    if (requestStatus.status === "pending" || requestStatus.status === "processing") {
        return (
            <div className="rounded-xl border border-amber-500/30 bg-amber-500/5 p-6">
                <div className="flex items-start gap-4">
                    <div className="p-3 rounded-xl bg-amber-500/20">
                        <Clock className="w-6 h-6 text-amber-400 animate-pulse" />
                    </div>
                    <div className="flex-1">
                        <h3 className="font-bold text-white mb-1">Research in Progress</h3>
                        <p className="text-amber-300 text-sm mb-2">
                            Topic: <span className="font-medium">{requestStatus.topic}</span>
                        </p>
                        <p className="text-slate-400 text-xs">
                            Our AI agent is researching your topic. Results will appear in your Generated Content section
                            and in your next newsletter.
                        </p>
                        <div className="mt-4 flex items-center gap-2 text-xs text-slate-500">
                            <Loader2 className="w-3 h-3 animate-spin" />
                            Status: {requestStatus.status === "pending" ? "Queued" : "Processing"}
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    // Request completed this month - show success and disable
    if (requestStatus.status === "completed" && !requestStatus.can_submit) {
        return (
            <div className="rounded-xl border border-green-500/30 bg-green-500/5 p-6">
                <div className="flex items-start gap-4">
                    <div className="p-3 rounded-xl bg-green-500/20">
                        <Check className="w-6 h-6 text-green-400" />
                    </div>
                    <div className="flex-1">
                        <h3 className="font-bold text-white mb-1">Research Completed</h3>
                        <p className="text-green-300 text-sm mb-2">
                            Your article on "{requestStatus.topic}" has been generated!
                        </p>
                        <p className="text-slate-400 text-xs">
                            Check the Generated Content section below. Your next request will be available after your
                            billing cycle resets.
                        </p>
                    </div>
                </div>
            </div>
        );
    }

    // Success message after submitting
    if (success) {
        return (
            <div className="rounded-xl border border-green-500/30 bg-green-500/5 p-6 text-center">
                <Check className="w-12 h-12 text-green-400 mx-auto mb-3" />
                <h3 className="font-bold text-white mb-2">Request Submitted!</h3>
                <p className="text-slate-400 text-sm">
                    Our AI agent will start researching your topic. Results typically arrive within 24 hours.
                </p>
            </div>
        );
    }

    // Empty form - can submit
    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="flex items-center gap-3 mb-4">
                <div className="p-2 rounded-lg bg-gradient-to-r from-amber-500/20 to-orange-500/20">
                    <Sparkles className="w-5 h-5 text-amber-400" />
                </div>
                <div>
                    <h3 className="font-bold text-white">AI Research Request</h3>
                    <p className="text-xs text-slate-400">1 request per month • Powered by Grand Master Agent</p>
                </div>
            </div>

            {error && (
                <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-sm flex items-center gap-2">
                    <AlertCircle className="w-4 h-4" />
                    {error}
                </div>
            )}

            <div className="space-y-4">
                {/* Topic Input */}
                <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1.5">
                        Research Topic
                    </label>
                    <input
                        type="text"
                        value={topic}
                        onChange={(e) => setTopic(e.target.value)}
                        placeholder="e.g., Latest developments in AI-powered drug discovery"
                        className="w-full px-4 py-2.5 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all"
                        maxLength={200}
                    />
                </div>

                {/* Description / Custom Prompt */}
                <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1.5">
                        Your Instructions (Custom Prompt)
                    </label>
                    <textarea
                        value={description}
                        onChange={(e) => setDescription(e.target.value)}
                        placeholder="Describe what you want to learn about. Be specific about aspects, time range, or particular focus areas..."
                        rows={4}
                        className="w-full px-4 py-2.5 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all resize-none"
                        maxLength={2000}
                    />
                    <p className="mt-1 text-xs text-slate-500">{description.length}/2000</p>
                </div>

                {/* Source Count */}
                <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1.5">
                        Minimum Sources
                    </label>
                    <div className="flex gap-2">
                        {[
                            { value: 3, label: "1-3 sources" },
                            { value: 5, label: "3-5 sources" },
                            { value: 7, label: "5+ sources" },
                        ].map((option) => (
                            <button
                                key={option.value}
                                onClick={() => setSourceCount(option.value)}
                                className={cn(
                                    "flex-1 py-2 px-3 rounded-lg text-sm font-medium transition-all",
                                    sourceCount === option.value
                                        ? "bg-primary/20 text-primary border border-primary/30"
                                        : "bg-slate-800 text-slate-400 border border-slate-700 hover:border-slate-600"
                                )}
                            >
                                {option.label}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Submit Button */}
                <button
                    onClick={submitRequest}
                    disabled={submitting || !topic.trim() || !description.trim()}
                    className={cn(
                        "w-full py-3 rounded-lg font-bold text-white transition-all flex items-center justify-center gap-2",
                        submitting || !topic.trim() || !description.trim()
                            ? "bg-slate-700 cursor-not-allowed"
                            : "bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600"
                    )}
                >
                    {submitting ? (
                        <>
                            <Loader2 className="w-4 h-4 animate-spin" />
                            Submitting...
                        </>
                    ) : (
                        <>
                            <Send className="w-4 h-4" />
                            Submit Research Request
                        </>
                    )}
                </button>
            </div>
        </div>
    );
}
