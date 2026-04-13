"use client";

import { useState, useEffect, useMemo } from "react";
import { User, Mail, Key, Loader2, AlertCircle, Eye, EyeOff, Check, X } from "lucide-react";
import Link from "next/link";
import { useSearchParams, useRouter } from "next/navigation";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const PASSWORD_REQUIREMENTS = [
    { key: "length", label: "8+ chars", test: (p: string) => p.length >= 8 },
    { key: "uppercase", label: "Uppercase", test: (p: string) => /[A-Z]/.test(p) },
    { key: "lowercase", label: "Lowercase", test: (p: string) => /[a-z]/.test(p) },
    { key: "number", label: "Number", test: (p: string) => /\d/.test(p) },
];

export default function RegisterPage() {
    const [username, setUsername] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [error, setError] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    
    const searchParams = useSearchParams();
    const router = useRouter();
    const redirectUrl = searchParams.get("redirect") || "/pricing";

    useEffect(() => {
        const token = localStorage.getItem("access_token");
        if (token) router.push(redirectUrl);
    }, [router, redirectUrl]);

    const passwordStrength = useMemo(() => {
        const passed = PASSWORD_REQUIREMENTS.filter(req => req.test(password));
        return {
            score: passed.length,
            total: PASSWORD_REQUIREMENTS.length,
            percentage: (passed.length / PASSWORD_REQUIREMENTS.length) * 100,
            requirements: PASSWORD_REQUIREMENTS.map(req => ({ ...req, passed: req.test(password) }))
        };
    }, [password]);

    const strengthColor = useMemo(() => {
        if (passwordStrength.percentage === 0) return "bg-slate-600";
        if (passwordStrength.percentage <= 25) return "bg-red-500";
        if (passwordStrength.percentage <= 50) return "bg-orange-500";
        if (passwordStrength.percentage <= 75) return "bg-yellow-500";
        return "bg-green-500";
    }, [passwordStrength.percentage]);

    const handleRegister = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        if (password !== confirmPassword) { setError("Passwords do not match"); return; }
        if (passwordStrength.score < PASSWORD_REQUIREMENTS.length) { setError("Password does not meet all requirements"); return; }

        setIsLoading(true);
        try {
            const res = await fetch(`${API_URL}/api/auth/register`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ username, email, password }),
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Registration failed");

            if (data.access_token) {
                localStorage.setItem("access_token", data.access_token);
                if (data.refresh_token) localStorage.setItem("refresh_token", data.refresh_token);
                router.push(redirectUrl);
            }
        } catch (err: any) {
            setError(err.message || "Failed to connect");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 flex items-center justify-center bg-gradient-to-br from-slate-900 via-slate-950 to-black p-4 overflow-y-auto">
            <div className="w-full max-w-md my-auto">
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 sm:p-8 backdrop-blur-md shadow-2xl">
                    {/* Header */}
                    <div className="mb-6 text-center">
                        <div className="mx-auto mb-3 flex h-14 w-14 sm:h-16 sm:w-16 items-center justify-center rounded-full bg-primary/20 ring-1 ring-primary/50">
                            <User className="h-7 w-7 sm:h-8 sm:w-8 text-primary" />
                        </div>
                        <h1 className="text-xl sm:text-2xl font-bold text-white">Create Account</h1>
                        <p className="mt-1 text-xs sm:text-sm text-slate-400">Sign up for AI-powered articles</p>
                    </div>

                    {/* Error */}
                    {error && (
                        <div className="mb-4 flex items-center gap-2 rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-xs sm:text-sm text-red-400">
                            <AlertCircle className="h-4 w-4 shrink-0" /><p>{error}</p>
                        </div>
                    )}

                    {/* Form */}
                    <form onSubmit={handleRegister} className="space-y-4">
                        {/* Username */}
                        <div>
                            <label className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1 block">Username</label>
                            <div className="relative">
                                <User className="absolute left-3 top-1/2 h-4 w-4 sm:h-5 sm:w-5 -translate-y-1/2 text-slate-500" />
                                <input type="text" value={username} onChange={(e) => setUsername(e.target.value.toLowerCase().replace(/[^a-z0-9_]/g, ''))}
                                    className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 sm:py-3 pl-10 pr-4 text-sm sm:text-base text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                    placeholder="Choose username" minLength={3} maxLength={50} required />
                            </div>
                        </div>

                        {/* Email */}
                        <div>
                            <label className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1 block">Email</label>
                            <div className="relative">
                                <Mail className="absolute left-3 top-1/2 h-4 w-4 sm:h-5 sm:w-5 -translate-y-1/2 text-slate-500" />
                                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                                    className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 sm:py-3 pl-10 pr-4 text-sm sm:text-base text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                    placeholder="Your email" required />
                            </div>
                        </div>

                        {/* Password */}
                        <div>
                            <label className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1 block">Password</label>
                            <div className="relative">
                                <Key className="absolute left-3 top-1/2 h-4 w-4 sm:h-5 sm:w-5 -translate-y-1/2 text-slate-500" />
                                <input type={showPassword ? "text" : "password"} value={password} onChange={(e) => setPassword(e.target.value)}
                                    className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 sm:py-3 pl-10 pr-12 text-sm sm:text-base text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                    placeholder="Create password" required />
                                <button type="button" onClick={() => setShowPassword(!showPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300 p-1">
                                    {showPassword ? <EyeOff className="h-4 w-4 sm:h-5 sm:w-5" /> : <Eye className="h-4 w-4 sm:h-5 sm:w-5" />}
                                </button>
                            </div>
                            {/* Strength Indicator */}
                            {password && (
                                <div className="mt-2 space-y-1.5">
                                    <div className="h-1 w-full rounded-full bg-slate-700 overflow-hidden">
                                        <div className={`h-full transition-all duration-300 ${strengthColor}`} style={{ width: `${passwordStrength.percentage}%` }} />
                                    </div>
                                    <div className="flex flex-wrap gap-x-3 gap-y-1">
                                        {passwordStrength.requirements.map(req => (
                                            <span key={req.key} className={`flex items-center gap-1 text-[10px] sm:text-xs ${req.passed ? 'text-green-400' : 'text-slate-500'}`}>
                                                {req.passed ? <Check className="h-3 w-3" /> : <X className="h-3 w-3" />}{req.label}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Confirm Password */}
                        <div>
                            <label className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1 block">Confirm Password</label>
                            <div className="relative">
                                <Key className="absolute left-3 top-1/2 h-4 w-4 sm:h-5 sm:w-5 -translate-y-1/2 text-slate-500" />
                                <input type={showPassword ? "text" : "password"} value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)}
                                    className={`w-full rounded-lg border bg-slate-800 py-2.5 sm:py-3 pl-10 pr-4 text-sm sm:text-base text-white placeholder-slate-500 focus:outline-none focus:ring-2 ${
                                        confirmPassword && password !== confirmPassword ? 'border-red-500 focus:ring-red-500/50' : 'border-slate-700 focus:border-primary focus:ring-primary/50'
                                    }`} placeholder="Confirm password" required />
                            </div>
                            {confirmPassword && password !== confirmPassword && <p className="text-[10px] sm:text-xs text-red-400 mt-1">Passwords do not match</p>}
                        </div>

                        {/* Terms */}
                        <p className="text-[10px] sm:text-xs text-slate-500">By creating an account, you agree to our{" "}
                            <Link href="/legal" className="text-primary hover:underline">Terms</Link> and{" "}
                            <Link href="/privacy" className="text-primary hover:underline">Privacy Policy</Link>.
                        </p>

                        {/* Submit */}
                        <button type="submit" disabled={isLoading || passwordStrength.score < PASSWORD_REQUIREMENTS.length || password !== confirmPassword}
                            className="w-full rounded-lg bg-primary py-3 font-semibold text-sm sm:text-base text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 active:scale-[0.98]">
                            {isLoading ? (<><Loader2 className="h-4 w-4 animate-spin" />Creating...</>) : "Create Account"}
                        </button>
                    </form>

                    {/* Links */}
                    <div className="mt-5 text-center space-y-2">
                        <p className="text-xs sm:text-sm text-slate-400">Already have an account?{" "}
                            <Link href={`/login${redirectUrl !== "/pricing" ? `?redirect=${encodeURIComponent(redirectUrl)}` : ""}`}
                                className="font-medium text-primary hover:underline">Sign in</Link>
                        </p>
                        <Link href="/" className="text-[10px] sm:text-xs text-slate-500 hover:text-slate-400 block">← Back to News Portal</Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
