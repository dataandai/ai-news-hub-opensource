"use client";

import { useState, useEffect } from "react";
import { Mail, CheckCircle, XCircle, Loader2, Shield, Bell, Brain, Users } from "lucide-react";

interface Topic {
    id: string;
    name: string;
    name_hu: string;
    description: string;
    schedule: string;
}

const TOPIC_ICONS: Record<string, React.ReactNode> = {
    ai_tech: <Brain className="h-5 w-5" />,
    general_ai: <Bell className="h-5 w-5" />,
    ai_human: <Users className="h-5 w-5" />,
};

export function NewsletterSignupEnhanced() {
    const [email, setEmail] = useState("");
    const [selectedTopics, setSelectedTopics] = useState<string[]>(["ai_tech", "general_ai", "ai_human"]);
    const [gdprConsent, setGdprConsent] = useState(false);
    const [status, setStatus] = useState<"idle" | "loading" | "success" | "error" | "verification_sent">("idle");
    const [message, setMessage] = useState("");
    const [topics, setTopics] = useState<Topic[]>([]);
    const [showPrivacyPolicy, setShowPrivacyPolicy] = useState(false);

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
                // Use fallback topics
                setTopics([
                    { id: "ai_tech", name: "Weekly AI Tech News", name_hu: "Heti AI Tech Hírek", description: "Latest AI models, APIs, frameworks", schedule: "Monday 09:00 UTC" },
                    { id: "general_ai", name: "Weekly General AI News", name_hu: "Heti Általános AI Hírek", description: "AI in industry, societal impact", schedule: "Wednesday 09:00 UTC" },
                    { id: "ai_human", name: "Weekly AI & Human Relations", name_hu: "Heti AI és Emberi Kapcsolatok", description: "AI ethics, job market, collaboration", schedule: "Friday 09:00 UTC" },
                ]);
            }
        }
        fetchTopics();
    }, [apiUrl]);

    function toggleTopic(topicId: string) {
        setSelectedTopics(prev =>
            prev.includes(topicId)
                ? prev.filter(t => t !== topicId)
                : [...prev, topicId]
        );
    }

    async function handleSubscribe(e: React.FormEvent) {
        e.preventDefault();

        if (!email || !email.includes("@")) {
            setStatus("error");
            setMessage("Please enter a valid email address.");
            return;
        }

        if (!gdprConsent) {
            setStatus("error");
            setMessage("Please accept the privacy policy to subscribe.");
            return;
        }

        if (selectedTopics.length === 0) {
            setStatus("error");
            setMessage("Please select at least one newsletter topic.");
            return;
        }

        setStatus("loading");

        try {
            const response = await fetch(`${apiUrl}/api/newsletter/subscribe`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email,
                    topics: selectedTopics,
                    gdpr_consent: gdprConsent
                })
            });

            const data = await response.json();

            if (response.ok) {
                if (data.status === "verification_sent") {
                    setStatus("verification_sent");
                    setMessage("Please check your email to verify your subscription!");
                } else if (data.status === "subscribed" || data.status === "resubscribed" || data.status === "already_subscribed") {
                    setStatus("success");
                    setMessage(data.message);
                }
                setEmail("");
            } else {
                setStatus("error");
                setMessage(data.detail || data.message || "Something went wrong. Please try again.");
            }
        } catch (error) {
            setStatus("error");
            setMessage("Failed to connect to server. Please try again later.");
        }
    }

    return (
        <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-gradient-to-br from-primary/10 via-slate-900 to-slate-950 p-8 md:p-10">
            {/* Background Pattern */}
            <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-5"></div>

            <div className="relative z-10">
                {/* Header */}
                <div className="flex items-center space-x-3 mb-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/20">
                        <Mail className="h-6 w-6 text-primary" />
                    </div>
                    <div>
                        <h3 className="text-2xl font-bold text-white">AI Weekly Digest</h3>
                        <p className="text-sm text-slate-400">Choose your topics, stay informed</p>
                    </div>
                </div>

                <p className="mb-6 text-slate-300">
                    Get curated AI news delivered to your inbox. Choose the topics that matter to you.
                </p>

                {/* Topic Selection */}
                <div className="mb-6">
                    <p className="text-sm font-medium text-slate-300 mb-3">Select Newsletter Topics:</p>
                    <div className="grid gap-3 sm:grid-cols-3">
                        {topics.map(topic => (
                            <button
                                key={topic.id}
                                type="button"
                                onClick={() => toggleTopic(topic.id)}
                                className={`group relative flex flex-col items-start p-4 rounded-xl border transition-all duration-200 ${selectedTopics.includes(topic.id)
                                    ? "border-primary bg-primary/10 text-white"
                                    : "border-slate-700 bg-slate-800/50 text-slate-400 hover:border-slate-600"
                                    }`}
                            >
                                <div className="flex items-center gap-2 mb-2">
                                    <div className={`${selectedTopics.includes(topic.id) ? "text-primary" : "text-slate-500"}`}>
                                        {TOPIC_ICONS[topic.id] || <Bell className="h-5 w-5" />}
                                    </div>
                                    <span className="font-medium text-sm">{topic.name}</span>
                                </div>
                                <p className="text-xs text-slate-500">{topic.schedule}</p>

                                {/* Checkmark */}
                                {selectedTopics.includes(topic.id) && (
                                    <div className="absolute top-2 right-2">
                                        <CheckCircle className="h-4 w-4 text-primary" />
                                    </div>
                                )}
                            </button>
                        ))}
                    </div>
                </div>

                <form onSubmit={handleSubscribe} className="space-y-4">
                    {/* Email Input */}
                    <div className="flex flex-col sm:flex-row gap-3">
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="your.email@example.com"
                            className="flex-1 rounded-lg border border-slate-700 bg-slate-900/50 px-4 py-3 text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all"
                            disabled={status === "loading"}
                        />
                        <button
                            type="submit"
                            disabled={status === "loading" || !gdprConsent}
                            className="group relative overflow-hidden rounded-lg bg-primary px-6 py-3 font-semibold text-black transition-all hover:bg-primary/90 hover:shadow-[0_0_20px_rgba(0,255,255,0.3)] disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            {status === "loading" ? (
                                <span className="flex items-center justify-center">
                                    <Loader2 className="h-5 w-5 animate-spin mr-2" />
                                    Subscribing...
                                </span>
                            ) : (
                                "Subscribe"
                            )}
                        </button>
                    </div>

                    {/* GDPR Consent */}
                    <div className="flex items-start gap-3 p-3 rounded-lg bg-slate-800/50 border border-slate-700">
                        <input
                            type="checkbox"
                            id="gdpr-consent"
                            checked={gdprConsent}
                            onChange={(e) => setGdprConsent(e.target.checked)}
                            className="mt-1 h-4 w-4 rounded border-slate-600 bg-slate-900 text-primary focus:ring-primary focus:ring-offset-slate-900"
                        />
                        <label htmlFor="gdpr-consent" className="text-sm text-slate-400">
                            <Shield className="inline h-4 w-4 mr-1 text-primary" />
                            I agree to the{" "}
                            <button
                                type="button"
                                onClick={() => setShowPrivacyPolicy(true)}
                                className="text-primary underline hover:text-primary/80"
                            >
                                Privacy Policy
                            </button>
                            {" "}and consent to receive newsletters. I understand I can unsubscribe at any time.
                        </label>
                    </div>

                    {/* Status Messages */}
                    {status === "verification_sent" && (
                        <div className="flex items-center space-x-2 rounded-lg bg-blue-500/10 border border-blue-500/30 p-4 text-blue-400">
                            <Mail className="h-5 w-5 flex-shrink-0" />
                            <div>
                                <p className="font-medium">Check your email!</p>
                                <p className="text-sm opacity-80">{message}</p>
                            </div>
                        </div>
                    )}

                    {status === "success" && (
                        <div className="flex items-center space-x-2 rounded-lg bg-green-500/10 border border-green-500/30 p-3 text-green-400">
                            <CheckCircle className="h-5 w-5 flex-shrink-0" />
                            <p className="text-sm">{message}</p>
                        </div>
                    )}

                    {status === "error" && (
                        <div className="flex items-center space-x-2 rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-red-400">
                            <XCircle className="h-5 w-5 flex-shrink-0" />
                            <p className="text-sm">{message}</p>
                        </div>
                    )}
                </form>

                <p className="mt-4 text-xs text-slate-500">
                    🔒 GDPR compliant. Your data is secure. Unsubscribe anytime with one click.
                </p>
            </div>

            {/* Privacy Policy Modal */}
            {showPrivacyPolicy && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
                    <div className="bg-slate-900 rounded-2xl border border-slate-700 p-6 max-w-2xl max-h-[80vh] overflow-y-auto">
                        <div className="flex justify-between items-center mb-4">
                            <h3 className="text-xl font-bold text-white">Privacy Policy</h3>
                            <button
                                onClick={() => setShowPrivacyPolicy(false)}
                                className="text-slate-400 hover:text-white"
                            >
                                ✕
                            </button>
                        </div>
                        <div className="prose prose-invert prose-sm max-w-none">
                            <h4>1. Data Controller</h4>
                            <p>The AI News Hub is the data controller for the newsletter service.</p>

                            <h4>2. Data Collected</h4>
                            <ul>
                                <li>Email address (required)</li>
                                <li>IP address (for security)</li>
                                <li>Newsletter preferences</li>
                            </ul>

                            <h4>3. Your Rights</h4>
                            <ul>
                                <li>Access your data</li>
                                <li>Export your data</li>
                                <li>Delete your data</li>
                                <li>Withdraw consent anytime</li>
                            </ul>

                            <h4>4. Contact</h4>
                            <p>For data protection inquiries: privacy@theainewshub.com</p>
                        </div>
                        <button
                            onClick={() => setShowPrivacyPolicy(false)}
                            className="mt-6 w-full bg-primary text-black font-semibold py-2 rounded-lg hover:bg-primary/90"
                        >
                            Close
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
