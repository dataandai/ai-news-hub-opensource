"use client";

import { useState, useEffect, useCallback } from "react";
import { Activity, CheckCircle2, XCircle, Clock, Loader2 } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface AgentStatus {
    status: "working" | "idle" | "error" | "rate_limited";
    message: string;
    last_update: string;
    details?: Record<string, unknown>;
}

interface AgentStatuses {
    [agentName: string]: AgentStatus;
}

function getAuthHeaders(): HeadersInit {
    const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
    return token ? { "Authorization": `Bearer ${token}` } : {};
}

function getStatusIcon(status: string) {
    switch (status) {
        case "working":
            return <Loader2 className="h-4 w-4 animate-spin text-blue-400" />;
        case "idle":
            return <CheckCircle2 className="h-4 w-4 text-green-400" />;
        case "error":
            return <XCircle className="h-4 w-4 text-red-400" />;
        case "rate_limited":
            return <Clock className="h-4 w-4 text-yellow-400" />;
        default:
            return <CheckCircle2 className="h-4 w-4 text-slate-500" />;
    }
}

function getStatusColor(status: string) {
    switch (status) {
        case "working":
            return "border-blue-500/30 bg-blue-950/10";
        case "error":
            return "border-red-500/30 bg-red-950/10";
        case "rate_limited":
            return "border-yellow-500/30 bg-yellow-950/10";
        default:
            return "border-slate-700 bg-slate-800/30";
    }
}

function formatLastUpdate(isoDate: string): string {
    const date = new Date(isoDate);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);

    if (diffMins < 1) return "just now";
    if (diffMins < 60) return `${diffMins}m ago`;
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    return `${Math.floor(diffHours / 24)}d ago`;
}

export function AgentStatusMonitor() {
    const [statuses, setStatuses] = useState<AgentStatuses>({});
    const [loading, setLoading] = useState(true);

    const fetchStatuses = useCallback(async () => {
        try {
            const res = await fetch(`${API_URL}/api/agents/status`, {
                headers: getAuthHeaders()
            });
            if (res.ok) {
                const data = await res.json();
                setStatuses(data.statuses || {});
            }
        } catch (error) {
            console.error("Failed to fetch agent statuses", error);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchStatuses();
        const interval = setInterval(fetchStatuses, 5000);
        return () => clearInterval(interval);
    }, [fetchStatuses]);

    const agentNames = Object.keys(statuses);
    const workingCount = agentNames.filter(name => statuses[name]?.status === "working").length;

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 animate-pulse">
                <div className="h-6 bg-slate-800 rounded w-1/3 mb-4"></div>
                <div className="space-y-2">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="h-12 bg-slate-800 rounded"></div>
                    ))}
                </div>
            </div>
        );
    }

    if (agentNames.length === 0) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <div className="flex items-center space-x-3 mb-4">
                    <Activity className="h-6 w-6 text-primary" />
                    <h3 className="text-lg font-bold text-white">Agent Activity</h3>
                </div>
                <p className="text-sm text-slate-400 text-center py-8">
                    No active agents yet. Activity will appear here when agents are triggered.
                </p>
            </div>
        );
    }

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <Activity className="h-6 w-6 text-primary" />
                    <h3 className="text-lg font-bold text-white">Agent Activity</h3>
                </div>
                {workingCount > 0 && (
                    <div className="flex items-center space-x-2 text-xs bg-blue-500/10 text-blue-400 px-2 py-1 rounded">
                        <Loader2 className="h-3 w-3 animate-spin" />
                        <span>{workingCount} working</span>
                    </div>
                )}
            </div>

            <div className="space-y-2 max-h-64 overflow-y-auto">
                {agentNames.map(name => {
                    const agent = statuses[name];
                    return (
                        <div
                            key={name}
                            className={`flex items-center justify-between p-3 rounded-lg border ${getStatusColor(agent.status)}`}
                        >
                            <div className="flex items-center space-x-3">
                                {getStatusIcon(agent.status)}
                                <div>
                                    <p className="font-medium text-white text-sm">{name}</p>
                                    <p className="text-xs text-slate-400 truncate max-w-[200px]">
                                        {agent.message || agent.status}
                                    </p>
                                </div>
                            </div>
                            <span className="text-xs text-slate-500">
                                {formatLastUpdate(agent.last_update)}
                            </span>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
