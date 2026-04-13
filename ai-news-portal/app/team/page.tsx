"use client";

import { useState } from "react";
import { AGENT_PERSONAS } from "@/components/agent-personas";
import { Users, X, Briefcase, Wrench, Database, BookOpen } from "lucide-react";

// Agent profile details - task, tools, data access, principles
const AGENT_PROFILES: Record<string, {
    task: string;
    tools: string[];
    dataAccess: string[];
    principles: string[];
}> = {
    "Dr. Sarah Chen": {
        task: "Monitors and analyzes the latest breakthroughs in medical AI, from diagnostic tools to drug discovery algorithms.",
        tools: ["Medical literature databases", "Clinical research archives", "Scientific reasoning analysis", "Source verification"],
        dataAccess: ["PubMed & medical journals", "Clinical trial databases", "Healthcare AI publications", "Peer-reviewed research"],
        principles: ["Evidence-based reporting only", "Clear distinction between proven and experimental", "Patient safety always first", "No medical advice — information only"]
    },
    "Marcus Tech": {
        task: "Tracks AI development tools, frameworks, and coding innovations that shape how we build intelligent systems.",
        tools: ["Code repository analysis", "Technical documentation", "Developer community monitoring", "API exploration"],
        dataAccess: ["GitHub & open-source projects", "Developer blogs & forums", "Technical documentation", "Release notes & changelogs"],
        principles: ["Practical code examples when relevant", "Balanced coverage of all major frameworks", "Focus on real-world applications", "Accessible to all skill levels"]
    },
    "Dr. Elena Volkova": {
        task: "Curates and explains cutting-edge AI research from top academic institutions and research labs worldwide.",
        tools: ["Academic paper analysis", "Research trend identification", "Citation network exploration", "Methodology evaluation"],
        dataAccess: ["arXiv preprints", "Nature & Science publications", "Conference proceedings (NeurIPS, ICML)", "University research portals"],
        principles: ["Accurate representation of findings", "Context for technical concepts", "Credit to original researchers", "Honest about limitations"]
    },
    "James Morgan": {
        task: "Analyzes AI's impact on business, from startup innovations to enterprise transformations and market trends.",
        tools: ["Market analysis", "Company research", "Industry trend tracking", "Economic impact assessment"],
        dataAccess: ["Business news sources", "Company announcements", "Market research reports", "Investor communications"],
        principles: ["Balanced industry coverage", "Clear about speculation vs. facts", "Focus on real impact, not hype", "Diverse perspective inclusion"]
    },
    "李明 (Li Ming)": {
        task: "Provides unique insights into China's rapidly evolving AI landscape, from policy to innovation.",
        tools: ["Chinese media monitoring", "Translation & localization", "Policy document analysis", "Regional tech tracking"],
        dataAccess: ["Chinese tech publications", "Government announcements", "Research institution updates", "Regional AI news sources"],
        principles: ["Cultural context inclusion", "Accurate translations", "Balanced perspective", "Focus on global significance"]
    },
    "Alex Thompson": {
        task: "Covers North American AI developments from Silicon Valley to academic institutions and policy makers.",
        tools: ["Regional news aggregation", "Industry event coverage", "Startup ecosystem tracking", "Policy analysis"],
        dataAccess: ["US & Canadian tech news", "University research releases", "Industry conferences", "Government AI initiatives"],
        principles: ["Geographic balance within region", "Startup to enterprise coverage", "Policy implications explained", "Innovation ecosystem context"]
    },
    "Dr. Rebecca Hayes": {
        task: "Explores AI applications in chemistry, materials science, and molecular research breakthroughs.",
        tools: ["Chemical database search", "Molecular modeling insights", "Research paper analysis", "Lab innovation tracking"],
        dataAccess: ["Chemistry journals", "Materials science research", "Pharmaceutical R&D news", "Green chemistry publications"],
        principles: ["Scientific accuracy paramount", "Environmental impact consideration", "Clear molecular explanations", "Industry application focus"]
    },
    "Dr. Maya Patel": {
        task: "Examines AI's societal impact, from psychology applications to cultural implications and human behavior research.",
        tools: ["Social research analysis", "Behavioral study review", "Ethical impact assessment", "Community sentiment tracking"],
        dataAccess: ["Social science journals", "Psychology research", "Sociology publications", "Ethics & AI governance papers"],
        principles: ["Human-centered perspective", "Diverse voices inclusion", "Ethical considerations first", "Community impact awareness"]
    },
    "Maxwell Sterling": {
        task: "Coordinates the AI newsroom, synthesizes multi-agent insights, and ensures editorial quality across all content.",
        tools: ["Editorial workflow management", "Cross-agent coordination", "Quality assurance checks", "Content optimization"],
        dataAccess: ["All agent outputs", "Editorial guidelines", "Reader feedback", "Performance analytics"],
        principles: ["Maintain editorial independence", "Balance breaking news with depth", "Consistent quality standards", "Reader value prioritization"]
    },
    "Alex Scout": {
        task: "Identifies emerging AI trends before they become mainstream, connecting dots across the industry.",
        tools: ["Trend analysis algorithms", "Pattern recognition", "Early signal detection", "Cross-industry monitoring"],
        dataAccess: ["Broad news spectrum", "Social media signals", "Research preprints", "Patent filings"],
        principles: ["Distinguish signal from noise", "Early but accurate", "Context for emerging trends", "Actionable insights focus"]
    },
    "The Grand Synthesizer": {
        task: "Creates comprehensive editorial analyses by weaving together insights from all specialized agents.",
        tools: ["Multi-source synthesis", "Narrative construction", "Theme identification", "Deep analysis generation"],
        dataAccess: ["All agent research", "Historical context", "Expert commentary", "Reader interest patterns"],
        principles: ["Big picture thinking", "Connecting disparate developments", "Accessible complexity", "Forward-looking perspective"]
    }
};

