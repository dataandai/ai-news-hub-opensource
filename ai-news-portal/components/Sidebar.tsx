"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
    LayoutDashboard,
    Briefcase,
    Globe2,
    Code2,
    CalendarDays,
    Settings,
    Cpu,
    Lightbulb,
    GraduationCap,
    Edit,
    Archive,
    Shield,
    Activity,
    Atom,
    Users,
    Mail,
    Sparkles
} from "lucide-react";
import { cn } from "@/lib/utils";
import { AgentStatusIndicator } from "./AgentStatusIndicator";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const navItems = [
    { name: "Dashboard", href: "/", icon: LayoutDashboard, agentName: null },
    { name: "Editorial", href: "/editorial", icon: Edit, agentName: "Editorial Crew" },
    { name: "Medical", href: "/medical", icon: Activity, agentName: "Medical AI Crew" },
    { name: "Science", href: "/science", icon: GraduationCap, agentName: "Science Crew" },
    { name: "Chemistry", href: "/chemistry", icon: Atom, agentName: "Chemistry Crew" },
    { name: "Social Science", href: "/social-science", icon: Users, agentName: "Social Science Crew" },
    { name: "Research Nexus", href: "/research-nexus", icon: Globe2, agentName: ["China AI Crew", "North America Research Crew"] },
    { name: "Coding", href: "/coding", icon: Code2, agentName: "Coding Crew" },
    { name: "Archive", href: "/archive", icon: Archive, agentName: null },
    { name: "Calendar", href: "/calendar", icon: CalendarDays, agentName: null },
    { name: "Subscribe", href: "/pricing", icon: Sparkles, agentName: null, highlight: true },
];

export function Sidebar() {
    const pathname = usePathname();
    const [agentStatuses, setAgentStatuses] = useState<Record<string, any>>({});

    useEffect(() => {
        // Fetch agent statuses
        const fetchStatuses = async () => {
            try {
                const res = await fetch(`${API_URL}/api/agents/status`);
                const data = await res.json();
                setAgentStatuses(data.statuses || {});
            } catch (error) {
                console.error('Failed to fetch agent statuses:', error);
            }
        };

        // Initial fetch
        fetchStatuses();

        // Poll every 3 seconds for real-time updates
        const interval = setInterval(fetchStatuses, 3000);
        return () => clearInterval(interval);
    }, []);

    return (
        <aside className="hidden md:flex fixed left-0 top-0 z-40 h-screen w-64 flex-col border-r border-slate-800 bg-slate-950/50 backdrop-blur-xl">
            <div className="flex h-full flex-col px-3 py-4">
                <div className="mb-10 flex items-center pl-3">
                    <Cpu className="mr-3 h-8 w-8 text-primary animate-pulse" />
                    <span className="self-center whitespace-nowrap text-xl font-bold tracking-tight text-white">
                        The AI News <span className="text-primary">HUB</span>
                    </span>
                </div>

                <ul className="space-y-2 font-medium flex-1">
                    {navItems.map((item) => {
                        const isActive = pathname === item.href;

                        // Handle single agent or multiple agents
                        let agentStatus = null;
                        if (item.agentName) {
                            if (Array.isArray(item.agentName)) {
                                // If any of the agents are working, show working status
                                const statuses = item.agentName.map(name => agentStatuses[name]?.status);
                                if (statuses.includes("working")) {
                                    agentStatus = "working";
                                } else if (statuses.includes("error")) {
                                    agentStatus = "error";
                                } else {
                                    agentStatus = "idle";
                                }
                            } else {
                                agentStatus = agentStatuses[item.agentName]?.status;
                            }
                        }

                        return (
                            <li key={item.name}>
                                <Link
                                    href={item.href}
                                    className={cn(
                                        "flex items-center rounded-lg p-3 transition-all duration-200 group",
                                        isActive
                                            ? "bg-primary/10 text-primary shadow-[0_0_20px_rgba(0,255,255,0.1)]"
                                            : (item as any).highlight
                                                ? "bg-gradient-to-r from-purple-500/20 to-pink-500/20 text-purple-400 hover:from-purple-500/30 hover:to-pink-500/30 border border-purple-500/30"
                                                : "text-slate-400 hover:bg-slate-800/50 hover:text-white"
                                    )}
                                >
                                    {item.agentName && (
                                        <span className="mr-2">
                                            <AgentStatusIndicator status={agentStatus} />
                                        </span>
                                    )}
                                    <item.icon className={cn(
                                        "h-5 w-5 transition-colors",
                                        isActive ? "text-primary" : (item as any).highlight ? "text-purple-400" : "text-slate-400 group-hover:text-white"
                                    )} />
                                    <span className="ml-3">{item.name}</span>
                                    {(item as any).highlight && (
                                        <span className="ml-auto text-xs bg-purple-500/30 px-2 py-0.5 rounded-full text-purple-300">NEW</span>
                                    )}
                                </Link>
                            </li>
                        );
                    })}
                </ul>

                <div className="mt-auto space-y-2 border-t border-slate-800 pt-4">

                    <Link
                        href="/settings"
                        className="flex items-center rounded-lg p-3 text-slate-400 transition-colors hover:bg-slate-800/50 hover:text-white"
                    >
                        <Settings className="h-5 w-5" />
                        <span className="ml-3">Settings</span>
                    </Link>
                </div>
            </div>
        </aside>
    );
}
