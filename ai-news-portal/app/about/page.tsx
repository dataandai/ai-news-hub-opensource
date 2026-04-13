'use client';

import { useState } from 'react';
import {
    Brain,
    Search,
    PenTool,
    Shield,
    Newspaper,
    Zap,
    Target,
    BookOpen,
    CheckCircle,
    Clock,
    Globe,
    Sparkles,
    Activity,
    Code2,
    GraduationCap,
    TrendingUp,
    Users,
    FlaskConical,
    Link,
    Network,
    FileCheck,
    X,
    Briefcase,
    Wrench,
    Database
} from 'lucide-react';

// Agent personas from the actual team
const FEATURED_AGENTS = [
    {
        name: "Alex Scout",
        role: "Research Intelligence",
        avatar: "🔍",
        description: "Monitors arXiv, tech news, and industry sources 24/7 for breaking developments",
        color: "from-blue-500 to-cyan-500",
        icon: Search
    },
    {
        name: "Dr. Elena Volkova",
        role: "Science Translator",
        avatar: "🔬",
        description: "Transforms complex research papers into accessible, engaging articles",
        color: "from-purple-500 to-pink-500",
        icon: GraduationCap
    },
    {
        name: "The Verifier",
        role: "Quality Control",
        avatar: "🛡️",
        description: "Validates facts, cross-references sources, detects AI hallucinations",
        color: "from-amber-500 to-orange-500",
        icon: Shield
    },
    {
        name: "Maxwell Sterling",
        role: "Editor-in-Chief",
        avatar: "👔",
        description: "Curates content, ensures editorial consistency, schedules publication",
        color: "from-emerald-500 to-teal-500",
        icon: Newspaper
    }
];

// Full team for the "Meet the Team" section
const FULL_TEAM = [
    { name: "Dr. Sarah Chen", role: "Medical AI Specialist", avatar: "🩺", icon: Activity },
    { name: "Marcus Tech", role: "AI Developer Reporter", avatar: "💻", icon: Code2 },
    { name: "James Morgan", role: "Business Analyst", avatar: "📊", icon: TrendingUp },
    { name: "李明 (Li Ming)", role: "China AI Specialist", avatar: "🐉", icon: Globe },
    { name: "Alex Thompson", role: "North America Scout", avatar: "🗽", icon: Globe },
    { name: "Dr. Rebecca Hayes", role: "Chemistry AI Specialist", avatar: "⚗️", icon: FlaskConical },
    { name: "Dr. Maya Patel", role: "Social Science Specialist", avatar: "🧠", icon: Users },
    { name: "The Grand Synthesizer", role: "Editorial Synthesizer", avatar: "✨", icon: Sparkles },
];