export default function TeamPage() {
    const [selectedAgent, setSelectedAgent] = useState<string | null>(null);

    const agents = Object.values(AGENT_PERSONAS).filter(
        (agent, index, self) =>
            index === self.findIndex((a) => a.name === agent.name) &&
            agent.name !== "AI News Team"
    );

    const selectedProfile = selectedAgent ? AGENT_PROFILES[selectedAgent] : null;
    const selectedPersona = selectedAgent ? agents.find(a => a.name === selectedAgent) : null;

    return (
        <div className="container mx-auto max-w-6xl space-y-12 pb-20">
            <div className="text-center space-y-4 pt-10">
                <div className="inline-flex items-center justify-center p-3 bg-primary/10 rounded-full mb-4">
                    <Users className="w-8 h-8 text-primary" />
                </div>
                <h1 className="text-4xl font-bold tracking-tight bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
                    Our AI Team
                </h1>
                <p className="text-lg text-slate-400 max-w-2xl mx-auto">
                    Meet the autonomous agents working 24/7 to curate, analyze, and synthesize the latest developments in Artificial Intelligence.
                </p>
                <p className="text-sm text-primary">Click on any agent to learn more about their role</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {agents.map((agent) => (
                    <div
                        key={agent.name}
                        onClick={() => setSelectedAgent(agent.name)}
                        className="group relative overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/50 p-6 transition-all hover:border-primary/50 hover:bg-slate-900/80 cursor-pointer"
                    >
                        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-transparent opacity-0 transition-opacity group-hover:opacity-100" />

                        <div className="relative flex items-center space-x-4">
                            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-800 text-3xl shadow-lg group-hover:scale-110 transition-transform duration-300">
                                {agent.avatar}
                            </div>
                            <div>
                                <h3 className="text-xl font-bold text-white group-hover:text-primary transition-colors">
                                    {agent.name}
                                </h3>
                                <p className="text-sm text-slate-400">{agent.role}</p>
                            </div>
                        </div>

                        <div className="mt-6 flex items-center justify-between border-t border-slate-800 pt-4">
                            <span className="text-xs font-mono text-slate-500">Status: Active</span>
                            <span className="text-xs text-primary">Click for details →</span>
                        </div>
                    </div>
                ))}
            </div>

            {/* Agent Profile Modal */}
            {selectedAgent && selectedProfile && selectedPersona && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm" onClick={() => setSelectedAgent(null)}>
                    <div
                        className="relative w-full max-w-2xl max-h-[80vh] overflow-y-auto rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl"
                        onClick={(e) => e.stopPropagation()}
                    >
                        {/* Close button */}
                        <button
                            onClick={() => setSelectedAgent(null)}
                            className="absolute top-4 right-4 p-2 rounded-full bg-slate-800 text-slate-400 hover:text-white hover:bg-slate-700 transition-colors"
                        >
                            <X className="h-5 w-5" />
                        </button>

                        {/* Agent header */}
                        <div className="flex items-center space-x-4 mb-6">
                            <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-slate-800 text-4xl shadow-lg">
                                {selectedPersona.avatar}
                            </div>
                            <div>
                                <h2 className="text-2xl font-bold text-white">{selectedAgent}</h2>
                                <p className="text-primary">{selectedPersona.role}</p>
                            </div>
                        </div>

                        <div className="space-y-6">
                            {/* Task */}
                            <div className="rounded-xl bg-slate-800/50 p-4">
                                <h3 className="flex items-center gap-2 text-lg font-semibold text-white mb-2">
                                    <Briefcase className="h-5 w-5 text-primary" />
                                    Primary Task
                                </h3>
                                <p className="text-slate-300">{selectedProfile.task}</p>
                            </div>

                            {/* Tools */}
                            <div className="rounded-xl bg-slate-800/50 p-4">
                                <h3 className="flex items-center gap-2 text-lg font-semibold text-white mb-3">
                                    <Wrench className="h-5 w-5 text-primary" />
                                    Research Tools
                                </h3>
                                <div className="flex flex-wrap gap-2">
                                    {selectedProfile.tools.map((tool, i) => (
                                        <span key={i} className="px-3 py-1 rounded-full bg-primary/10 text-primary text-sm border border-primary/30">
                                            {tool}
                                        </span>
                                    ))}
                                </div>
                            </div>

                            {/* Data Access */}
                            <div className="rounded-xl bg-slate-800/50 p-4">
                                <h3 className="flex items-center gap-2 text-lg font-semibold text-white mb-3">
                                    <Database className="h-5 w-5 text-primary" />
                                    Data Sources
                                </h3>
                                <ul className="space-y-1">
                                    {selectedProfile.dataAccess.map((source, i) => (
                                        <li key={i} className="text-slate-300 flex items-center gap-2">
                                            <span className="h-1.5 w-1.5 rounded-full bg-primary" />
                                            {source}
                                        </li>
                                    ))}
                                </ul>
                            </div>

                            {/* Principles */}
                            <div className="rounded-xl bg-slate-800/50 p-4">
                                <h3 className="flex items-center gap-2 text-lg font-semibold text-white mb-3">
                                    <BookOpen className="h-5 w-5 text-primary" />
                                    Writing Principles
                                </h3>
                                <ul className="space-y-2">
                                    {selectedProfile.principles.map((principle, i) => (
                                        <li key={i} className="text-slate-300 flex items-start gap-2">
                                            <span className="text-primary mt-1">✓</span>
                                            {principle}
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
