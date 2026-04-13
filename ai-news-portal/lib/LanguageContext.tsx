"use client";

import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { LanguageCode, translations, Translations, languageNames } from './i18n';

interface LanguageContextType {
    language: LanguageCode;
    setLanguage: (lang: LanguageCode) => void;
    t: Translations;
    availableLanguages: Record<LanguageCode, string>;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: ReactNode }) {
    const [language, setLanguageState] = useState<LanguageCode>('en');

    useEffect(() => {
        // Load saved language from localStorage
        const savedLang = localStorage.getItem('language') as LanguageCode;
        if (savedLang && translations[savedLang]) {
            setLanguageState(savedLang);
        } else {
            // Detect browser language
            const browserLang = navigator.language.split('-')[0] as LanguageCode;
            if (translations[browserLang]) {
                setLanguageState(browserLang);
            }
        }
    }, []);

    const setLanguage = (lang: LanguageCode) => {
        setLanguageState(lang);
        localStorage.setItem('language', lang);
    };

    const value: LanguageContextType = {
        language,
        setLanguage,
        t: translations[language],
        availableLanguages: languageNames
    };

    return (
        <LanguageContext.Provider value={value}>
            {children}
        </LanguageContext.Provider>
    );
}

export function useLanguage() {
    const context = useContext(LanguageContext);
    if (context === undefined) {
        throw new Error('useLanguage must be used within a LanguageProvider');
    }
    return context;
}
