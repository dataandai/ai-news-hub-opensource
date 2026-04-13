"use client";

import { useState } from "react";
import { Bot, Play, Loader2, CheckCircle2 } from "lucide-react";

// Use relative URLs - Nginx proxies /api/* to backend
const API_URL = "";

interface AgentControlPanelProps {
    onRefresh?: () => void;
}

export function AgentControlPanel({ onRefresh }: AgentControlPanelProps) {
    const [isRunning, setIsRunning] = useState(false);
    const [status, setStatus] = useState<string>("");

    const runAgent = async (name: string, endpoint: string) => {
        setIsRunning(true);
        setStatus(`🚀 Triggering ${name}...`);
        try {
            const response = await fetch(`${API_URL}${endpoint}`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({})
            });
            if (response.ok) {
                setStatus(`✅ ${name} dispatched! It will appear in the feed shortly.`);
                setTimeout(() => onRefresh?.(), 5000);
            } else {
                setStatus(`❌ Error triggering ${name}.`);
            }
        } catch (error) {
            setStatus(`❌ Error triggering ${name}.`);
        } finally {
            setIsRunning(false);
        }
    };

    const agents = [
        { name: "Scout (News)", endpoint: "/run-scout", color: "primary" },
        { name: "Science", endpoint: "/run-science", color: "green" },
        { name: "Chemistry", endpoint: "/run-chemistry", color: "violet" },
        { name: "Social Science", endpoint: "/run-social-science", color: "pink" },
        { name: "Coding", endpoint: "/run-coding", color: "purple" },
        { name: "Medical AI", endpoint: "/trigger/medical-ai", color: "rose" },
        { name: "arXiv", endpoint: "/run-arxiv", color: "cyan" },
        { name: "China AI", endpoint: "/run-china-ai", color: "red" },
        { name: "North America", endpoint: "/run-north-america", color: "blue" },
        { name: "Business", endpoint: "/run-business", color: "orange" },
        { name: "Insight", endpoint: "/run-insight", color: "amber" },
        { name: "Event Assistant", endpoint: "/run-event-assistant", color: "teal" },
        { name: "Explainer", endpoint: "/run-explainer", color: "sky" },
        { name: "Editor", endpoint: "/run-editor-assignment", color: "emerald" },
        { name: "Editorial", endpoint: "/run-editorial", color: "yellow" },
    ];

    const getColorClasses = (color: string) => {
        const colors: Record<string, string> = {
            primary: "border-primary/20 text-primary",
            blue: "border-blue-500/20 text-blue-400",
            green: "border-green-500/20 text-green-400",
            purple: "border-purple-500/20 text-purple-400",
            red: "border-red-500/20 text-red-400",
            yellow: "border-yellow-500/20 text-yellow-400",
            pink: "border-pink-500/20 text-pink-400",
            cyan: "border-cyan-500/20 text-cyan-400",
            orange: "border-orange-500/20 text-orange-400",
            teal: "border-teal-500/20 text-teal-400",
            emerald: "border-emerald-500/20 text-emerald-400",
            rose: "border-rose-500/20 text-rose-400",
            violet: "border-violet-500/20 text-violet-400",
            amber: "border-amber-500/20 text-amber-400",
            sky: "border-sky-500/20 text-sky-400",
        };
        return colors[color] || colors.primary;
    };

    return (
        <div className="relative overflow-hidden rounded-xl border border-slate-800 bg-gradient-to-br from-slate-900 to-slate-950 p-6">
            <div className="mb-4 flex items-center space-x-3">
                <Bot className="h-6 w-6 text-primary" />
                <h3 className="text-lg font-bold text-white">Agent Control</h3>
            </div>

            <p className="mb-4 text-sm text-slate-400">
                Autonomous agents are scanning the web for the latest breakthroughs. Click to manually trigger.
            </p>

            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                {agents.map((agent) => (
                    <button
                        key={agent.endpoint}
                        onClick={() => runAgent(agent.name, agent.endpoint)}
                        disabled={isRunning}
                        className={`flex items-center justify-center space-x-2 rounded-lg bg-slate-800 border ${getColorClasses(agent.color)} p-3 text-sm font-medium hover:bg-slate-700 disabled:opacity-50 transition-all`}
                    >
                        {isRunning ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                        <span>{agent.name}</span>
                    </button>
                ))}
            </div>

            {status && (
                <div className="mt-4 rounded-lg border border-slate-800 bg-slate-900/50 p-3 text-sm text-slate-300">
                    {status}
                </div>
            )}
        </div>
    );
}
