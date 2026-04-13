"use client";

import { useState, useEffect } from "react";
import { Mail, Key, Loader2, AlertCircle, Eye, EyeOff } from "lucide-react";
import Link from "next/link";
import { useSearchParams, useRouter } from "next/navigation";
import { useAuth } from "@/lib/AuthContext";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function LoginPage() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [rememberMe, setRememberMe] = useState(false);
    const [error, setError] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [step, setStep] = useState<"credentials" | "2fa">("credentials");
    const [tempToken, setTempToken] = useState<string | null>(null);
    const [totpCode, setTotpCode] = useState("");

    const searchParams = useSearchParams();
    const router = useRouter();
    const { login } = useAuth();
    const redirectUrl = searchParams.get("redirect") || "/dashboard";

    useEffect(() => {
        const token = localStorage.getItem("access_token");
        if (token) window.location.href = redirectUrl;
    }, [router, redirectUrl]);

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setIsLoading(true);

        try {
            const res = await fetch(`${API_URL}/api/auth/login`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ username: email, password }),
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Login failed");

            if (data.requires_2fa) {
                setTempToken(data.temp_token);
                setStep("2fa");
                return;
            }

            if (data.access_token) {
                // Use AuthContext login() to properly save token and refresh user
                await login(data.access_token);
                if (data.refresh_token) localStorage.setItem("refresh_token", data.refresh_token);
                window.location.href = redirectUrl;
            }
        } catch (err: any) {
            setError(err.message || "Failed to connect");
        } finally {
            setIsLoading(false);
        }
    };

    const handleVerify2FA = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setIsLoading(true);

        try {
            const res = await fetch(`${API_URL}/api/auth/login/2fa`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ temp_token: tempToken, code: totpCode }),
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "2FA verification failed");

            if (data.access_token) {
                await login(data.access_token);
                if (data.refresh_token) localStorage.setItem("refresh_token", data.refresh_token);
                window.location.href = redirectUrl;
            }
        } catch (err: any) {
            setError(err.message || "Verification failed");
            setTotpCode("");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 flex items-center justify-center bg-gradient-to-br from-slate-900 via-slate-950 to-black p-4">
            <div className="w-full max-w-md">
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 sm:p-8 backdrop-blur-md shadow-2xl">
                    {/* Header */}
                    <div className="mb-6 text-center">
                        <div className="mx-auto mb-3 flex h-14 w-14 sm:h-16 sm:w-16 items-center justify-center rounded-full bg-primary/20 ring-1 ring-primary/50">
                            <Mail className="h-7 w-7 sm:h-8 sm:w-8 text-primary" />
                        </div>
                        <h1 className="text-xl sm:text-2xl font-bold text-white">
                            {step === "credentials" ? "Welcome Back" : "Two-Factor Authentication"}
                        </h1>
                        <p className="mt-1 text-xs sm:text-sm text-slate-400">
                            {step === "credentials" ? "Sign in to your account" : "Enter the 6-digit code from your authenticator app"}
                        </p>
                    </div>

                    {/* Error */}
                    {error && (
                        <div className="mb-4 flex items-center gap-2 rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-xs sm:text-sm text-red-400">
                            <AlertCircle className="h-4 w-4 shrink-0" /><p>{error}</p>
                        </div>
                    )}

                    {step === "credentials" ? (
                        /* Credentials Form */
                        <form onSubmit={handleLogin} className="space-y-4">
                            {/* Email/Username */}
                            <div>
                                <label className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1 block">Email or Username</label>
                                <div className="relative">
                                    <Mail className="absolute left-3 top-1/2 h-4 w-4 sm:h-5 sm:w-5 -translate-y-1/2 text-slate-500" />
                                    <input type="text" value={email} onChange={(e) => setEmail(e.target.value)}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 sm:py-3 pl-10 pr-4 text-sm sm:text-base text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                        placeholder="Enter email or username" autoComplete="username" required />
                                </div>
                            </div>

                            {/* Password */}
                            <div>
                                <label className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1 block">Password</label>
                                <div className="relative">
                                    <Key className="absolute left-3 top-1/2 h-4 w-4 sm:h-5 sm:w-5 -translate-y-1/2 text-slate-500" />
                                    <input type={showPassword ? "text" : "password"} value={password} onChange={(e) => setPassword(e.target.value)}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 sm:py-3 pl-10 pr-12 text-sm sm:text-base text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                        placeholder="Enter password" autoComplete="current-password" required />
                                    <button type="button" onClick={() => setShowPassword(!showPassword)}
                                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300 p-1">
                                        {showPassword ? <EyeOff className="h-4 w-4 sm:h-5 sm:w-5" /> : <Eye className="h-4 w-4 sm:h-5 sm:w-5" />}
                                    </button>
                                </div>
                            </div>

                            {/* Remember Me */}
                            <div className="flex items-center">
                                <label className="flex items-center gap-2 cursor-pointer">
                                    <input type="checkbox" checked={rememberMe} onChange={(e) => setRememberMe(e.target.checked)}
                                        className="h-4 w-4 rounded border-slate-600 bg-slate-800 text-primary focus:ring-primary/50" />
                                    <span className="text-xs sm:text-sm text-slate-400">Remember me</span>
                                </label>
                            </div>

                            {/* Submit */}
                            <button type="submit" disabled={isLoading}
                                className="w-full rounded-lg bg-primary py-3 font-semibold text-sm sm:text-base text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 active:scale-[0.98]">
                                {isLoading ? (<><Loader2 className="h-4 w-4 animate-spin" />Signing in...</>) : "Sign In"}
                            </button>
                        </form>
                    ) : (
                        /* 2FA Form */
                        <form onSubmit={handleVerify2FA} className="space-y-5">
                            <div className="space-y-1">
                                <label className="text-xs font-medium uppercase tracking-wider text-slate-500">Authentication Code</label>
                                <input
                                    type="text"
                                    inputMode="numeric"
                                    pattern="[0-9]*"
                                    maxLength={6}
                                    value={totpCode}
                                    onChange={(e) => setTotpCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                    className="w-full rounded-lg border border-slate-700 bg-slate-800 py-4 px-4 text-white text-center text-2xl tracking-[0.5em] font-mono placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                    placeholder="000000"
                                    autoComplete="one-time-code"
                                    autoFocus
                                    required
                                />
                            </div>

                            <button
                                type="submit"
                                disabled={isLoading || totpCode.length !== 6}
                                className="w-full rounded-lg bg-primary py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                            >
                                {isLoading ? (
                                    <><Loader2 className="h-4 w-4 animate-spin" />Verifying...</>
                                ) : (
                                    "Verify & Login"
                                )}
                            </button>

                            <button
                                type="button"
                                onClick={() => { setStep("credentials"); setTotpCode(""); setError(""); }}
                                className="w-full text-sm text-slate-400 hover:text-white transition-colors"
                            >
                                ← Back to login
                            </button>
                        </form>
                    )}

                    {/* Links - only show on credentials step */}
                    {step === "credentials" && (
                        <div className="mt-5 text-center space-y-2">
                            <p className="text-xs sm:text-sm text-slate-400">Don't have an account?{" "}
                                <Link href={`/register${redirectUrl !== "/" ? `?redirect=${encodeURIComponent(redirectUrl)}` : ""}`}
                                    className="font-medium text-primary hover:underline">Create one</Link>
                            </p>
                            <Link href="/" className="text-[10px] sm:text-xs text-slate-500 hover:text-slate-400 block">← Back to News Portal</Link>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
