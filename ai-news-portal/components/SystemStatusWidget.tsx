"use client";

import { useState, useEffect, useCallback } from "react";
import { Lock, Unlock, Clock, Brain, Activity } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface LockStatus {
    locked: boolean;
    owner: string | null;
    reason: string | null;
    timestamp: string | null;
    scheduler_running: boolean;
    scheduler_paused: boolean;
}

function getAuthHeaders(): HeadersInit {
    const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
    return token ? { "Authorization": `Bearer ${token}` } : {};
}

export function SystemStatusWidget() {
    const [status, setStatus] = useState<LockStatus | null>(null);
    const [loading, setLoading] = useState(true);

    const fetchStatus = useCallback(async () => {
        try {
            const res = await fetch(`${API_URL}/api/control/status`, {
                headers: getAuthHeaders()
            });
            if (res.ok) {
                const data = await res.json();
                setStatus(data);
            }
        } catch (error) {
            console.error("Failed to fetch system status", error);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchStatus();
        const interval = setInterval(fetchStatus, 10000);
        return () => clearInterval(interval);
    }, [fetchStatus]);

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 animate-pulse">
                <div className="h-8 bg-slate-800 rounded w-1/3 mb-4"></div>
                <div className="h-4 bg-slate-800 rounded w-2/3"></div>
            </div>
        );
    }

    const isLocked = status?.locked;
    const isSchedulerPaused = status?.scheduler_paused;

    return (
        <div className={`rounded-xl border p-6 transition-all ${isLocked
            ? "border-red-500/30 bg-red-950/10"
            : "border-green-500/30 bg-green-950/10"
            }`}>
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    {isLocked ? (
                        <Lock className="h-6 w-6 text-red-500" />
                    ) : (
                        <Unlock className="h-6 w-6 text-green-500" />
                    )}
                    <h3 className="text-lg font-bold text-white">
                        {isLocked ? "System Locked" : "System Available"}
                    </h3>
                </div>

                {isLocked && (
                    <a
                        href="/mgmt-a5e69139754f5ef38c7598ca2ffd4069/grandmaster"
                        className="text-sm text-red-400 hover:text-red-300 flex items-center space-x-1"
                    >
                        <Brain className="h-4 w-4" />
                        <span>Grandmaster Control →</span>
                    </a>
                )}
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center">
                    <div className={`inline-flex h-3 w-3 rounded-full ${isLocked ? "bg-red-500" : "bg-green-500"}`}></div>
                    <p className="text-xs text-slate-400 mt-1">System Lock</p>
                </div>
                <div className="text-center">
                    <div className={`inline-flex h-3 w-3 rounded-full ${status?.scheduler_running ? "bg-green-500" : "bg-red-500"}`}></div>
                    <p className="text-xs text-slate-400 mt-1">Scheduler</p>
                </div>
                <div className="text-center">
                    <div className={`inline-flex h-3 w-3 rounded-full ${isSchedulerPaused ? "bg-yellow-500" : "bg-green-500"}`}></div>
                    <p className="text-xs text-slate-400 mt-1">Jobs</p>
                </div>
                <div className="text-center">
                    <div className="inline-flex h-3 w-3 rounded-full bg-green-500"></div>
                    <p className="text-xs text-slate-400 mt-1">Database</p>
                </div>
            </div>

            {isLocked && status?.owner && (
                <div className="mt-4 text-sm text-slate-400 border-t border-slate-800 pt-4">
                    <p><strong>Locked by:</strong> {status.owner}</p>
                    {status.reason && <p><strong>Reason:</strong> {status.reason}</p>}
                </div>
            )}
        </div>
    );
}
