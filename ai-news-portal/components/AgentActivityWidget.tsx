"use client";

import { useState, useEffect } from "react";
import { Globe2 } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Activity {
    site: string;
    action: string;
    timestamp: string;
}

export function AgentActivityWidget() {
    const [activities, setActivities] = useState<Record<string, Activity[]>>({});
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchActivity = async () => {
            try {
                const res = await fetch(`${API_URL}/api/agents/activity`);
                const data = await res.json();
                setActivities(data.activities || {});
                setLoading(false);
            } catch (error) {
                console.error('Failed to fetch agent activity:', error);
            }
        };

        // Initial fetch
        fetchActivity();

        // Poll every 5 seconds
        const interval = setInterval(fetchActivity, 5000);
        return () => clearInterval(interval);
    }, []);

    const activeAgents = Object.entries(activities).filter(([, acts]) => acts && acts.length > 0);

    if (loading) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent mx-auto"></div>
            </div>
        );
    }

    if (activeAgents.length === 0) {
        return (
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
                <h3 className="mb-4 flex items-center text-lg font-bold text-white">
                    <span className="mr-2">🤖</span>
                    Agents at Work
                </h3>
                <p className="text-sm text-slate-400 text-center py-4">
                    Agents are preparing for the next run
                </p>
            </div>
        );
    }

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
            <h3 className="mb-4 flex items-center text-lg font-bold text-white">
                <span className="mr-2">🤖</span>
                Agents at Work
            </h3>
            <div className="space-y-4">
                {activeAgents.map(([agent, acts]) => (
                    <div key={agent} className="border-b border-slate-800 pb-3 last:border-0">
                        <p className="mb-2 text-sm font-medium text-slate-300">{agent}</p>
                        <div className="space-y-1">
                            {acts.slice(0, 3).map((act, i) => (
                                <div key={i} className="flex items-center text-xs text-slate-400">
                                    <Globe2 className="mr-2 h-3 w-3 text-primary flex-shrink-0" />
                                    <span className="truncate">{act.site}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
