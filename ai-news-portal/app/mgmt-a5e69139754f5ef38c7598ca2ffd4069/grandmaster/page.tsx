"use client";

import { AdminGuard } from "@/components/AdminGuard";
import { Brain, Lock, Unlock, Play, AlertTriangle, Loader2, FileText, Target, Clock } from "lucide-react";
import { useState, useEffect, useCallback } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const REQUEST_TIMEOUT_MS = 30000; // 30 seconds

interface LockStatus {
    locked: boolean;
    owner: string | null;
    reason: string | null;
    timestamp: string | null;
    authenticated_user?: string;
}

// Helper for fetch with timeout
async function fetchWithTimeout(url: string, options: RequestInit = {}, timeoutMs: number = REQUEST_TIMEOUT_MS): Promise<Response> {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal
        });
        return response;
    } finally {
        clearTimeout(timeoutId);
    }
}

// Helper to get auth token from localStorage
function getAuthToken(): string | null {
    if (typeof window !== 'undefined') {
        return localStorage.getItem('access_token');
    }
    return null;
}

// Helper to create auth headers
function getAuthHeaders(): HeadersInit {
    const token = getAuthToken();
    const headers: HeadersInit = {
        "Content-Type": "application/json"
    };
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }
    return headers;
}

export default function GrandmasterControlPage() {
    const [lockStatus, setLockStatus] = useState<LockStatus | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [topic, setTopic] = useState("");
    const [goal, setGoal] = useState("");
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [message, setMessage] = useState<{ type: 'success' | 'error' | 'warning', text: string } | null>(null);

    const fetchStatus = useCallback(async () => {
        try {
            const res = await fetchWithTimeout(
                `${API_URL}/api/control/status`,
                { headers: getAuthHeaders() },
                10000 // 10s timeout for status checks
            );

            if (res.status === 401) {
                setMessage({ type: 'warning', text: "Authentication required. Please log in." });
                setIsLoading(false);
                return;
            }

            const data = await res.json();
            setLockStatus(data);
            setIsLoading(false);
        } catch (error) {
            if (error instanceof Error && error.name === 'AbortError') {
                console.error("Status check timed out");
            } else {
                console.error("Failed to fetch status", error);
            }
        }
    }, []);

    // Poll lock status
    useEffect(() => {
        fetchStatus();
        const interval = setInterval(fetchStatus, 5000);
        return () => clearInterval(interval);
    }, [fetchStatus]);

    const handleUnlock = async () => {
        if (!confirm("⚠️ EMERGENCY UNLOCK: This will forcibly stop the Grandmaster and resume other agents. Are you sure?")) return;

        setMessage(null);

        try {
            const res = await fetchWithTimeout(
                `${API_URL}/api/control/unlock`,
                {
                    method: "POST",
                    headers: getAuthHeaders(),
                    body: JSON.stringify({ owner: "ADMIN_OVERRIDE" })
                }
            );

            if (res.status === 401) {
                setMessage({ type: 'error', text: "Authentication required. Please log in as admin." });
                return;
            }

            if (res.ok) {
                setMessage({ type: 'success', text: "System unlocked successfully." });
                fetchStatus();
            } else {
                const data = await res.json();
                setMessage({ type: 'error', text: data.detail || "Failed to unlock system." });
            }
        } catch (error) {
            if (error instanceof Error && error.name === 'AbortError') {
                setMessage({ type: 'error', text: "Request timed out. Please try again." });
            } else {
                setMessage({ type: 'error', text: "Network error during unlock." });
            }
        }
    };

    const handleTrigger = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!topic) return;

        setIsSubmitting(true);
        setMessage(null);

        try {
            const res = await fetchWithTimeout(
                `${API_URL}/run-editorial-synthesizer`,
                {
                    method: "POST",
                    headers: getAuthHeaders(),
                    body: JSON.stringify({
                        topic,
                        goal: goal || "Generate comprehensive innovation synthesis"
                    })
                }
            );

            if (res.status === 401) {
                setMessage({ type: 'error', text: "Authentication required. Please log in as admin." });
                return;
            }

            const data = await res.json();

            if (res.ok) {
                setMessage({ type: 'success', text: `Grandmaster started! Topic: ${topic}. Check logs for progress.` });
                setTopic("");
                setGoal("");
                // Refresh status immediately to show lock
                setTimeout(fetchStatus, 1000);
            } else {
                setMessage({ type: 'error', text: data.detail || data.message || "Failed to start Grandmaster." });
            }
        } catch (error) {
            if (error instanceof Error && error.name === 'AbortError') {
                setMessage({ type: 'error', text: "Request timed out. The server may be busy." });
            } else {
                setMessage({ type: 'error', text: "Network error." });
            }
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <AdminGuard>
            <div className="mx-auto max-w-4xl space-y-8 px-4 py-8">
                {/* Header */}
                <div className="flex items-center justify-between border-b border-slate-800 pb-6">
                    <div>
                        <h1 className="flex items-center heading-hero text-white">
                            <Brain className="mr-3 h-10 w-10 text-purple-500" />
                            Grandmaster Control
                        </h1>
                        <p className="mt-2 text-slate-400">
                            Orchestrate the Editorial Synthesizer Agent (&quot;The Grandmaster&quot;).
                        </p>
                    </div>
                    <a href="/mgmt-a5e69139754f5ef38c7598ca2ffd4069" className="text-sm text-slate-400 hover:text-white">
                        ← Back to Dashboard
                    </a>
                </div>

                {/* Status Card */}
                <section className={`rounded-xl border p-6 transition-colors ${lockStatus?.locked
                    ? "border-red-500/30 bg-red-950/10"
                    : "border-green-500/30 bg-green-950/10"
                    }`}>
                    <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-4">
                            {lockStatus?.locked ? (
                                <div className="rounded-full bg-red-500/20 p-3">
                                    <Lock className="h-6 w-6 text-red-500" />
                                </div>
                            ) : (
                                <div className="rounded-full bg-green-500/20 p-3">
                                    <Unlock className="h-6 w-6 text-green-500" />
                                </div>
                            )}
                            <div>
                                <h2 className="text-xl font-bold text-white">
                                    {lockStatus?.locked ? "System Locked (Exclusive Mode)" : "System Available"}
                                </h2>
                                <p className="text-sm text-slate-400">
                                    {lockStatus?.locked
                                        ? `Locked by: ${lockStatus.owner} (${lockStatus.reason})`
                                        : "Scheduler is running normally. Grandmaster can be triggered."}
                                </p>
                                {lockStatus?.authenticated_user && (
                                    <p className="text-xs text-slate-500 mt-1">
                                        Authenticated as: {lockStatus.authenticated_user}
                                    </p>
                                )}
                            </div>
                        </div>

                        {lockStatus?.locked && (
                            <button
                                onClick={handleUnlock}
                                className="flex items-center space-x-2 rounded-lg bg-red-500/10 px-4 py-2 text-sm font-medium text-red-400 hover:bg-red-500/20 border border-red-500/20"
                            >
                                <AlertTriangle className="h-4 w-4" />
                                <span>Emergency Unlock</span>
                            </button>
                        )}
                    </div>
                </section>

                {/* Trigger Form */}
                <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                    <div className="mb-6 flex items-center space-x-3">
                        <Play className="h-6 w-6 text-purple-500" />
                        <h2 className="text-2xl font-bold text-white">Start Synthesis</h2>
                    </div>

                    <form onSubmit={handleTrigger} className="space-y-6">
                        <div className="grid gap-6 md:grid-cols-2">
                            <div className="space-y-2">
                                <label className="flex items-center text-sm font-medium text-slate-300">
                                    <FileText className="mr-2 h-4 w-4 text-slate-500" />
                                    Research Topic *
                                </label>
                                <input
                                    type="text"
                                    value={topic}
                                    onChange={(e) => setTopic(e.target.value)}
                                    placeholder="e.g. Generative Biology"
                                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-2 text-white placeholder-slate-500 focus:border-purple-500 focus:outline-none"
                                    required
                                    maxLength={500}
                                    disabled={lockStatus?.locked || isSubmitting}
                                />
                            </div>

                            <div className="space-y-2">
                                <label className="flex items-center text-sm font-medium text-slate-300">
                                    <Target className="mr-2 h-4 w-4 text-slate-500" />
                                    Specific Goal (Optional)
                                </label>
                                <input
                                    type="text"
                                    value={goal}
                                    onChange={(e) => setGoal(e.target.value)}
                                    placeholder="e.g. Identify novel drug discovery applications"
                                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-2 text-white placeholder-slate-500 focus:border-purple-500 focus:outline-none"
                                    maxLength={500}
                                    disabled={lockStatus?.locked || isSubmitting}
                                />
                            </div>
                        </div>

                        {message && (
                            <div className={`rounded-lg p-3 text-sm ${message.type === 'success' ? 'bg-green-500/10 text-green-400' :
                                message.type === 'warning' ? 'bg-yellow-500/10 text-yellow-400' :
                                    'bg-red-500/10 text-red-400'
                                }`}>
                                {message.text}
                            </div>
                        )}

                        <div className="flex items-center justify-between">
                            <div className="flex items-center text-xs text-slate-500">
                                <Clock className="mr-1 h-3 w-3" />
                                <span>Request timeout: 30s</span>
                            </div>
                            <button
                                type="submit"
                                disabled={lockStatus?.locked || isSubmitting || !topic}
                                className="flex items-center space-x-2 rounded-lg bg-purple-600 px-6 py-2 font-medium text-white hover:bg-purple-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
                            >
                                {isSubmitting ? (
                                    <>
                                        <Loader2 className="h-4 w-4 animate-spin" />
                                        <span>Initializing...</span>
                                    </>
                                ) : (
                                    <>
                                        <Play className="h-4 w-4" />
                                        <span>Launch Grandmaster</span>
                                    </>
                                )}
                            </button>
                        </div>
                    </form>
                </section>

                {/* Info Section */}
                <div className="rounded-lg border border-purple-500/20 bg-purple-500/5 p-4 text-sm text-slate-400">
                    <p className="font-medium text-purple-400 mb-1">ℹ️ About Exclusive Mode</p>
                    <p>
                        Running the Grandmaster will <strong>pause all other agents</strong> for approximately 25-40 minutes.
                        The system will automatically unlock when the synthesis report is complete.
                    </p>
                </div>
            </div>
        </AdminGuard>
    );
}
