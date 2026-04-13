"use client";

import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Cookie, Shield, Settings, ChevronDown, ChevronUp, Check } from 'lucide-react';
import Link from 'next/link';

interface CookiePreferences {
    necessary: boolean;      // Always true, cannot be disabled
    analytics: boolean;      // Google Analytics, performance tracking
    marketing: boolean;      // Advertising, personalization
    preferences: boolean;    // Language, theme, UI preferences
}

const DEFAULT_PREFERENCES: CookiePreferences = {
    necessary: true,
    analytics: false,
    marketing: false,
    preferences: true,
};

const COOKIE_DESCRIPTIONS = {
    necessary: {
        name: "Necessary",
        nameHu: "Szükséges",
        description: "Essential for the website to function. Cannot be disabled.",
        descriptionHu: "A weboldal működéséhez elengedhetetlen. Nem tiltható le.",
        examples: "session, security, CSRF tokens"
    },
    analytics: {
        name: "Analytics",
        nameHu: "Analitika",
        description: "Help us understand how visitors use our website.",
        descriptionHu: "Segítenek megérteni, hogyan használják a látogatók a weboldalunkat.",
        examples: "Google Analytics, performance metrics"
    },
    marketing: {
        name: "Marketing",
        nameHu: "Marketing",
        description: "Used to deliver personalized advertisements.",
        descriptionHu: "Személyre szabott hirdetések megjelenítésére szolgálnak.",
        examples: "ad tracking, retargeting"
    },
    preferences: {
        name: "Preferences",
        nameHu: "Beállítások",
        description: "Remember your settings and preferences.",
        descriptionHu: "Megjegyzik a beállításait és preferenciáit.",
        examples: "language, theme, layout"
    }
};

