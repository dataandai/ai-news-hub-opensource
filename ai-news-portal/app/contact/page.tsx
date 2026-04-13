"use client";

import { useState } from "react";
import { Send, Mail, Globe, Building, Clock } from "lucide-react";

export default function ContactPage() {
    const [status, setStatus] = useState<"idle" | "submitting" | "success">("idle");
    const [formData, setFormData] = useState({
        name: "",
        email: "",
        subject: "General Inquiry",
        message: ""
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setStatus("submitting");

        // Create mailto link with form data
        const subject = encodeURIComponent(`[${formData.subject}] Contact from ${formData.name}`);
        const body = encodeURIComponent(
            `Name: ${formData.name}\nEmail: ${formData.email}\nSubject: ${formData.subject}\n\nMessage:\n${formData.message}`
        );

        // Open email client
        window.location.href = `mailto:info@theainewshub.com?subject=${subject}&body=${body}`;

        // Show success after brief delay
        setTimeout(() => {
            setStatus("success");
        }, 500);
    };

    return (
        <div className="mx-auto max-w-5xl py-8 px-4">
            <h1 className="mb-4 text-3xl font-bold text-white">Contact Us</h1>
            <p className="mb-12 text-slate-400">
                Have a tip, a question, or interested in advertising? Get in touch with our team.
            </p>

            <div className="grid gap-12 md:grid-cols-2">
                {/* Contact Form */}
                <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-8">
                    {status === "success" ? (
                        <div className="flex h-full flex-col items-center justify-center text-center">
                            <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-500/20 text-green-400">
                                <Send className="h-8 w-8" />
                            </div>
                            <h3 className="text-2xl font-bold text-white">Email Client Opened!</h3>
                            <p className="mt-2 text-slate-400">Please click Send in your email client to complete your message.</p>
                            <p className="mt-1 text-sm text-slate-500">If your email client didn't open, please email us directly at info@theainewshub.com</p>
                            <button
                                onClick={() => setStatus("idle")}
                                className="mt-6 text-primary hover:underline"
                            >
                                Send another message
                            </button>
                        </div>
                    ) : (
                        <form onSubmit={handleSubmit} className="space-y-6">
                            <div className="grid gap-6 md:grid-cols-2">
                                <div className="space-y-2">
                                    <label className="text-sm font-medium text-slate-300">Name</label>
                                    <input
                                        type="text"
                                        required
                                        value={formData.name}
                                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white focus:border-primary focus:outline-none"
                                    />
                                </div>
                                <div className="space-y-2">
                                    <label className="text-sm font-medium text-slate-300">Email</label>
                                    <input
                                        type="email"
                                        required
                                        value={formData.email}
                                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white focus:border-primary focus:outline-none"
                                    />
                                </div>
                            </div>

                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-300">Subject</label>
                                <select
                                    value={formData.subject}
                                    onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                                    className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white focus:border-primary focus:outline-none"
                                >
                                    <option>General Inquiry</option>
                                    <option>News Tip</option>
                                    <option>Advertising / Partnership</option>
                                    <option>Report a Bug</option>
                                    <option>Feature Request</option>
                                </select>
                            </div>

                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-300">Message</label>
                                <textarea
                                    required
                                    rows={5}
                                    value={formData.message}
                                    onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                                    className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white focus:border-primary focus:outline-none"
                                ></textarea>
                            </div>

                            <button
                                type="submit"
                                disabled={status === "submitting"}
                                className="flex w-full items-center justify-center space-x-2 rounded-lg bg-primary px-6 py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-70"
                            >
                                {status === "submitting" ? (
                                    <span>Sending...</span>
                                ) : (
                                    <>
                                        <Send className="h-4 w-4" />
                                        <span>Send Message</span>
                                    </>
                                )}
                            </button>
                        </form>
                    )}
                </div>

                {/* Contact Info */}
                <div className="space-y-8">
                    {/* Company Info */}
                    <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
                        <div className="flex items-center space-x-2 mb-6">
                            <Building className="h-5 w-5 text-primary" />
                            <h3 className="text-xl font-bold text-white">Company Information</h3>
                        </div>

                        <div className="space-y-4 text-slate-400">
                            <p className="font-semibold text-white text-lg">The AI News Hub</p>
                            <p className="text-sm text-slate-500">Your Source for AI Intelligence</p>

                            <div className="flex items-center space-x-3">
                                <Mail className="w-5 h-5 text-primary flex-shrink-0" />
                                <a href="mailto:info@theainewshub.com" className="hover:text-primary transition-colors">
                                    info@theainewshub.com
                                </a>
                            </div>

                            <div className="flex items-center space-x-3">
                                <Globe className="w-5 h-5 text-primary flex-shrink-0" />
                                <a href="https://theainewshub.com" className="hover:text-primary transition-colors">
                                    theainewshub.com
                                </a>
                            </div>
                        </div>
                    </div>

                    {/* Response Time */}
                    <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                        <div className="flex items-center space-x-3 mb-3">
                            <Clock className="h-5 w-5 text-primary" />
                            <h4 className="font-semibold text-white">Response Time</h4>
                        </div>
                        <p className="text-sm text-slate-400">
                            We typically respond within 24-48 hours. For urgent matters, please indicate in the subject line.
                        </p>
                    </div>

                    {/* For Advertisers */}
                    <div className="rounded-xl border border-slate-800 bg-gradient-to-br from-purple-500/10 to-pink-500/10 p-6">
                        <h4 className="mb-2 font-semibold text-white">For Advertisers & Partners</h4>
                        <p className="mb-4 text-sm text-slate-400">
                            Interested in advertising or partnership opportunities? Reach a highly engaged audience of AI researchers, developers, and tech enthusiasts.
                        </p>
                        <a
                            href="mailto:info@theainewshub.com?subject=Advertising%20Inquiry"
                            className="inline-flex items-center text-sm font-medium text-primary hover:underline"
                        >
                            <Mail className="h-4 w-4 mr-1" />
                            Contact for Advertising →
                        </a>
                    </div>
                </div>
            </div>
        </div>
    );
}
