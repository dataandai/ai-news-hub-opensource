"use client";

import { useState, useEffect } from "react";
import { Check, Loader2, Save } from "lucide-react";
import { cn } from "@/lib/utils";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Available categories for newsletter
const CATEGORIES = [
    { id: "Coding", name: "Coding & Dev", icon: "💻", color: "from-blue-500 to-cyan-500" },
    { id: "Science", name: "AI Science", icon: "🔬", color: "from-purple-500 to-pink-500" },
    { id: "Medical AI", name: "Medical AI", icon: "🏥", color: "from-red-500 to-orange-500" },
    { id: "Chemistry", name: "Chemistry", icon: "⚗️", color: "from-green-500 to-teal-500" },
    { id: "arXiv", name: "arXiv Papers", icon: "📄", color: "from-yellow-500 to-amber-500" },
    { id: "China AI", name: "China AI", icon: "🇨🇳", color: "from-red-600 to-yellow-500" },
    { id: "Social Science", name: "Social Science", icon: "👥", color: "from-indigo-500 to-purple-500" },
    { id: "Editorial", name: "Editorial", icon: "✍️", color: "from-slate-500 to-slate-700" },
];

interface Props {
    email: string;
    initialCategories?: string[];
    onSave?: (categories: string[]) => void;
}

export default function SubscriberCategoryPicker({ email, initialCategories = [], onSave }: Props) {
    const [selected, setSelected] = useState<string[]>(initialCategories);
    const [saving, setSaving] = useState(false);
    const [saved, setSaved] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (initialCategories.length > 0) {
            setSelected(initialCategories);
        }
    }, [initialCategories]);

    const toggleCategory = (categoryId: string) => {
        setSelected(prev =>
            prev.includes(categoryId)
                ? prev.filter(c => c !== categoryId)
                : [...prev, categoryId]
        );
        setSaved(false);
    };

    const saveCategories = async () => {
        try {
            setSaving(true);
            setError(null);

            const response = await fetch(`${API_URL}/api/newsletter/custom-categories`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, categories: selected }),
            });

            if (!response.ok) throw new Error("Failed to save");

            setSaved(true);
            onSave?.(selected);
            setTimeout(() => setSaved(false), 3000);
        } catch (err) {
            setError("Failed to save categories");
        } finally {
            setSaving(false);
        }
    };

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="flex items-center justify-between mb-4">
                <div>
                    <h3 className="font-bold text-white text-lg">Your Categories</h3>
                    <p className="text-sm text-slate-400">Select topics for your weekly summary</p>
                </div>
                <button
                    onClick={saveCategories}
                    disabled={saving || selected.length === 0}
                    className={cn(
                        "flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all",
                        saved
                            ? "bg-green-500/20 text-green-400 border border-green-500/30"
                            : "bg-primary/20 text-primary border border-primary/30 hover:bg-primary/30",
                        (saving || selected.length === 0) && "opacity-50 cursor-not-allowed"
                    )}
                >
                    {saving ? (
                        <Loader2 className="w-4 h-4 animate-spin" />
                    ) : saved ? (
                        <Check className="w-4 h-4" />
                    ) : (
                        <Save className="w-4 h-4" />
                    )}
                    {saved ? "Saved!" : "Save"}
                </button>
            </div>

            {error && (
                <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-sm">
                    {error}
                </div>
            )}

            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {CATEGORIES.map((cat) => (
                    <button
                        key={cat.id}
                        onClick={() => toggleCategory(cat.id)}
                        className={cn(
                            "relative p-4 rounded-xl border-2 transition-all text-left group",
                            selected.includes(cat.id)
                                ? "border-primary bg-primary/10"
                                : "border-slate-700 bg-slate-800/50 hover:border-slate-600"
                        )}
                    >
                        {/* Selection indicator */}
                        {selected.includes(cat.id) && (
                            <div className="absolute top-2 right-2 w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                                <Check className="w-3 h-3 text-white" />
                            </div>
                        )}

                        <span className="text-2xl mb-2 block">{cat.icon}</span>
                        <span className={cn(
                            "text-sm font-medium",
                            selected.includes(cat.id) ? "text-white" : "text-slate-300"
                        )}>
                            {cat.name}
                        </span>
                    </button>
                ))}
            </div>

            <p className="mt-4 text-xs text-slate-500 text-center">
                {selected.length} of 8 categories selected • You'll receive weekly summaries for these topics
            </p>
        </div>
    );
}