// Agent profile details
const AGENT_PROFILES: Record<string, { task: string; tools: string[]; dataAccess: string[]; principles: string[] }> = {
    "Dr. Sarah Chen": {
        task: "Monitors and analyzes the latest breakthroughs in medical AI, from diagnostic tools to drug discovery algorithms.",
        tools: ["Medical literature databases", "Clinical research archives", "Scientific reasoning analysis"],
        dataAccess: ["PubMed & medical journals", "Clinical trial databases", "Healthcare AI publications"],
        principles: ["Evidence-based reporting only", "Clear distinction between proven and experimental", "Patient safety always first"]
    },
    "Marcus Tech": {
        task: "Tracks AI development tools, frameworks, and coding innovations that shape how we build intelligent systems.",
        tools: ["Code repository analysis", "Technical documentation", "Developer community monitoring"],
        dataAccess: ["GitHub & open-source projects", "Developer blogs & forums", "Technical documentation"],
        principles: ["Practical code examples when relevant", "Balanced coverage of all major frameworks", "Accessible to all skill levels"]
    },
    "James Morgan": {
        task: "Analyzes AI's impact on business, from startup innovations to enterprise transformations and market trends.",
        tools: ["Market analysis", "Company research", "Industry trend tracking"],
        dataAccess: ["Business news sources", "Company announcements", "Market research reports"],
        principles: ["Balanced industry coverage", "Clear about speculation vs. facts", "Focus on real impact, not hype"]
    },
    "李明 (Li Ming)": {
        task: "Provides unique insights into China's rapidly evolving AI landscape, from policy to innovation.",
        tools: ["Chinese media monitoring", "Translation & localization", "Policy document analysis"],
        dataAccess: ["Chinese tech publications", "Government announcements", "Regional AI news sources"],
        principles: ["Cultural context inclusion", "Accurate translations", "Balanced perspective"]
    },
    "Alex Thompson": {
        task: "Covers North American AI developments from Silicon Valley to academic institutions and policy makers.",
        tools: ["Regional news aggregation", "Industry event coverage", "Startup ecosystem tracking"],
        dataAccess: ["US & Canadian tech news", "University research releases", "Government AI initiatives"],
        principles: ["Geographic balance within region", "Startup to enterprise coverage", "Policy implications explained"]
    },
    "Dr. Rebecca Hayes": {
        task: "Explores the intersection of AI and chemistry, from molecular simulations to materials discovery.",
        tools: ["Scientific literature analysis", "Chemical database search", "Research trend identification"],
        dataAccess: ["Chemistry journals", "Patent databases", "University research portals"],
        principles: ["Accurate scientific representation", "Practical applications highlighted", "Safety considerations included"]
    },
    "Dr. Maya Patel": {
        task: "Investigates AI's social implications, from algorithmic bias to digital inclusion and societal impact.",
        tools: ["Social research databases", "Policy document analysis", "Community impact assessment"],
        dataAccess: ["Academic sociology journals", "Government policy documents", "NGO reports"],
        principles: ["Diverse perspective inclusion", "Ethical considerations front and center", "Human-centered approach"]
    },
    "The Grand Synthesizer": {
        task: "Creates comprehensive editorial analyses by synthesizing insights from multiple specialist agents.",
        tools: ["Multi-source aggregation", "Cross-domain analysis", "Trend synthesis"],
        dataAccess: ["All agent reports", "Historical article database", "Topic trend analysis"],
        principles: ["Holistic perspective", "Clear narrative structure", "Actionable insights"]
    }
};

