"use client";

import { AgentControlPanel } from "@/components/AgentControlPanel";
import { SystemStatusWidget } from "@/components/SystemStatusWidget";
import { ScheduleViewer } from "@/components/ScheduleViewer";
import { AgentStatusMonitor } from "@/components/AgentStatusMonitor";
import { AgentSchedulerPanel } from "@/components/AgentSchedulerPanel";
import { AdminGuard } from "@/components/AdminGuard";
import { Shield, Zap, Brain, Calendar, Archive, Settings } from "lucide-react";
import { useState } from "react";

export default function AdminPage() {
    const [refreshKey, setRefreshKey] = useState(0);

    const handleRefresh = () => {
        setRefreshKey(prev => prev + 1);
    };

    return (
        <AdminGuard>
            <div className="mx-auto max-w-7xl space-y-8 px-4 py-8">
                {/* Header */}
                <div className="flex items-center justify-between border-b border-slate-800 pb-6">
                    <div>
                        <h1 className="flex items-center heading-hero text-white">
                            <Shield className="mr-2 md:mr-3 h-8 w-8 md:h-10 md:w-10 text-primary" />
                            Admin Control Panel
                        </h1>
                        <p className="mt-2 text-sm md:text-base text-slate-400">
                            Manage AI agents, monitor system status, and configure content generation
                        </p>
                    </div>
                    <div className="flex items-center space-x-4">
                        <div className="flex items-center space-x-2 rounded-lg bg-green-500/10 px-4 py-2 text-sm font-medium text-green-400">
                            <div className="h-2 w-2 animate-pulse rounded-full bg-green-500"></div>
                            <span className="hidden md:inline">System Online</span>
                        </div>
                        <button
                            onClick={() => {
                                localStorage.removeItem("access_token");
                                localStorage.removeItem("refresh_token");
                                sessionStorage.removeItem("admin_auth");
                                window.location.href = "/";
                            }}
                            className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-2 text-sm font-medium text-red-400 hover:bg-red-500/20 transition-colors"
                        >
                            Logout
                        </button>
                    </div>
                </div>

                {/* System Status Widget - NEW */}
                <SystemStatusWidget />

                {/* Two-Column Layout: Schedule + Activity */}
                <div className="grid gap-6 lg:grid-cols-2">
                    <ScheduleViewer />
                    <AgentStatusMonitor />
                </div>

                {/* Agent Scheduler Control - NEW */}
                <AgentSchedulerPanel />

                {/* Agent Control */}
                <section>
                    <div className="mb-6 flex items-center space-x-3">
                        <Zap className="h-6 w-6 text-primary" />
                        <h2 className="text-2xl font-bold text-white">Manual Agent Triggers</h2>
                    </div>
                    <AgentControlPanel onRefresh={handleRefresh} />
                </section>

                {/* Quick Actions - Enhanced */}
                <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                    <div className="mb-4 flex items-center space-x-3">
                        <Settings className="h-6 w-6 text-primary" />
                        <h3 className="text-xl font-bold text-white">Quick Actions</h3>
                    </div>
                    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                        <a
                            href="/mgmt-ee564b159e92074dc4017d2bf4a8c7c1/grandmaster"
                            className="flex items-center justify-between rounded-lg border border-purple-500/30 bg-purple-950/10 p-4 transition-colors hover:border-purple-500/50 hover:bg-purple-950/20"
                        >
                            <div className="flex items-center space-x-3">
                                <Brain className="h-5 w-5 text-purple-400" />
                                <span className="font-medium text-white">Grandmaster</span>
                            </div>
                            <span className="text-purple-400">→</span>
                        </a>

                        <a
                            href="/mgmt-ee564b159e92074dc4017d2bf4a8c7c1/security"
                            className="flex items-center justify-between rounded-lg border border-green-500/30 bg-green-950/10 p-4 transition-colors hover:border-green-500/50 hover:bg-green-950/20"
                        >
                            <div className="flex items-center space-x-3">
                                <Shield className="h-5 w-5 text-green-400" />
                                <span className="font-medium text-white">Security / 2FA</span>
                            </div>
                            <span className="text-green-400">→</span>
                        </a>

                        <a
                            href="/archive"
                            className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-950 p-4 transition-colors hover:border-primary/50 hover:bg-slate-900"
                        >
                            <div className="flex items-center space-x-3">
                                <Archive className="h-5 w-5 text-slate-400" />
                                <span className="font-medium text-white">Archive</span>
                            </div>
                            <span className="text-primary">→</span>
                        </a>

                        <a
                            href="/calendar"
                            className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-950 p-4 transition-colors hover:border-primary/50 hover:bg-slate-900"
                        >
                            <div className="flex items-center space-x-3">
                                <Calendar className="h-5 w-5 text-slate-400" />
                                <span className="font-medium text-white">Calendar</span>
                            </div>
                            <span className="text-primary">→</span>
                        </a>
                    </div>
                </section>
            </div>
        </AdminGuard>
    );
}
