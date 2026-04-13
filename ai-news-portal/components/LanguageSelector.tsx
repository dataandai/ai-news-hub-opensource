"use client";

import { useState } from "react";
import { Globe, Check } from "lucide-react";
import { cn } from "@/lib/utils";

interface Language {
    code: string;
    name: string;
    flag: string;
}

const LANGUAGES: Language[] = [
    { code: "en", name: "English", flag: "🇬🇧" },
    { code: "es", name: "Spanish", flag: "🇪🇸" },
    { code: "de", name: "German", flag: "🇩🇪" },
    { code: "fr", name: "French", flag: "🇫🇷" },
    { code: "it", name: "Italian", flag: "🇮🇹" },
    { code: "pt", name: "Portuguese", flag: "🇵🇹" },
    { code: "zh", name: "Chinese", flag: "🇨🇳" },
    { code: "ja", name: "Japanese", flag: "🇯🇵" },
    { code: "ko", name: "Korean", flag: "🇰🇷" },
    { code: "no", name: "Norwegian", flag: "🇳🇴" },
    { code: "sv", name: "Swedish", flag: "🇸🇪" },
    { code: "da", name: "Danish", flag: "🇩🇰" },
    { code: "fi", name: "Finnish", flag: "🇫🇮" },
    { code: "pl", name: "Polish", flag: "🇵🇱" },
    { code: "hu", name: "Hungarian", flag: "🇭🇺" },
];

interface LanguageSelectorProps {
    currentLanguage: string;
    onLanguageChange: (langCode: string) => void;
    isLoading?: boolean;
}

export function LanguageSelector({ currentLanguage, onLanguageChange, isLoading = false }: LanguageSelectorProps) {
    return (
        <div className="w-full space-y-3 py-6 border-t border-slate-800/50 mt-12">
            <div className="flex items-center space-x-2 text-slate-400 mb-4">
                <Globe className="h-4 w-4" />
                <span className="text-sm font-medium uppercase tracking-wider">Translate Article</span>
            </div>

            <div className="flex flex-wrap gap-2">
                {LANGUAGES.map((lang) => (
                    <button
                        key={lang.code}
                        onClick={() => onLanguageChange(lang.code)}
                        disabled={isLoading && currentLanguage !== lang.code}
                        className={cn(
                            "group relative flex items-center space-x-2 rounded-full px-4 py-2 text-sm font-medium transition-all duration-200",
                            currentLanguage === lang.code
                                ? "bg-primary text-slate-900 shadow-[0_0_15px_rgba(0,255,255,0.3)] ring-1 ring-primary"
                                : "bg-slate-900/50 text-slate-400 hover:bg-slate-800 hover:text-slate-200 border border-slate-800"
                        )}
                    >
                        <span className="text-base">{lang.flag}</span>
                        <span>{lang.name}</span>
                        {currentLanguage === lang.code && (
                            <Check className="ml-1 h-3 w-3" />
                        )}

                        {/* Loading spinner for this specific button if needed */}
                        {isLoading && currentLanguage !== lang.code && (
                            <div className="absolute inset-0 bg-slate-950/50 rounded-full cursor-not-allowed" />
                        )}
                    </button>
                ))}
            </div>

            {currentLanguage !== 'en' && (
                <p className="text-xs text-slate-500 mt-2 italic">
                    Translated by AI. Formatting preserved. <button onClick={() => onLanguageChange('en')} className="text-primary hover:underline">View Original</button>
                </p>
            )}
        </div>
    );
}
