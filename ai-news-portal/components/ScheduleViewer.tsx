"use client";

import { useState, useEffect, useCallback } from "react";
import { Calendar, Clock, Play, Pause, AlertCircle } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface ScheduledJob {
    id: string;
    name: string;
    next_run: string | null;
    trigger: string;
}

interface ScheduleInfo {
    jobs: ScheduledJob[];
    total_jobs: number;
    scheduler_running: boolean;
    scheduler_paused: boolean;
}

function getAuthHeaders(): HeadersInit {
    const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
    return token ? { "Authorization": `Bearer ${token}` } : {};
}

function formatNextRun(isoDate: string | null): string {
    if (!isoDate) return "N/A";

    const date = new Date(isoDate);
    const now = new Date();
    const diffMs = date.getTime() - now.getTime();

    if (diffMs < 0) return "Running...";

    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffDays > 0) return `in ${diffDays}d ${diffHours % 24}h`;
    if (diffHours > 0) return `in ${diffHours}h ${diffMins % 60}m`;
    return `in ${diffMins}m`;
}

function formatJobName(id: string): string {
    const nameMap: Record<string, string> = {
        "editor_startup": "📰 Editor (Startup)",
        "science_agent": "🔬 Science",
        "chemistry_agent": "🧪 Chemistry",
        "coding_agent": "💻 Coding",
        "arxiv_agent": "📄 arXiv",
        "medical_ai_agent": "🏥 Medical AI",
        "social_science_agent": "👥 Social Science",
        "china_ai_agent": "🇨🇳 China AI",
        "editorial_weekly": "✍️ Editorial (Weekly)",
        "event_assistant_daily": "📅 Event Assistant",
    };
    return nameMap[id] || id;
}

export function ScheduleViewer() {
    const [schedule, setSchedule] = useState<ScheduleInfo | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const fetchSchedule = useCallback(async () => {
        try {
            const res = await fetch(`${API_URL}/api/control/schedule`, {
                headers: getAuthHeaders()
            });
            if (res.ok) {
                const data = await res.json();
                setSchedule(data);
                setError(null);
            } else if (res.status === 401) {
                setError("Authentication required");
            }
        } catch (err) {
            setError("Failed to fetch schedule");
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchSchedule();
        const interval = setInterval(fetchSchedule, 30000);
        return () => clearInterval(interval);
    }, [fetchSchedule]);

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 animate-pulse">
                <div className="h-6 bg-slate-800 rounded w-1/3 mb-4"></div>
                <div className="space-y-2">
                    {[1, 2, 3, 4].map(i => (
                        <div key={i} className="h-10 bg-slate-800 rounded"></div>
                    ))}
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="rounded-xl border border-yellow-500/30 bg-yellow-950/10 p-6">
                <div className="flex items-center space-x-2 text-yellow-400">
                    <AlertCircle className="h-5 w-5" />
                    <span>{error}</span>
                </div>
            </div>
        );
    }

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <Calendar className="h-6 w-6 text-primary" />
                    <h3 className="text-lg font-bold text-white">Agent Schedule</h3>
                </div>
                <div className={`flex items-center space-x-2 text-xs px-2 py-1 rounded ${schedule?.scheduler_paused ? "bg-yellow-500/10 text-yellow-400" : "bg-green-500/10 text-green-400"
                    }`}>
                    {schedule?.scheduler_paused ? <Pause className="h-3 w-3" /> : <Play className="h-3 w-3" />}
                    <span>{schedule?.scheduler_paused ? "Paused" : "Running"}</span>
                </div>
            </div>

            <div className="space-y-2 max-h-80 overflow-y-auto">
                {schedule?.jobs
                    .filter(job => job.next_run)
                    .sort((a, b) => new Date(a.next_run!).getTime() - new Date(b.next_run!).getTime())
                    .map(job => (
                        <div
                            key={job.id}
                            className="flex items-center justify-between p-3 rounded-lg bg-slate-800/50 border border-slate-700"
                        >
                            <span className="font-medium text-white text-sm">
                                {formatJobName(job.id)}
                            </span>
                            <div className="flex items-center space-x-2 text-xs text-slate-400">
                                <Clock className="h-3 w-3" />
                                <span>{formatNextRun(job.next_run)}</span>
                            </div>
                        </div>
                    ))}
            </div>

            <div className="mt-4 pt-4 border-t border-slate-800 text-xs text-slate-500">
                Total scheduled jobs: {schedule?.total_jobs || 0}
            </div>
        </div>
    );
}
