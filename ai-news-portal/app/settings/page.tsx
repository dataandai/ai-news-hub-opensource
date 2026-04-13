"use client";

import { useState, useEffect } from "react";
import { Moon, Sun, Type, Grid, Palette, Bell, Mail, Zap, LayoutGrid, Check } from "lucide-react";
import { cn } from "@/lib/utils";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function SettingsPage() {
    const [theme, setTheme] = useState<"dark" | "light">("dark");
    const [fontSize, setFontSize] = useState<"small" | "medium" | "large">("medium");
    const [cardDensity, setCardDensity] = useState<"compact" | "comfortable" | "spacious">("comfortable");
    const [colorScheme, setColorScheme] = useState<"cyan" | "purple" | "green">("cyan");

    const [favoriteCategories, setFavoriteCategories] = useState<string[]>(["Business", "Science"]);
    const [complexityLevel, setComplexityLevel] = useState<"beginner" | "intermediate" | "expert">("intermediate");
    const [autoTranslate, setAutoTranslate] = useState(false);
    const [articlesPerPage, setArticlesPerPage] = useState(20);

    const [emailFrequency, setEmailFrequency] = useState<"daily" | "weekly" | "instant">("weekly");
    const [saveStatus, setSaveStatus] = useState<"idle" | "saving" | "saved">("idle");

    // Load settings from localStorage on mount
    useEffect(() => {
        const savedSettings = localStorage.getItem('ai-news-settings');
        if (savedSettings) {
            try {
                const settings = JSON.parse(savedSettings);
                setTheme(settings.theme || "dark");
                setFontSize(settings.fontSize || "medium");
                setCardDensity(settings.cardDensity || "comfortable");
                setColorScheme(settings.colorScheme || "cyan");
                setFavoriteCategories(settings.favoriteCategories || ["Business", "Science"]);
                setComplexityLevel(settings.complexityLevel || "intermediate");
                setAutoTranslate(settings.autoTranslate || false);
                setArticlesPerPage(settings.articlesPerPage || 20);
                setEmailFrequency(settings.emailFrequency || "weekly");
                setEmailFrequency(settings.emailFrequency || "weekly");
            } catch (error) {
                console.error('Failed to load settings:', error);
            }
        }
    }, []);

    // Apply theme changes
    useEffect(() => {
        if (theme === "dark") {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    }, [theme]);

    // Apply font size changes
    useEffect(() => {
        document.body.classList.remove('text-sm', 'text-base', 'text-lg');
        if (fontSize === "small") {
            document.body.classList.add('text-sm');
        } else if (fontSize === "large") {
            document.body.classList.add('text-lg');
        } else {
            document.body.classList.add('text-base');
        }
    }, [fontSize]);

    // Apply color scheme changes
    useEffect(() => {
        const root = document.documentElement;
        if (colorScheme === "cyan") {
            root.style.setProperty('--primary', '180 100% 50%'); // cyan
        } else if (colorScheme === "purple") {
            root.style.setProperty('--primary', '265 89% 66%'); // purple
        } else if (colorScheme === "green") {
            root.style.setProperty('--primary', '142 71% 45%'); // green
        }
    }, [colorScheme]);

    // Apply card density
    useEffect(() => {
        document.body.classList.remove('density-compact', 'density-comfortable', 'density-spacious');
        document.body.classList.add(`density-${cardDensity}`);
    }, [cardDensity]);

    // Save all settings to localStorage
    const saveSettings = async () => {
        setSaveStatus('saving');

        const settings = {
            theme,
            fontSize,
            cardDensity,
            colorScheme,
            favoriteCategories,
            complexityLevel,
            autoTranslate,
            articlesPerPage,
            emailFrequency
        };

        try {
            localStorage.setItem('ai-news-settings', JSON.stringify(settings));

            // Save newsletter preference to backend
            await fetch(`${API_URL}/api/user/preferences`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email_frequency: emailFrequency,
                    favorite_categories: favoriteCategories
                })
            }).catch(err => console.log('Backend not available:', err));

            setSaveStatus('saved');
            setTimeout(() => setSaveStatus('idle'), 2000);
        } catch (error) {
            console.error('Failed to save settings:', error);
            setSaveStatus('idle');
        }
    };

    const categories = ["Business", "Science", "Coding", "Editorial", "Insights", "Research"];

    const toggleCategory = (category: string) => {
        setFavoriteCategories(prev =>
            prev.includes(category)
                ? prev.filter(c => c !== category)
                : [...prev, category]
        );
    };

    return (
        <div className="mx-auto max-w-4xl space-y-8 px-4 py-8">
            <div className="mb-8">
                <h1 className="text-4xl font-extrabold text-white">Settings</h1>
                <p className="mt-2 text-slate-400">Customize your AI News experience</p>
            </div>

            {/* Appearance */}
            <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <div className="mb-6 flex items-center space-x-3">
                    <Palette className="h-6 w-6 text-primary" />
                    <h2 className="text-2xl font-bold text-white">Appearance</h2>
                </div>

                <div className="space-y-6">
                    {/* Theme */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Theme</label>
                        <div className="flex space-x-3">
                            <button
                                onClick={() => setTheme("dark")}
                                className={cn(
                                    "flex flex-1 items-center justify-center space-x-2 rounded-lg border p-3 transition-all",
                                    theme === "dark"
                                        ? "border-primary bg-primary/10 text-primary"
                                        : "border-slate-700 text-slate-400 hover:border-slate-600"
                                )}
                            >
                                <Moon className="h-5 w-5" />
                                <span>Dark</span>
                            </button>
                            <button
                                onClick={() => setTheme("light")}
                                className={cn(
                                    "flex flex-1 items-center justify-center space-x-2 rounded-lg border p-3 transition-all",
                                    theme === "light"
                                        ? "border-primary bg-primary/10 text-primary"
                                        : "border-slate-700 text-slate-400 hover:border-slate-600"
                                )}
                            >
                                <Sun className="h-5 w-5" />
                                <span>Light</span>
                            </button>
                        </div>
                    </div>

                    {/* Font Size */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Font Size</label>
                        <div className="flex space-x-3">
                            {["small", "medium", "large"].map((size) => (
                                <button
                                    key={size}
                                    onClick={() => setFontSize(size as typeof fontSize)}
                                    className={cn(
                                        "flex-1 rounded-lg border p-3 capitalize transition-all",
                                        fontSize === size
                                            ? "border-primary bg-primary/10 text-primary"
                                            : "border-slate-700 text-slate-400 hover:border-slate-600"
                                    )}
                                >
                                    {size}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Card Density */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Card Density</label>
                        <div className="flex space-x-3">
                            {["compact", "comfortable", "spacious"].map((density) => (
                                <button
                                    key={density}
                                    onClick={() => setCardDensity(density as typeof cardDensity)}
                                    className={cn(
                                        "flex-1 rounded-lg border p-3 capitalize transition-all",
                                        cardDensity === density
                                            ? "border-primary bg-primary/10 text-primary"
                                            : "border-slate-700 text-slate-400 hover:border-slate-600"
                                    )}
                                >
                                    {density}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Color Scheme */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Color Scheme</label>
                        <div className="flex space-x-3">
                            <button
                                onClick={() => setColorScheme("cyan")}
                                className={cn(
                                    "flex-1 rounded-lg border p-3 transition-all",
                                    colorScheme === "cyan"
                                        ? "border-cyan-500 bg-cyan-500/10"
                                        : "border-slate-700 hover:border-slate-600"
                                )}
                            >
                                <div className="h-8 w-full rounded bg-gradient-to-r from-cyan-500 to-blue-500"></div>
                            </button>
                            <button
                                onClick={() => setColorScheme("purple")}
                                className={cn(
                                    "flex-1 rounded-lg border p-3 transition-all",
                                    colorScheme === "purple"
                                        ? "border-purple-500 bg-purple-500/10"
                                        : "border-slate-700 hover:border-slate-600"
                                )}
                            >
                                <div className="h-8 w-full rounded bg-gradient-to-r from-purple-500 to-pink-500"></div>
                            </button>
                            <button
                                onClick={() => setColorScheme("green")}
                                className={cn(
                                    "flex-1 rounded-lg border p-3 transition-all",
                                    colorScheme === "green"
                                        ? "border-green-500 bg-green-500/10"
                                        : "border-slate-700 hover:border-slate-600"
                                )}
                            >
                                <div className="h-8 w-full rounded bg-gradient-to-r from-green-500 to-emerald-500"></div>
                            </button>
                        </div>
                    </div>
                </div>
            </section>

            {/* Content Preferences */}
            <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <div className="mb-6 flex items-center space-x-3">
                    <LayoutGrid className="h-6 w-6 text-primary" />
                    <h2 className="text-2xl font-bold text-white">Content Preferences</h2>
                </div>

                <div className="space-y-6">
                    {/* Favorite Categories */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Favorite Categories</label>
                        <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
                            {categories.map((category) => (
                                <button
                                    key={category}
                                    onClick={() => toggleCategory(category)}
                                    className={cn(
                                        "rounded-lg border p-3 text-sm transition-all",
                                        favoriteCategories.includes(category)
                                            ? "border-primary bg-primary/10 text-primary"
                                            : "border-slate-700 text-slate-400 hover:border-slate-600"
                                    )}
                                >
                                    {category}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Complexity Level */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Content Complexity</label>
                        <div className="flex space-x-3">
                            {["beginner", "intermediate", "expert"].map((level) => (
                                <button
                                    key={level}
                                    onClick={() => setComplexityLevel(level as typeof complexityLevel)}
                                    className={cn(
                                        "flex-1 rounded-lg border p-3 capitalize transition-all",
                                        complexityLevel === level
                                            ? "border-primary bg-primary/10 text-primary"
                                            : "border-slate-700 text-slate-400 hover:border-slate-600"
                                    )}
                                >
                                    {level}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Auto Translate */}
                    <div className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-950 p-4">
                        <div>
                            <div className="font-medium text-white">Auto-translate</div>
                            <div className="text-sm text-slate-400">Automatically translate articles to your language</div>
                        </div>
                        <button
                            onClick={() => setAutoTranslate(!autoTranslate)}
                            role="switch"
                            aria-label="Toggle auto-translate"
                            aria-checked={autoTranslate}
                            className={cn(
                                "relative h-6 w-11 rounded-full transition-colors",
                                autoTranslate ? "bg-primary" : "bg-slate-700"
                            )}
                        >
                            <div
                                className={cn(
                                    "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform",
                                    autoTranslate ? "translate-x-5" : "translate-x-0.5"
                                )}
                            />
                        </button>
                    </div>

                    {/* Articles Per Page */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">
                            Articles per page: <span className="text-primary">{articlesPerPage}</span>
                        </label>
                        <input
                            type="range"
                            min="10"
                            max="50"
                            step="10"
                            value={articlesPerPage}
                            onChange={(e) => setArticlesPerPage(Number(e.target.value))}
                            className="w-full"
                        />
                        <div className="mt-2 flex justify-between text-xs text-slate-500">
                            <span>10</span>
                            <span>50</span>
                        </div>
                    </div>
                </div>
            </section>

            {/* Notifications */}
            <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <div className="mb-6 flex items-center space-x-3">
                    <Bell className="h-6 w-6 text-primary" />
                    <h2 className="text-2xl font-bold text-white">Notifications</h2>
                </div>

                <div className="space-y-6">
                    {/* Email Frequency */}
                    <div>
                        <label className="mb-3 block text-sm font-medium text-slate-300">Email Newsletter</label>
                        <div className="flex space-x-3">
                            {[
                                { value: "daily", label: "Daily Digest", icon: Mail },
                                { value: "weekly", label: "Weekly Summary", icon: Mail },
                                { value: "instant", label: "Instant", icon: Zap }
                            ].map((option) => (
                                <button
                                    key={option.value}
                                    onClick={() => setEmailFrequency(option.value as typeof emailFrequency)}
                                    className={cn(
                                        "flex flex-1 flex-col items-center space-y-2 rounded-lg border p-4 transition-all",
                                        emailFrequency === option.value
                                            ? "border-primary bg-primary/10 text-primary"
                                            : "border-slate-700 text-slate-400 hover:border-slate-600"
                                    )}
                                >
                                    <option.icon className="h-5 w-5" />
                                    <span className="text-sm">{option.label}</span>
                                </button>
                            ))}
                        </div>
                    </div>
                </div>
            </section>

            {/* Save Button */}
            <div className="flex justify-end">
                <button
                    onClick={saveSettings}
                    disabled={saveStatus === 'saving'}
                    className="flex items-center space-x-2 rounded-lg bg-primary px-8 py-3 font-medium text-slate-950 transition-all hover:bg-primary/90 hover:shadow-[0_0_30px_rgba(0,255,255,0.3)] disabled:opacity-50"
                >
                    {saveStatus === 'saved' && <Check className="h-5 w-5" />}
                    <span>{saveStatus === 'saving' ? 'Saving...' : saveStatus === 'saved' ? 'Saved!' : 'Save Settings'}</span>
                </button>
            </div>
        </div>
    );
}
