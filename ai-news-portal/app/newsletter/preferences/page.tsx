"use client";

import { useState, useEffect } from "react";
import { Mail, CheckCircle, XCircle, Loader2, Shield, Bell, Brain, Users, Download, Trash2, ArrowLeft } from "lucide-react";
import Link from "next/link";

interface Topic {
    id: string;
    name: string;
    description: string;
    schedule: string;
}

interface Preferences {
    email: string;
    is_active: boolean;
    email_verified: boolean;
    topics: string[];
    subscribed_at: string;
    gdpr_consent_date: string;
}

const TOPIC_ICONS: Record<string, React.ReactNode> = {
    ai_tech: <Brain className="h-5 w-5" />,
    general_ai: <Bell className="h-5 w-5" />,
    ai_human: <Users className="h-5 w-5" />,
};

export default function NewsletterPreferencesPage() {
    const [email, setEmail] = useState("");
    const [preferences, setPreferences] = useState<Preferences | null>(null);
    const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
    const [status, setStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
    const [message, setMessage] = useState("");
    const [topics, setTopics] = useState<Topic[]>([]);
    const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

    // Fetch available topics
    useEffect(() => {
        async function fetchTopics() {
            try {
                const response = await fetch(`${apiUrl}/api/newsletter/topics`);
                const data = await response.json();
                setTopics(data.topics);
            } catch (error) {
                console.error("Failed to fetch topics:", error);
            }
        }
        fetchTopics();
    }, [apiUrl]);

    async function handleLookup(e: React.FormEvent) {
        e.preventDefault();
        if (!email) return;

        setStatus("loading");
        try {
            const response = await fetch(`${apiUrl}/api/newsletter/preferences?email=${encodeURIComponent(email)}`);
            if (response.ok) {
                const data = await response.json();
                setPreferences(data);
                setSelectedTopics(data.topics || []);
                setStatus("idle");
            } else {
                setStatus("error");
                setMessage("Email not found in our newsletter list.");
                setPreferences(null);
            }
        } catch (error) {
            setStatus("error");
            setMessage("Failed to connect to server.");
        }
    }

    async function handleUpdatePreferences() {
        if (!email) return;

        setStatus("loading");
        try {
            const response = await fetch(`${apiUrl}/api/newsletter/preferences`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, topics: selectedTopics })
            });

            if (response.ok) {
                setStatus("success");
                setMessage("Preferences updated successfully!");
                setTimeout(() => setStatus("idle"), 3000);
            } else {
                setStatus("error");
                setMessage("Failed to update preferences.");
            }
        } catch (error) {
            setStatus("error");
            setMessage("Failed to connect to server.");
        }
    }

    async function handleExportData() {
        if (!email) return;
        window.open(`${apiUrl}/api/gdpr/export?email=${encodeURIComponent(email)}`, "_blank");
    }

    async function handleDeleteData() {
        if (!email) return;

        setStatus("loading");
        try {
            const response = await fetch(`${apiUrl}/api/gdpr/delete-me?email=${encodeURIComponent(email)}`, {
                method: "DELETE"
            });

            if (response.ok) {
                setStatus("success");
                setMessage("All your data has been deleted.");
                setPreferences(null);
                setEmail("");
                setShowDeleteConfirm(false);
            } else {
                setStatus("error");
                setMessage("Failed to delete data.");
            }
        } catch (error) {
            setStatus("error");
            setMessage("Failed to connect to server.");
        }
    }

    function toggleTopic(topicId: string) {
        setSelectedTopics(prev =>
            prev.includes(topicId)
                ? prev.filter(t => t !== topicId)
                : [...prev, topicId]
        );
    }

    return (
        <div className="min-h-screen bg-slate-950 text-white">
            <div className="max-w-2xl mx-auto px-4 py-12">
                {/* Header */}
                <Link href="/" className="inline-flex items-center text-slate-400 hover:text-white mb-8">
                    <ArrowLeft className="h-4 w-4 mr-2" />
                    Back to Home
                </Link>

                <div className="flex items-center gap-4 mb-8">
                    <div className="flex h-14 w-14 items-center justify-center rounded-full bg-primary/20">
                        <Mail className="h-7 w-7 text-primary" />
                    </div>
                    <div>
                        <h1 className="text-3xl font-bold">Newsletter Preferences</h1>
                        <p className="text-slate-400">Manage your subscription settings</p>
                    </div>
                </div>

                {/* Email Lookup */}
                {!preferences && (
                    <form onSubmit={handleLookup} className="space-y-4">
                        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                            <h2 className="text-xl font-semibold mb-4">Find Your Subscription</h2>
                            <p className="text-slate-400 mb-4">Enter your email address to manage your newsletter preferences.</p>

                            <div className="flex gap-3">
                                <input
                                    type="email"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    placeholder="your.email@example.com"
                                    className="flex-1 rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 text-white placeholder-slate-500 focus:border-primary focus:outline-none"
                                />
                                <button
                                    type="submit"
                                    disabled={status === "loading"}
                                    className="bg-primary text-black font-semibold px-6 py-3 rounded-lg hover:bg-primary/90 disabled:opacity-50"
                                >
                                    {status === "loading" ? <Loader2 className="h-5 w-5 animate-spin" /> : "Find"}
                                </button>
                            </div>

                            {status === "error" && (
                                <div className="mt-4 flex items-center gap-2 text-red-400">
                                    <XCircle className="h-5 w-5" />
                                    <p>{message}</p>
                                </div>
                            )}
                        </div>
                    </form>
                )}

                {/* Preferences Panel */}
                {preferences && (
                    <div className="space-y-6">
                        {/* Status Card */}
                        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-xl font-semibold">Subscription Status</h2>
                                <span className={`px-3 py-1 rounded-full text-sm font-medium ${preferences.is_active
                                        ? "bg-green-500/20 text-green-400"
                                        : "bg-red-500/20 text-red-400"
                                    }`}>
                                    {preferences.is_active ? "Active" : "Inactive"}
                                </span>
                            </div>

                            <div className="grid grid-cols-2 gap-4 text-sm">
                                <div>
                                    <p className="text-slate-400">Email</p>
                                    <p className="font-medium">{preferences.email}</p>
                                </div>
                                <div>
                                    <p className="text-slate-400">Email Verified</p>
                                    <p className="font-medium">{preferences.email_verified ? "✅ Yes" : "❌ No"}</p>
                                </div>
                                <div>
                                    <p className="text-slate-400">Subscribed</p>
                                    <p className="font-medium">{preferences.subscribed_at ? new Date(preferences.subscribed_at).toLocaleDateString() : "N/A"}</p>
                                </div>
                                <div>
                                    <p className="text-slate-400">Consent Given</p>
                                    <p className="font-medium">{preferences.gdpr_consent_date ? new Date(preferences.gdpr_consent_date).toLocaleDateString() : "N/A"}</p>
                                </div>
                            </div>
                        </div>

                        {/* Topic Selection */}
                        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                            <h2 className="text-xl font-semibold mb-4">Newsletter Topics</h2>
                            <p className="text-slate-400 mb-4">Choose which newsletters you want to receive:</p>

                            <div className="space-y-3">
                                {topics.map(topic => (
                                    <label
                                        key={topic.id}
                                        className={`flex items-center gap-4 p-4 rounded-xl border cursor-pointer transition-all ${selectedTopics.includes(topic.id)
                                                ? "border-primary bg-primary/10"
                                                : "border-slate-700 bg-slate-800/50 hover:border-slate-600"
                                            }`}
                                    >
                                        <input
                                            type="checkbox"
                                            checked={selectedTopics.includes(topic.id)}
                                            onChange={() => toggleTopic(topic.id)}
                                            className="h-5 w-5 rounded border-slate-600 bg-slate-900 text-primary focus:ring-primary"
                                        />
                                        <div className={selectedTopics.includes(topic.id) ? "text-primary" : "text-slate-500"}>
                                            {TOPIC_ICONS[topic.id]}
                                        </div>
                                        <div className="flex-1">
                                            <p className="font-medium">{topic.name}</p>
                                            <p className="text-sm text-slate-400">{topic.schedule}</p>
                                        </div>
                                    </label>
                                ))}
                            </div>

                            <button
                                onClick={handleUpdatePreferences}
                                disabled={status === "loading"}
                                className="mt-6 w-full bg-primary text-black font-semibold py-3 rounded-lg hover:bg-primary/90 disabled:opacity-50"
                            >
                                {status === "loading" ? (
                                    <span className="flex items-center justify-center gap-2">
                                        <Loader2 className="h-5 w-5 animate-spin" />
                                        Saving...
                                    </span>
                                ) : (
                                    "Save Preferences"
                                )}
                            </button>

                            {status === "success" && (
                                <div className="mt-4 flex items-center gap-2 text-green-400">
                                    <CheckCircle className="h-5 w-5" />
                                    <p>{message}</p>
                                </div>
                            )}
                        </div>

                        {/* GDPR Rights */}
                        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                            <div className="flex items-center gap-2 mb-4">
                                <Shield className="h-5 w-5 text-primary" />
                                <h2 className="text-xl font-semibold">Your Data Rights (GDPR)</h2>
                            </div>

                            <div className="grid gap-3 sm:grid-cols-2">
                                <button
                                    onClick={handleExportData}
                                    className="flex items-center justify-center gap-2 p-3 rounded-lg border border-slate-700 hover:border-primary hover:bg-primary/5 transition-all"
                                >
                                    <Download className="h-5 w-5" />
                                    <span>Export My Data</span>
                                </button>

                                <button
                                    onClick={() => setShowDeleteConfirm(true)}
                                    className="flex items-center justify-center gap-2 p-3 rounded-lg border border-red-500/50 text-red-400 hover:bg-red-500/10 transition-all"
                                >
                                    <Trash2 className="h-5 w-5" />
                                    <span>Delete All My Data</span>
                                </button>
                            </div>
                        </div>

                        {/* Back Button */}
                        <button
                            onClick={() => {
                                setPreferences(null);
                                setEmail("");
                            }}
                            className="text-slate-400 hover:text-white"
                        >
                            ← Look up a different email
                        </button>
                    </div>
                )}

                {/* Delete Confirmation Modal */}
                {showDeleteConfirm && (
                    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
                        <div className="bg-slate-900 rounded-2xl border border-red-500/50 p-6 max-w-md">
                            <h3 className="text-xl font-bold text-red-400 mb-4">⚠️ Delete All Data?</h3>
                            <p className="text-slate-300 mb-6">
                                This action cannot be undone. All your data including subscription preferences,
                                consent history, and email records will be permanently deleted.
                            </p>
                            <div className="flex gap-3">
                                <button
                                    onClick={() => setShowDeleteConfirm(false)}
                                    className="flex-1 py-2 rounded-lg border border-slate-700 hover:bg-slate-800"
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleDeleteData}
                                    disabled={status === "loading"}
                                    className="flex-1 py-2 rounded-lg bg-red-500 text-white font-semibold hover:bg-red-600 disabled:opacity-50"
                                >
                                    {status === "loading" ? "Deleting..." : "Delete Everything"}
                                </button>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
