"use client";

import { useState, useEffect } from "react";
import {
    History, ChevronDown, ChevronRight,
    Search, Clock, ExternalLink, Loader2
} from "lucide-react";
import { cn } from "@/lib/utils";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface BacklogStep {
    timestamp: string;
    action: string;
    tool: string | null;
    params: Record<string, any> | null;
    result_preview: string | null;
}

interface BacklogSource {
    url: string | null;
    title: string | null;
    type: string;
}

interface Backlog {
    session_id: string;
    topic: string;
    goal: string;
    started_at: string;
    completed_at: string;
    execution_seconds: number;
    steps: BacklogStep[];
    sources: BacklogSource[];
    final_title: string | null;
}

interface Props {
    email: string;
    isPremium?: boolean;
}

export default function BacklogViewer({ email, isPremium = false }: Props) {
    const [backlogs, setBacklogs] = useState<Backlog[]>([]);
    const [loading, setLoading] = useState(true);
    const [expandedId, setExpandedId] = useState<string | null>(null);

    useEffect(() => {
        fetchBacklogs();
    }, [email]);

    const fetchBacklogs = async () => {
        try {
            setLoading(true);
            const response = await fetch(
                `${API_URL}/api/newsletter/backlogs/${encodeURIComponent(email)}`
            );
            if (!response.ok) throw new Error("Failed to fetch");
            const data = await response.json();
            setBacklogs(data.backlogs || []);
        } catch (err) {
            console.error("Failed to load backlogs:", err);
        } finally {
            setLoading(false);
        }
    };

    const formatDuration = (seconds: number) => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;
    };

    const formatTime = (dateStr: string) => {
        return new Date(dateStr).toLocaleString("en-US", {
            month: "short",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        });
    };

    if (!isPremium) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 text-center">
                <History className="w-10 h-10 text-slate-600 mx-auto mb-3" />
                <h4 className="font-bold text-white mb-1">Agent Backlog</h4>
                <p className="text-sm text-slate-400 mb-3">
                    See the full research process and sources consulted by the AI agent.
                </p>
                <span className="px-3 py-1 bg-amber-500/20 text-amber-400 rounded-full text-xs font-bold">
                    Premium Feature
                </span>
            </div>
        );
    }

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-8 text-center">
                <Loader2 className="w-8 h-8 animate-spin text-primary mx-auto" />
            </div>
        );
    }

    if (backlogs.length === 0) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 text-center">
                <History className="w-10 h-10 text-slate-600 mx-auto mb-3" />
                <h4 className="font-bold text-white mb-1">No Backlogs Yet</h4>
                <p className="text-sm text-slate-400">
                    Research backlogs will appear here after you submit AI requests.
                </p>
            </div>
        );
    }

    return (
        <div className="space-y-3">
            {backlogs.map((backlog) => (
                <div
                    key={backlog.session_id}
                    className="rounded-xl border border-slate-800 bg-slate-900/50 overflow-hidden"
                >
                    {/* Header - Clickable */}
                    <button
                        onClick={() => setExpandedId(
                            expandedId === backlog.session_id ? null : backlog.session_id
                        )}
                        className="w-full p-4 flex items-center justify-between hover:bg-slate-800/50 transition-colors"
                    >
                        <div className="flex items-center gap-3 text-left">
                            <History className="w-5 h-5 text-purple-400" />
                            <div>
                                <h4 className="font-bold text-white text-sm">
                                    {backlog.final_title || backlog.topic}
                                </h4>
                                <div className="flex items-center gap-3 text-xs text-slate-400 mt-1">
                                    <span className="flex items-center gap-1">
                                        <Clock className="w-3 h-3" />
                                        {formatTime(backlog.started_at)}
                                    </span>
                                    <span>•</span>
                                    <span>{formatDuration(backlog.execution_seconds)}</span>
                                    <span>•</span>
                                    <span>{backlog.steps.length} steps</span>
                                </div>
                            </div>
                        </div>
                        {expandedId === backlog.session_id ? (
                            <ChevronDown className="w-5 h-5 text-slate-400" />
                        ) : (
                            <ChevronRight className="w-5 h-5 text-slate-400" />
                        )}
                    </button>

                    {/* Expanded Content */}
                    {expandedId === backlog.session_id && (
                        <div className="border-t border-slate-800 p-4 space-y-4">
                            {/* Goal */}
                            <div className="p-3 rounded-lg bg-slate-800/50">
                                <h5 className="text-xs font-bold text-slate-400 uppercase mb-1">Goal</h5>
                                <p className="text-sm text-white">{backlog.goal}</p>
                            </div>

                            {/* Sources */}
                            {backlog.sources.length > 0 && (
                                <div>
                                    <h5 className="text-xs font-bold text-slate-400 uppercase mb-2">
                                        Sources Consulted ({backlog.sources.length})
                                    </h5>
                                    <div className="space-y-1 max-h-40 overflow-y-auto">
                                        {backlog.sources.slice(0, 10).map((source, idx) => (
                                            <div
                                                key={idx}
                                                className="flex items-center gap-2 text-xs text-slate-300 p-2 rounded bg-slate-800/30"
                                            >
                                                <Search className="w-3 h-3 text-green-400 flex-shrink-0" />
                                                {source.url ? (
                                                    <a
                                                        href={source.url}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        className="hover:text-primary truncate flex items-center gap-1"
                                                    >
                                                        {source.title || source.url.slice(0, 50)}
                                                        <ExternalLink className="w-3 h-3" />
                                                    </a>
                                                ) : (
                                                    <span className="truncate">{source.title || "Unknown source"}</span>
                                                )}
                                            </div>
                                        ))}
                                        {backlog.sources.length > 10 && (
                                            <p className="text-xs text-slate-500 pl-2">
                                                +{backlog.sources.length - 10} more sources...
                                            </p>
                                        )}
                                    </div>
                                </div>
                            )}

                            {/* Steps Timeline */}
                            <div>
                                <h5 className="text-xs font-bold text-slate-400 uppercase mb-2">
                                    Execution Steps
                                </h5>
                                <div className="space-y-2 max-h-60 overflow-y-auto pr-2">
                                    {backlog.steps.map((step, idx) => (
                                        <div
                                            key={idx}
                                            className="flex items-start gap-2 text-xs"
                                        >
                                            <div className="w-5 h-5 rounded-full bg-slate-800 flex items-center justify-center flex-shrink-0 mt-0.5">
                                                <span className="text-slate-400">{idx + 1}</span>
                                            </div>
                                            <div className="flex-1">
                                                <div className="flex items-center gap-2">
                                                    <span className={cn(
                                                        "px-1.5 py-0.5 rounded text-[10px] font-bold",
                                                        step.action === "search" && "bg-blue-500/20 text-blue-400",
                                                        step.action === "read" && "bg-green-500/20 text-green-400",
                                                        step.action === "analyze" && "bg-purple-500/20 text-purple-400",
                                                        !["search", "read", "analyze"].includes(step.action) && "bg-slate-700 text-slate-300"
                                                    )}>
                                                        {step.action}
                                                    </span>
                                                    {step.tool && (
                                                        <span className="text-slate-500">{step.tool}</span>
                                                    )}
                                                </div>
                                                {step.result_preview && (
                                                    <p className="text-slate-400 mt-1 line-clamp-2">
                                                        {step.result_preview}
                                                    </p>
                                                )}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            ))}
        </div>
    );
}
