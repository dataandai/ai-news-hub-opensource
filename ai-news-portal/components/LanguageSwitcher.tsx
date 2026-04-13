"use client";

import { useState, useRef, useEffect } from 'react';
import { Globe, Check } from 'lucide-react';
import { useLanguage } from '@/lib/LanguageContext';
import { LanguageCode } from '@/lib/i18n';

export function LanguageSwitcher() {
    const [isOpen, setIsOpen] = useState(false);
    const dropdownRef = useRef<HTMLDivElement>(null);
    const { language, setLanguage, availableLanguages } = useLanguage();

    useEffect(() => {
        function handleClickOutside(event: MouseEvent) {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        }

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const popularLanguages: LanguageCode[] = ['en', 'es', 'de', 'fr', 'wo'];

    return (
        <div className="relative" ref={dropdownRef}>
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800/50 hover:bg-slate-700/50 
                   text-slate-300 hover:text-white transition-all duration-200 
                   border border-slate-700 hover:border-primary/30"
                aria-label="Change language"
            >
                <Globe className="h-4 w-4" />
                <span className="text-sm font-medium uppercase">{language}</span>
            </button>

            {isOpen && (
                <div className="absolute right-0 mt-2 w-72 rounded-lg bg-slate-900 border border-slate-700 
                        shadow-xl shadow-black/50 z-50 overflow-hidden">
                    {/* Popular Languages */}
                    <div className="p-2 border-b border-slate-800">
                        <p className="text-xs text-slate-400 px-3 py-2 font-semibold">Popular</p>
                        {popularLanguages.map((lang) => (
                            <button
                                key={lang}
                                onClick={() => {
                                    setLanguage(lang);
                                    setIsOpen(false);
                                }}
                                className={`w-full flex items-center justify-between px-3 py-2 rounded-md
                           transition-colors ${language === lang
                                        ? 'bg-primary/10 text-primary'
                                        : 'text-slate-300 hover:bg-slate-800'
                                    }`}
                            >
                                <span className="text-sm">{availableLanguages[lang]}</span>
                                {language === lang && <Check className="h-4 w-4" />}
                            </button>
                        ))}
                    </div>

                    {/* All Languages */}
                    <div className="max-h-64 overflow-y-auto p-2">
                        <p className="text-xs text-slate-400 px-3 py-2 font-semibold">All Languages</p>
                        <div className="grid grid-cols-2 gap-1">
                            {Object.entries(availableLanguages).map(([code, name]) => {
                                if (popularLanguages.includes(code as LanguageCode)) return null;

                                return (
                                    <button
                                        key={code}
                                        onClick={() => {
                                            setLanguage(code as LanguageCode);
                                            setIsOpen(false);
                                        }}
                                        className={`flex items-center justify-between px-3 py-2 rounded-md text-sm
                               transition-colors ${language === code
                                                ? 'bg-primary/10 text-primary'
                                                : 'text-slate-300 hover:bg-slate-800'
                                            }`}
                                    >
                                        <span className="truncate">{name}</span>
                                        {language === code && <Check className="h-3 w-3 flex-shrink-0 ml-1" />}
                                    </button>
                                );
                            })}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