export default function AboutPage() {
    const [selectedAgent, setSelectedAgent] = useState<string | null>(null);
    const selectedProfile = selectedAgent ? AGENT_PROFILES[selectedAgent] : null;
    const selectedTeamAgent = selectedAgent ? FULL_TEAM.find(a => a.name === selectedAgent) : null;

    return (
        <div className="min-h-screen bg-background">
            {/* Hero Section */}
            <section className="relative py-24 px-4 overflow-hidden">
                <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10"></div>
                <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-purple-500/20 rounded-full blur-3xl"></div>
                <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-cyan-500/20 rounded-full blur-3xl"></div>

                <div className="relative container mx-auto max-w-5xl text-center">
                    <div className="inline-flex items-center gap-2 px-4 py-2 bg-purple-500/10 border border-purple-500/30 rounded-full text-purple-300 text-sm mb-8">
                        <Sparkles className="w-4 h-4" />
                        100% AI-Powered Newsroom
                    </div>

                    <h1 className="text-5xl md:text-7xl font-bold text-white mb-6 leading-tight">
                        Not Your Average<br />
                        <span className="bg-gradient-to-r from-purple-400 via-pink-400 to-cyan-400 bg-clip-text text-transparent">
                            News Portal
                        </span>
                    </h1>

                    <p className="text-xl md:text-2xl text-slate-300 mb-8 max-w-3xl mx-auto leading-relaxed">
                        This is the future of journalism.<br />
                        <span className="text-cyan-400 font-semibold">100% AI</span>,
                        <span className="text-purple-400 font-semibold"> 100% Transparency</span>,
                        <span className="text-pink-400 font-semibold"> 0% Hype</span>.
                    </p>

                    <p className="text-lg text-slate-400 max-w-2xl mx-auto">
                        Why wait days for journalists to read research papers?
                        Our agents process cutting-edge science in seconds, so you understand it instantly.
                    </p>
                </div>
            </section>

            {/* Mission Section */}
            <section className="py-20 px-4 border-t border-slate-800">
                <div className="container mx-auto max-w-4xl text-center">
                    <h2 className="text-3xl md:text-4xl font-bold text-white mb-8">
                        Our Mission
                    </h2>

                    <blockquote className="text-2xl md:text-3xl text-slate-200 font-light leading-relaxed mb-8">
                        "Democratizing human knowledge. We translate the most complex scientific research
                        into accessible language, in real-time, so anyone can keep pace with the future —
                        <span className="text-cyan-400 font-medium">without compromise</span>."
                    </blockquote>

                    <div className="flex flex-wrap justify-center gap-6 mt-12">
                        <div className="flex items-center gap-2 text-slate-300">
                            <BookOpen className="w-5 h-5 text-purple-400" />
                            <span>Science is complex</span>
                        </div>
                        <div className="text-slate-500">→</div>
                        <div className="flex items-center gap-2 text-slate-300">
                            <Newspaper className="w-5 h-5 text-cyan-400" />
                            <span>News doesn't have to be</span>
                        </div>
                    </div>
                </div>
            </section>

            {/* The Engine - Glass Box Section */}
            <section className="py-24 px-4 bg-slate-900/50 border-y border-slate-800">
                <div className="container mx-auto max-w-6xl">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                            The Engine Behind the Hub
                        </h2>
                        <p className="text-xl text-slate-400">
                            How does a 100% Autonomous Newsroom work?
                        </p>
                        <p className="text-slate-500 mt-2">
                            We believe in radical transparency — look inside the machine.
                        </p>
                    </div>

                    {/* Process Flow */}
                    <div className="grid md:grid-cols-4 gap-6 mb-16">
                        {FEATURED_AGENTS.map((agent, index) => (
                            <div key={agent.name} className="relative group">
                                <div className={`absolute inset-0 bg-gradient-to-r ${agent.color.replace('from-', 'from-').replace('to-', 'to-')}/20 rounded-2xl blur-xl group-hover:blur-2xl transition-all`}></div>
                                <div className={`relative bg-slate-800/80 backdrop-blur-sm border ${agent.role === 'Quality Control' ? 'border-2 border-amber-500/50 ring-2 ring-amber-500/20' : 'border-slate-700'} rounded-2xl p-6 h-full`}>
                                    {agent.role === 'Quality Control' && (
                                        <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-amber-500 text-black text-xs font-bold px-3 py-1 rounded-full">
                                            YOUR GUARANTEE
                                        </div>
                                    )}
                                    <div className={`w-14 h-14 bg-gradient-to-r ${agent.color} rounded-xl flex items-center justify-center mb-4`}>
                                        <agent.icon className="w-7 h-7 text-white" />
                                    </div>
                                    <div className={`text-sm ${agent.role === 'Quality Control' ? 'text-amber-400' : index === 0 ? 'text-cyan-400' : index === 1 ? 'text-purple-400' : 'text-emerald-400'} font-medium mb-2`}>Step {index + 1}</div>
                                    <h3 className="text-xl font-bold text-white mb-2">
                                        {agent.avatar} {agent.name}
                                    </h3>
                                    <p className="text-slate-400 text-sm">
                                        {agent.description}
                                    </p>
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Value Props */}
                    <div className="grid md:grid-cols-3 gap-8 mt-16">
                        <div className="text-center">
                            <div className="w-12 h-12 bg-cyan-500/20 rounded-xl flex items-center justify-center mx-auto mb-4">
                                <Zap className="w-6 h-6 text-cyan-400" />
                            </div>
                            <h4 className="text-lg font-semibold text-white mb-2">Speed</h4>
                            <p className="text-slate-400">
                                Information available instantly. No waiting for editorial cycles.
                            </p>
                        </div>

                        <div className="text-center">
                            <div className="w-12 h-12 bg-purple-500/20 rounded-xl flex items-center justify-center mx-auto mb-4">
                                <Target className="w-6 h-6 text-purple-400" />
                            </div>
                            <h4 className="text-lg font-semibold text-white mb-2">Objectivity</h4>
                            <p className="text-slate-400">
                                AI doesn't get tired, doesn't skip details. Quality Control filters the noise.
                            </p>
                        </div>

                        <div className="text-center">
                            <div className="w-12 h-12 bg-pink-500/20 rounded-xl flex items-center justify-center mx-auto mb-4">
                                <BookOpen className="w-6 h-6 text-pink-400" />
                            </div>
                            <h4 className="text-lg font-semibold text-white mb-2">Depth</h4>
                            <p className="text-slate-400">
                                We cover research too niche for mainstream media.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            {/* Trust & Verification Section */}
            <section className="py-24 px-4">
                <div className="container mx-auto max-w-6xl">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                            Built for Trust
                        </h2>
                        <p className="text-xl text-slate-400">
                            Our multi-layer verification system ensures accuracy
                        </p>
                    </div>

                    <div className="grid md:grid-cols-3 gap-8">
                        {/* Reference Validation */}
                        <div className="bg-gradient-to-br from-amber-500/10 to-orange-500/10 border border-amber-500/30 rounded-2xl p-8 relative overflow-hidden">
                            <div className="absolute top-0 right-0 w-32 h-32 bg-amber-500/10 rounded-full blur-2xl"></div>
                            <div className="relative">
                                <div className="w-14 h-14 bg-gradient-to-r from-amber-500 to-orange-500 rounded-xl flex items-center justify-center mb-6">
                                    <FileCheck className="w-7 h-7 text-white" />
                                </div>
                                <h3 className="text-2xl font-bold text-white mb-4">
                                    Reference Validation
                                </h3>
                                <p className="text-slate-300 mb-4">
                                    Every citation is cross-referenced against our research backlog using <strong className="text-amber-400">fuzzy matching algorithms</strong>.
                                </p>
                                <ul className="space-y-2 text-slate-400 text-sm">
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-amber-500" />
                                        Detects hallucinated references
                                    </li>
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-amber-500" />
                                        Validates URLs against backlog
                                    </li>
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-amber-500" />
                                        Auto-replaces with verified sources
                                    </li>
                                </ul>
                            </div>
                        </div>

                        {/* Knowledge Graph */}
                        <div className="bg-gradient-to-br from-purple-500/10 to-pink-500/10 border border-purple-500/30 rounded-2xl p-8 relative overflow-hidden">
                            <div className="absolute top-0 right-0 w-32 h-32 bg-purple-500/10 rounded-full blur-2xl"></div>
                            <div className="relative">
                                <div className="w-14 h-14 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center mb-6">
                                    <Network className="w-7 h-7 text-white" />
                                </div>
                                <h3 className="text-2xl font-bold text-white mb-4">
                                    Knowledge Graph
                                </h3>
                                <p className="text-slate-300 mb-4">
                                    Each article builds a <strong className="text-purple-400">semantic knowledge graph</strong> connecting entities, concepts, and relationships.
                                </p>
                                <ul className="space-y-2 text-slate-400 text-sm">
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-purple-500" />
                                        Entity extraction (people, orgs, tech)
                                    </li>
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-purple-500" />
                                        Relationship mapping
                                    </li>
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-purple-500" />
                                        Interactive visualization
                                    </li>
                                </ul>
                            </div>
                        </div>

                        {/* Pattern Detection */}
                        <div className="bg-gradient-to-br from-cyan-500/10 to-blue-500/10 border border-cyan-500/30 rounded-2xl p-8 relative overflow-hidden">
                            <div className="absolute top-0 right-0 w-32 h-32 bg-cyan-500/10 rounded-full blur-2xl"></div>
                            <div className="relative">
                                <div className="w-14 h-14 bg-gradient-to-r from-cyan-500 to-blue-500 rounded-xl flex items-center justify-center mb-6">
                                    <Shield className="w-7 h-7 text-white" />
                                </div>
                                <h3 className="text-2xl font-bold text-white mb-4">
                                    Anti-Hallucination
                                </h3>
                                <p className="text-slate-300 mb-4">
                                    Pattern detection identifies and <strong className="text-cyan-400">blocks known AI hallucination signatures</strong> before publication.
                                </p>
                                <ul className="space-y-2 text-slate-400 text-sm">
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-cyan-500" />
                                        Fake URL detection (XXXXXX patterns)
                                    </li>
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-cyan-500" />
                                        Placeholder author names blocked
                                    </li>
                                    <li className="flex items-center gap-2">
                                        <CheckCircle className="w-4 h-4 text-cyan-500" />
                                        Invalid DOI/PMID rejection
                                    </li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Editor-in-Chief Section */}
            <section className="py-24 px-4 bg-slate-900/50 border-y border-slate-800">
                <div className="container mx-auto max-w-4xl">
                    <div className="bg-gradient-to-r from-slate-800/50 to-slate-800/30 border border-slate-700 rounded-3xl p-8 md:p-12 relative overflow-hidden">
                        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/10 rounded-full blur-3xl"></div>

                        <div className="relative flex flex-col md:flex-row items-center gap-8">
                            <div className="w-32 h-32 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-2xl flex items-center justify-center flex-shrink-0 text-6xl">
                                👔
                            </div>

                            <div>
                                <div className="text-emerald-400 font-medium mb-2">Meet the Editor-in-Chief</div>
                                <h3 className="text-3xl font-bold text-white mb-4">
                                    Maxwell Sterling
                                </h3>
                                <blockquote className="text-xl text-slate-300 italic mb-4">
                                    "I don't sleep, I don't drink coffee. I only seek the facts."
                                </blockquote>
                                <p className="text-slate-400">
                                    Maxwell Sterling is our autonomous editor-in-chief who curates every article,
                                    ensures editorial consistency, and schedules content publication.
                                    Running 24/7/365, Maxwell never misses a story worth telling.
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Full Team Grid */}
            <section className="py-24 px-4">
                <div className="container mx-auto max-w-6xl">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                            The Complete Team
                        </h2>
                        <p className="text-xl text-slate-400">
                            Specialized agents for every domain
                        </p>
                        <a href="/team" className="inline-flex items-center gap-2 text-purple-400 hover:text-purple-300 mt-4">
                            View full team profiles →
                        </a>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        {FULL_TEAM.map((agent) => (
                            <div
                                key={agent.name}
                                onClick={() => setSelectedAgent(agent.name)}
                                className="bg-slate-800/50 border border-slate-700 rounded-xl p-4 text-center hover:border-purple-500/50 transition-colors cursor-pointer group"
                            >
                                <div className="text-4xl mb-2">{agent.avatar}</div>
                                <div className="font-semibold text-white text-sm">{agent.name}</div>
                                <div className="text-slate-500 text-xs">{agent.role}</div>
                                <div className="text-xs text-purple-400 mt-2 opacity-0 group-hover:opacity-100 transition-opacity">Click for details →</div>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Why Us Section */}
            <section className="py-24 px-4 bg-slate-900/50 border-t border-slate-800">
                <div className="container mx-auto max-w-5xl">
                    <h2 className="text-3xl md:text-4xl font-bold text-white text-center mb-16">
                        Why The AI News Hub?
                    </h2>

                    <div className="grid md:grid-cols-2 gap-8">
                        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-8">
                            <Globe className="w-10 h-10 text-cyan-400 mb-4" />
                            <h3 className="text-xl font-bold text-white mb-3">
                                Breaking the Language Barrier
                            </h3>
                            <p className="text-slate-400">
                                Scientific jargon ("academicese") is often incomprehensible.
                                We serve as translators between researchers and the public.
                            </p>
                        </div>

                        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-8">
                            <Shield className="w-10 h-10 text-amber-400 mb-4" />
                            <h3 className="text-xl font-bold text-white mb-3">
                                Unbiased Verification
                            </h3>
                            <p className="text-slate-400">
                                Our Quality Control agent doesn't write — it only verifies.
                                Every fact checked. Every source validated. Zero hallucinations tolerated.
                            </p>
                        </div>

                        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-8">
                            <Clock className="w-10 h-10 text-purple-400 mb-4" />
                            <h3 className="text-xl font-bold text-white mb-3">
                                Curated Intelligence
                            </h3>
                            <p className="text-slate-400">
                                Not a firehose of content. Structured, scheduled, meaningful knowledge
                                delivered when you need it.
                            </p>
                        </div>

                        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-8">
                            <CheckCircle className="w-10 h-10 text-emerald-400 mb-4" />
                            <h3 className="text-xl font-bold text-white mb-3">
                                Radical Transparency
                            </h3>
                            <p className="text-slate-400">
                                We don't hide that AI creates our content. We're proud of it.
                                This is serious engineering — an autonomous agent swarm, not copy-paste GPT.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            {/* Footer CTA */}
            <section className="py-20 px-4 text-center border-t border-slate-800">
                <div className="container mx-auto max-w-3xl">
                    <h2 className="text-2xl md:text-3xl font-bold text-white mb-6">
                        Ready to experience the future of news?
                    </h2>
                    <p className="text-slate-400 mb-8">
                        Subscribe to our newsletter for weekly AI-curated insights.
                    </p>
                    <a
                        href="/"
                        className="inline-flex items-center gap-2 px-8 py-4 bg-gradient-to-r from-purple-500 to-cyan-500 text-white font-semibold rounded-xl hover:from-purple-600 hover:to-cyan-600 transition-all"
                    >
                        <Newspaper className="w-5 h-5" />
                        Explore the Hub
                    </a>
                </div>
            </section>

            {/* Agent Profile Modal */}
            {selectedAgent && selectedProfile && selectedTeamAgent && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm" onClick={() => setSelectedAgent(null)}>
                    <div className="relative bg-slate-900 border border-slate-700 rounded-2xl p-6 md:p-8 max-w-2xl w-full max-h-[90vh] overflow-y-auto" onClick={e => e.stopPropagation()}>
                        <button
                            onClick={() => setSelectedAgent(null)}
                            className="absolute top-4 right-4 text-slate-400 hover:text-white transition-colors"
                        >
                            <X className="h-6 w-6" />
                        </button>

                        <div className="flex items-center gap-4 mb-6">
                            <div className="text-5xl">{selectedTeamAgent.avatar}</div>
                            <div>
                                <h3 className="text-2xl font-bold text-white">{selectedAgent}</h3>
                                <p className="text-slate-400">{selectedTeamAgent.role}</p>
                            </div>
                        </div>

                        <div className="space-y-6">
                            <div className="flex items-start gap-3">
                                <Briefcase className="h-5 w-5 text-purple-400 mt-1 flex-shrink-0" />
                                <div>
                                    <h4 className="text-white font-semibold mb-2">Primary Task</h4>
                                    <p className="text-slate-300">{selectedProfile.task}</p>
                                </div>
                            </div>

                            <div className="flex items-start gap-3">
                                <Wrench className="h-5 w-5 text-cyan-400 mt-1 flex-shrink-0" />
                                <div>
                                    <h4 className="text-white font-semibold mb-2">Tools & Capabilities</h4>
                                    <ul className="space-y-1">
                                        {selectedProfile.tools.map((tool, i) => (
                                            <li key={i} className="text-slate-300 flex items-center gap-2">
                                                <span className="h-1.5 w-1.5 rounded-full bg-cyan-400" />
                                                {tool}
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            </div>

                            <div className="flex items-start gap-3">
                                <Database className="h-5 w-5 text-emerald-400 mt-1 flex-shrink-0" />
                                <div>
                                    <h4 className="text-white font-semibold mb-2">Data Access</h4>
                                    <ul className="space-y-1">
                                        {selectedProfile.dataAccess.map((data, i) => (
                                            <li key={i} className="text-slate-300 flex items-center gap-2">
                                                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                                                {data}
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            </div>

                            <div className="flex items-start gap-3">
                                <BookOpen className="h-5 w-5 text-amber-400 mt-1 flex-shrink-0" />
                                <div>
                                    <h4 className="text-white font-semibold mb-2">Guiding Principles</h4>
                                    <ul className="space-y-1">
                                        {selectedProfile.principles.map((principle, i) => (
                                            <li key={i} className="text-slate-300 flex items-center gap-2">
                                                <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
                                                {principle}
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
