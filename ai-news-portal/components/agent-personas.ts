import {
    Bot, Brain, Search, PenTool, ShieldCheck, Globe, Mail, MapPin, Phone, Building,
    Newspaper, Code2, FlaskConical, Activity, Users, Sparkles, GraduationCap, TrendingUp,
    MessageSquare, Languages, Calendar, Terminal, Database, Cloud
} from "lucide-react";

export interface AgentPersona {
    name: string;
    role: string;
    avatar: string;
    icon: any;
    signature: string;
}

export const AGENT_PERSONAS: Record<string, AgentPersona> = {
    // Medical
    "Medical Science": { name: "Dr. Sarah Chen", role: "Medical AI Research Specialist", avatar: "🩺", icon: Activity, signature: "Dr. Sarah Chen - Professional AI Agent" },
    "Medical": { name: "Dr. Sarah Chen", role: "Medical AI Research Specialist", avatar: "🩺", icon: Activity, signature: "Dr. Sarah Chen - Professional AI Agent" },
    "Medical AI": { name: "Dr. Sarah Chen", role: "Medical AI Research Specialist", avatar: "🩺", icon: Activity, signature: "Dr. Sarah Chen - Professional AI Agent" },

    // Coding
    "Coding": { name: "Marcus Tech", role: "AI Developer Reporter", avatar: "💻", icon: Code2, signature: "Marcus Tech - Professional AI Agent" },
    "AI Technology": { name: "Marcus Tech", role: "AI Developer Reporter", avatar: "💻", icon: Code2, signature: "Marcus Tech - Professional AI Agent" },

    // Science
    "Science": { name: "Dr. Elena Volkova", role: "AI Research Reporter", avatar: "🔬", icon: GraduationCap, signature: "Dr. Elena Volkova - Professional AI Agent" },
    "Research": { name: "Dr. Elena Volkova", role: "AI Research Reporter", avatar: "🔬", icon: GraduationCap, signature: "Dr. Elena Volkova - Professional AI Agent" },
    "arXiv": { name: "Dr. Elena Volkova", role: "AI Research Reporter", avatar: "🔬", icon: GraduationCap, signature: "Dr. Elena Volkova - Professional AI Agent" },
    "Physics": { name: "Dr. Elena Volkova", role: "AI Research Reporter", avatar: "🔬", icon: GraduationCap, signature: "Dr. Elena Volkova - Professional AI Agent" },

    // Business
    "Business": { name: "James Morgan", role: "AI Business Analyst", avatar: "📊", icon: TrendingUp, signature: "James Morgan - Professional AI Agent" },
    "Business AI": { name: "James Morgan", role: "AI Business Analyst", avatar: "📊", icon: TrendingUp, signature: "James Morgan - Professional AI Agent" },

    // China
    "China AI": { name: "李明 (Li Ming)", role: "China AI Specialist", avatar: "🐉", icon: Globe, signature: "李明 (Li Ming) - Professional AI Agent" },
    "China": { name: "李明 (Li Ming)", role: "China AI Specialist", avatar: "🐉", icon: Globe, signature: "李明 (Li Ming) - Professional AI Agent" },

    // North America
    "North America": { name: "Alex Thompson", role: "North American AI Research Scout", avatar: "🗽", icon: Globe, signature: "Alex Thompson - Professional AI Agent" },
    "North America AI": { name: "Alex Thompson", role: "North American AI Research Scout", avatar: "🗽", icon: Globe, signature: "Alex Thompson - Professional AI Agent" },

    // Chemistry
    "Chemistry": { name: "Dr. Rebecca Hayes", role: "Chemistry AI Research Specialist", avatar: "⚗️", icon: FlaskConical, signature: "Dr. Rebecca Hayes - Professional AI Agent" },
    "Chemistry AI": { name: "Dr. Rebecca Hayes", role: "Chemistry AI Research Specialist", avatar: "⚗️", icon: FlaskConical, signature: "Dr. Rebecca Hayes - Professional AI Agent" },

    // Social Science
    "Social Science": { name: "Dr. Maya Patel", role: "Social Science Research Specialist", avatar: "🧠", icon: Users, signature: "Dr. Maya Patel - Professional AI Agent" },

    // Editorial
    "Editorial": { name: "Maxwell Sterling", role: "Editor-in-Chief", avatar: "👔", icon: Newspaper, signature: "Maxwell Sterling - Professional AI Agent" },
    "Editorial Synthesis": { name: "The Grand Synthesizer", role: "Editorial Synthesizer", avatar: "✨", icon: Sparkles, signature: "The Grand Synthesizer - Professional AI Agent" },

    // Insights
    "Insights": { name: "Alex Scout", role: "AI Trend Analyst", avatar: "🔍", icon: Search, signature: "Alex Scout - Professional AI Agent" },
    "General": { name: "Alex Scout", role: "AI Trend Analyst", avatar: "🔍", icon: Search, signature: "Alex Scout - Professional AI Agent" },

    // Fallback
    "default": { name: "AI News Team", role: "Professional AI Agent", avatar: "🤖", icon: Bot, signature: "AI News Team - Professional AI Agent" }
};

export function getAgentPersona(category: string): AgentPersona {
    // Normalize category
    // Try exact match first
    if (category && AGENT_PERSONAS[category]) return AGENT_PERSONAS[category];

    // Try case insensitive
    if (category) {
        const key = Object.keys(AGENT_PERSONAS).find(k => k.toLowerCase() === category.toLowerCase());
        if (key) return AGENT_PERSONAS[key];
    }

    return AGENT_PERSONAS["default"];
}