export function CookieConsent() {
    const [isVisible, setIsVisible] = useState(false);
    const [showDetails, setShowDetails] = useState(false);
    const [preferences, setPreferences] = useState<CookiePreferences>(DEFAULT_PREFERENCES);
    const [isEU, setIsEU] = useState(true); // Default to showing for EU compliance

    useEffect(() => {
        // Check if user has already made a choice
        const consent = localStorage.getItem('gdpr-cookie-consent');
        if (!consent) {
            // Show banner after a small delay for better UX
            const timer = setTimeout(() => setIsVisible(true), 500);
            return () => clearTimeout(timer);
        } else {
            try {
                const savedPrefs = JSON.parse(consent);
                setPreferences(savedPrefs.preferences || DEFAULT_PREFERENCES);
            } catch {
                // Invalid stored consent, show banner
                const timer = setTimeout(() => setIsVisible(true), 500);
                return () => clearTimeout(timer);
            }
        }
    }, []);

    const saveConsent = useCallback((prefs: CookiePreferences) => {
        const consentData = {
            preferences: prefs,
            timestamp: new Date().toISOString(),
            version: "1.0"
        };
        localStorage.setItem('gdpr-cookie-consent', JSON.stringify(consentData));

        // Fire consent events for analytics tools
        if (typeof window !== 'undefined') {
            window.dispatchEvent(new CustomEvent('gdpr-consent-updated', { detail: prefs }));
        }
    }, []);

    const handleAcceptAll = () => {
        const allAccepted: CookiePreferences = {
            necessary: true,
            analytics: true,
            marketing: true,
            preferences: true,
        };
        setPreferences(allAccepted);
        saveConsent(allAccepted);
        setIsVisible(false);
    };

    const handleAcceptNecessary = () => {
        const necessaryOnly: CookiePreferences = {
            necessary: true,
            analytics: false,
            marketing: false,
            preferences: false,
        };
        setPreferences(necessaryOnly);
        saveConsent(necessaryOnly);
        setIsVisible(false);
    };

    const handleSavePreferences = () => {
        saveConsent(preferences);
        setIsVisible(false);
    };

    const togglePreference = (key: keyof CookiePreferences) => {
        if (key === 'necessary') return; // Cannot toggle necessary cookies
        setPreferences(prev => ({
            ...prev,
            [key]: !prev[key]
        }));
    };

    return (
        <AnimatePresence>
            {isVisible && (
                <>
                    {/* Backdrop */}
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        className="fixed inset-0 z-[998] bg-black/50 backdrop-blur-sm"
                        onClick={() => { }} // Prevent dismissal by clicking outside
                    />

                    {/* Cookie Banner */}
                    <motion.div
                        initial={{ y: 100, opacity: 0 }}
                        animate={{ y: 0, opacity: 1 }}
                        exit={{ y: 100, opacity: 0 }}
                        transition={{ type: "spring", stiffness: 300, damping: 30 }}
                        className="fixed bottom-0 left-0 right-0 z-[999] p-4 md:p-6"
                    >
                        <div className="max-w-4xl mx-auto">
                            <div className="bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl overflow-hidden">

                                {/* Header */}
                                <div className="p-6 border-b border-slate-700">
                                    <div className="flex items-center gap-3 mb-3">
                                        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/20">
                                            <Shield className="h-5 w-5 text-primary" />
                                        </div>
                                        <div>
                                            <h2 className="text-xl font-bold text-white">🍪 Cookie Preferences</h2>
                                            <p className="text-sm text-slate-400">GDPR & ePrivacy compliant</p>
                                        </div>
                                    </div>

                                    <p className="text-slate-300 text-sm leading-relaxed">
                                        We use cookies and similar technologies to improve your experience on our website.
                                        You can choose which types of cookies you allow. Essential cookies cannot be disabled
                                        as they are necessary for the website to function.{" "}
                                        <Link href="/legal/privacy" className="text-primary hover:underline">
                                            Read our Privacy Policy
                                        </Link>
                                    </p>
                                </div>

                                {/* Cookie Categories (Expandable) */}
                                <div className="border-b border-slate-700">
                                    <button
                                        onClick={() => setShowDetails(!showDetails)}
                                        className="w-full px-6 py-4 flex items-center justify-between text-slate-300 hover:bg-slate-800/50 transition-colors"
                                    >
                                        <span className="flex items-center gap-2">
                                            <Settings className="h-4 w-4" />
                                            <span className="font-medium">Customize Cookie Preferences</span>
                                        </span>
                                        {showDetails ? (
                                            <ChevronUp className="h-5 w-5" />
                                        ) : (
                                            <ChevronDown className="h-5 w-5" />
                                        )}
                                    </button>

                                    <AnimatePresence>
                                        {showDetails && (
                                            <motion.div
                                                initial={{ height: 0, opacity: 0 }}
                                                animate={{ height: "auto", opacity: 1 }}
                                                exit={{ height: 0, opacity: 0 }}
                                                transition={{ duration: 0.2 }}
                                                className="overflow-hidden"
                                            >
                                                <div className="p-6 pt-0 space-y-4">
                                                    {(Object.keys(COOKIE_DESCRIPTIONS) as Array<keyof typeof COOKIE_DESCRIPTIONS>).map((key) => {
                                                        const cookie = COOKIE_DESCRIPTIONS[key];
                                                        const isEnabled = preferences[key];
                                                        const isNecessary = key === 'necessary';

                                                        return (
                                                            <div
                                                                key={key}
                                                                className={`p-4 rounded-xl border transition-all ${isEnabled
                                                                        ? "border-primary/50 bg-primary/5"
                                                                        : "border-slate-700 bg-slate-800/30"
                                                                    }`}
                                                            >
                                                                <div className="flex items-center justify-between mb-2">
                                                                    <div className="flex items-center gap-2">
                                                                        <span className="font-medium text-white">{cookie.name}</span>
                                                                        {isNecessary && (
                                                                            <span className="px-2 py-0.5 text-xs rounded-full bg-slate-700 text-slate-300">
                                                                                Required
                                                                            </span>
                                                                        )}
                                                                    </div>
                                                                    <button
                                                                        onClick={() => togglePreference(key)}
                                                                        disabled={isNecessary}
                                                                        className={`relative w-12 h-6 rounded-full transition-colors ${isEnabled
                                                                                ? "bg-primary"
                                                                                : "bg-slate-600"
                                                                            } ${isNecessary ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}`}
                                                                    >
                                                                        <span
                                                                            className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-transform ${isEnabled ? "translate-x-7" : "translate-x-1"
                                                                                }`}
                                                                        />
                                                                    </button>
                                                                </div>
                                                                <p className="text-sm text-slate-400 mb-1">{cookie.description}</p>
                                                                <p className="text-xs text-slate-500">Examples: {cookie.examples}</p>
                                                            </div>
                                                        );
                                                    })}
                                                </div>
                                            </motion.div>
                                        )}
                                    </AnimatePresence>
                                </div>

                                {/* Action Buttons */}
                                <div className="p-6 flex flex-col sm:flex-row gap-3">
                                    <button
                                        onClick={handleAcceptNecessary}
                                        className="flex-1 px-6 py-3 rounded-xl text-sm font-medium text-slate-200 bg-slate-800 border border-slate-700 hover:bg-slate-700 transition-colors"
                                    >
                                        Necessary Only
                                    </button>

                                    {showDetails && (
                                        <button
                                            onClick={handleSavePreferences}
                                            className="flex-1 px-6 py-3 rounded-xl text-sm font-medium text-white bg-slate-700 hover:bg-slate-600 transition-colors flex items-center justify-center gap-2"
                                        >
                                            <Check className="h-4 w-4" />
                                            Save My Preferences
                                        </button>
                                    )}

                                    <button
                                        onClick={handleAcceptAll}
                                        className="flex-1 px-6 py-3 rounded-xl text-sm font-bold text-black bg-primary hover:bg-primary/90 shadow-lg shadow-primary/30 transition-all"
                                    >
                                        Accept All Cookies
                                    </button>
                                </div>

                                {/* Footer */}
                                <div className="px-6 pb-4 flex flex-wrap gap-4 text-xs text-slate-500">
                                    <Link href="/legal/privacy" className="hover:text-primary transition-colors">
                                        Privacy Policy
                                    </Link>
                                    <Link href="/legal/cookies" className="hover:text-primary transition-colors">
                                        Cookie Policy
                                    </Link>
                                    <Link href="/legal/terms" className="hover:text-primary transition-colors">
                                        Terms of Service
                                    </Link>
                                </div>
                            </div>
                        </div>
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
}

// Hook to get current consent status
export function useCookieConsent(): CookiePreferences | null {
    const [consent, setConsent] = useState<CookiePreferences | null>(null);

    useEffect(() => {
        const stored = localStorage.getItem('gdpr-cookie-consent');
        if (stored) {
            try {
                const data = JSON.parse(stored);
                setConsent(data.preferences);
            } catch {
                setConsent(null);
            }
        }

        // Listen for consent updates
        const handleUpdate = (e: CustomEvent<CookiePreferences>) => {
            setConsent(e.detail);
        };

        window.addEventListener('gdpr-consent-updated', handleUpdate as EventListener);
        return () => window.removeEventListener('gdpr-consent-updated', handleUpdate as EventListener);
    }, []);

    return consent;
}
