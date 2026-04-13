"use client";

import { useState, useEffect, useCallback } from "react";
import { Power, Pause, Play, RefreshCw, Clock, ChevronDown, ChevronUp } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface SchedulerJob {
    id: string;
    name: string;
    next_run: string | null;
    trigger: string;
    enabled: boolean;
}

interface SchedulerStatus {
    jobs: SchedulerJob[];
    total_jobs: number;
    scheduler_running: boolean;
    scheduler_paused: boolean;
    disabled_agents: string[];
}

// Agent display names
const AGENT_NAMES: Record<string, string> = {
    "science_agent": "🔬 Science",
    "chemistry_agent": "🧪 Chemistry",
    "coding_agent": "💻 Coding",
    "arxiv_agent": "📚 arXiv",
    "medical_ai_agent": "🏥 Medical AI",
    "social_science_agent": "🧠 Social Science",
    "china_ai_agent": "🇨🇳 China AI",
    "editorial_weekly": "✍️ Editorial",
    "event_assistant_daily": "📅 Events",
    "editor_startup": "📋 Editor Startup",
};

export function AgentSchedulerPanel() {
    const [status, setStatus] = useState<SchedulerStatus | null>(null);
    const [loading, setLoading] = useState(true);
    const [toggling, setToggling] = useState<string | null>(null);
    const [expanded, setExpanded] = useState(true);

    const fetchStatus = useCallback(async () => {
        try {
            const res = await fetch(`${API_URL}/api/scheduler/status`);
            if (res.ok) {
                const data = await res.json();
                setStatus(data);
            }
        } catch (err) {
            console.error("Failed to fetch scheduler status:", err);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchStatus();
        const interval = setInterval(fetchStatus, 30000); // Refresh every 30s
        return () => clearInterval(interval);
    }, [fetchStatus]);

    const toggleAgent = async (agentId: string, currentlyEnabled: boolean) => {
        setToggling(agentId);
        try {
            const action = currentlyEnabled ? "disable" : "enable";
            const res = await fetch(`${API_URL}/api/scheduler/agent/${agentId}/${action}`, {
                method: "POST",
            });
            if (res.ok) {
                await fetchStatus();
            }
        } catch (err) {
            console.error(`Failed to toggle agent ${agentId}:`, err);
        } finally {
            setToggling(null);
        }
    };

    const toggleScheduler = async () => {
        if (!status) return;
        setToggling("scheduler");
        try {
            const action = status.scheduler_paused ? "resume" : "pause";
            const res = await fetch(`${API_URL}/api/scheduler/${action}`, {
                method: "POST",
            });
            if (res.ok) {
                await fetchStatus();
            }
        } catch (err) {
            console.error("Failed to toggle scheduler:", err);
        } finally {
            setToggling(null);
        }
    };

    const formatNextRun = (isoDate: string | null) => {
        if (!isoDate) return "Not scheduled";
        const date = new Date(isoDate);
        const now = new Date();
        const diffMs = date.getTime() - now.getTime();
        const diffMins = Math.round(diffMs / 60000);

        if (diffMins < 0) return "Overdue";
        if (diffMins < 60) return `${diffMins}m`;
        if (diffMins < 1440) return `${Math.round(diffMins / 60)}h`;
        return `${Math.round(diffMins / 1440)}d`;
    };

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 animate-pulse">
                <div className="h-6 w-48 bg-slate-700 rounded mb-4"></div>
                <div className="grid gap-3 md:grid-cols-3">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="h-16 bg-slate-800 rounded-lg"></div>
                    ))}
                </div>
            </div>
        );
    }

    return (
        <section className="rounded-xl border border-slate-800 bg-slate-900/50 overflow-hidden">
            {/* Header */}
            <div
                className="flex items-center justify-between p-4 border-b border-slate-800 cursor-pointer hover:bg-slate-800/30 transition-colors"
                onClick={() => setExpanded(!expanded)}
            >
                <div className="flex items-center space-x-3">
                    <Power className="h-5 w-5 text-primary" />
                    <h3 className="text-lg font-bold text-white">Agent Scheduler Control</h3>
                    {status && (
                        <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${status.scheduler_paused
                                ? "bg-yellow-500/20 text-yellow-400"
                                : "bg-green-500/20 text-green-400"
                            }`}>
                            {status.scheduler_paused ? "PAUSED" : "RUNNING"}
                        </span>
                    )}
                </div>
                <div className="flex items-center space-x-2">
                    <button
                        onClick={(e) => { e.stopPropagation(); fetchStatus(); }}
                        className="p-2 rounded-lg hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
                        title="Refresh status"
                    >
                        <RefreshCw className="h-4 w-4" />
                    </button>
                    {expanded ? <ChevronUp className="h-5 w-5 text-slate-400" /> : <ChevronDown className="h-5 w-5 text-slate-400" />}
                </div>
            </div>

            {expanded && status && (
                <div className="p-4 space-y-4">
                    {/* Global Scheduler Toggle */}
                    <div className="flex items-center justify-between p-3 rounded-lg bg-slate-800/50 border border-slate-700">
                        <div className="flex items-center space-x-3">
                            {status.scheduler_paused ? (
                                <Pause className="h-5 w-5 text-yellow-400" />
                            ) : (
                                <Play className="h-5 w-5 text-green-400" />
                            )}
                            <div>
                                <span className="font-medium text-white">Global Scheduler</span>
                                <p className="text-xs text-slate-400">
                                    {status.scheduler_paused ? "All scheduled runs paused" : "Agents running on schedule"}
                                </p>
                            </div>
                        </div>
                        <button
                            onClick={toggleScheduler}
                            disabled={toggling === "scheduler"}
                            className={`relative w-14 h-7 rounded-full transition-colors ${status.scheduler_paused
                                    ? "bg-slate-600"
                                    : "bg-green-500"
                                } ${toggling === "scheduler" ? "opacity-50" : ""}`}
                        >
                            <span className={`absolute top-1 w-5 h-5 rounded-full bg-white shadow transition-transform ${status.scheduler_paused ? "left-1" : "left-8"
                                }`} />
                        </button>
                    </div>

                    {/* Agent Grid */}
                    <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
                        {status.jobs
                            .filter(job => job.id !== "editor_startup") // Hide startup job
                            .map((job) => {
                                const isEnabled = job.enabled;
                                const isToggling = toggling === job.id;
                                const displayName = AGENT_NAMES[job.id] || job.name;

                                return (
                                    <div
                                        key={job.id}
                                        className={`flex items-center justify-between p-3 rounded-lg border transition-colors ${isEnabled
                                                ? "border-slate-700 bg-slate-800/30"
                                                : "border-slate-800 bg-slate-900/50 opacity-60"
                                            }`}
                                    >
                                        <div className="flex-1 min-w-0">
                                            <span className="font-medium text-white text-sm truncate block">
                                                {displayName}
                                            </span>
                                            <div className="flex items-center space-x-2 text-xs text-slate-400">
                                                <Clock className="h-3 w-3" />
                                                <span>{formatNextRun(job.next_run)}</span>
                                            </div>
                                        </div>
                                        <button
                                            onClick={() => toggleAgent(job.id, isEnabled)}
                                            disabled={isToggling || status.scheduler_paused}
                                            className={`relative w-11 h-6 rounded-full transition-colors ml-3 ${isEnabled
                                                    ? "bg-primary"
                                                    : "bg-slate-600"
                                                } ${isToggling || status.scheduler_paused ? "opacity-50 cursor-not-allowed" : ""}`}
                                            title={status.scheduler_paused ? "Enable scheduler first" : (isEnabled ? "Disable agent" : "Enable agent")}
                                        >
                                            <span className={`absolute top-0.5 w-5 h-5 rounded-full bg-white shadow transition-transform ${isEnabled ? "left-5" : "left-0.5"
                                                }`} />
                                        </button>
                                    </div>
                                );
                            })}
                    </div>

                    {/* Info footer */}
                    <p className="text-xs text-slate-500 text-center">
                        Toggle controls persist across restarts • Disabled agents skip scheduled runs
                    </p>
                </div>
            )}
        </section>
    );
}
