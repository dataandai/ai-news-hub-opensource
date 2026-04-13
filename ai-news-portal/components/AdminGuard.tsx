"use client";

import { useState, useEffect } from "react";
import { Lock, User, Key, AlertCircle, Loader2, Smartphone, QrCode } from "lucide-react";

interface AdminGuardProps {
    children: React.ReactNode;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function AdminGuard({ children }: AdminGuardProps) {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [totpCode, setTotpCode] = useState("");
    const [tempToken, setTempToken] = useState<string | null>(null);
    const [step, setStep] = useState<"credentials" | "2fa" | "setup">("credentials");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(true);
    const [isLoggingIn, setIsLoggingIn] = useState(false);
    const [qrCodeBase64, setQrCodeBase64] = useState("");

    useEffect(() => {
        const validateSession = async () => {
            const token = localStorage.getItem("access_token");

            if (!token) {
                setLoading(false);
                return;
            }

            try {
                // Verify token validity with backend
                const res = await fetch(`${API_URL}/api/auth/me`, {
                    headers: {
                        "Authorization": `Bearer ${token}`
                    }
                });

                if (res.ok) {
                    const userData = await res.json();
                    // Check if user has admin role
                    if (userData.role !== "admin") {
                        console.warn("Access denied: User is not an admin");
                        setError("Admin role required. You are logged in as a regular user.");
                        setIsAuthenticated(false);
                    } else {
                        setIsAuthenticated(true);
                    }
                } else {
                    // Token is invalid or expired
                    console.warn("Session invalid, clearing tokens");
                    localStorage.removeItem("access_token");
                    localStorage.removeItem("refresh_token");
                    sessionStorage.removeItem("admin_auth");
                    setIsAuthenticated(false);
                }
            } catch (err) {
                console.error("Session validation error:", err);
                // FAIL-CLOSED: Any error means no authentication
                // Clear tokens to force re-login
                localStorage.removeItem("access_token");
                localStorage.removeItem("refresh_token");
                sessionStorage.removeItem("admin_auth");
                setIsAuthenticated(false);
            } finally {
                setLoading(false);
            }
        };

        validateSession();
    }, []);

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setIsLoggingIn(true);

        try {
            const res = await fetch(`${API_URL}/api/auth/login`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ username, password }),
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Login failed");
            }

            // Handle 2FA requirement
            if (data.requires_2fa && data.temp_token) {
                setTempToken(data.temp_token);

                // Check if setup is needed
                if (data.is_2fa_setup_complete === false) {
                    await initiateSetup(data.temp_token);
                } else {
                    setStep("2fa");
                }
                return;
            }

            // Success without 2FA
            if (data.access_token) {
                localStorage.setItem("access_token", data.access_token);
                if (data.refresh_token) {
                    localStorage.setItem("refresh_token", data.refresh_token);
                }
                sessionStorage.setItem("admin_auth", "true");
                setIsAuthenticated(true);
            } else {
                setError("No access token received");
            }

        } catch (err: any) {
            console.error("Login error:", err);
            setError(err.message || "Failed to connect to server");
        } finally {
            setIsLoggingIn(false);
        }
    };

    const initiateSetup = async (token: string) => {
        try {
            const res = await fetch(`${API_URL}/api/auth/2fa/setup`, {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Failed to start setup");

            setQrCodeBase64(data.qr_code);
            setStep("setup");
        } catch (err: any) {
            setError(err.message || "Failed to start 2FA setup");
            setStep("credentials"); // Fallback
        }
    };

    const handleVerify2FA = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setIsLoggingIn(true);

        try {
            const res = await fetch(`${API_URL}/api/auth/login/2fa`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ temp_token: tempToken, code: totpCode }),
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "2FA verification failed");
            }

            // Success
            if (data.access_token) {
                localStorage.setItem("access_token", data.access_token);
                if (data.refresh_token) {
                    localStorage.setItem("refresh_token", data.refresh_token);
                }
                sessionStorage.setItem("admin_auth", "true");
                setIsAuthenticated(true);
            } else {
                setError("No access token received");
            }

        } catch (err: any) {
            console.error("2FA error:", err);
            setError(err.message || "Verification failed");
            setTotpCode("");
        } finally {
            setIsLoggingIn(false);
        }
    };

    const handleEnable2FA = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setIsLoggingIn(true);

        try {
            const res = await fetch(`${API_URL}/api/auth/2fa/enable`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${tempToken}`
                },
                body: JSON.stringify({ code: totpCode }),
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Failed to enable 2FA");
            }

            // After enabling, we usually get recovery codes or success. 
            // We still need to "login" fully. 
            // Ideally, the backend should return the access token here OR we call login/2fa again.
            // Let's try calling login/2fa immediately with the same code.

            await handleVerify2FA(e);

        } catch (err: any) {
            console.error("Enable 2FA error:", err);
            setError(err.message || "Failed to verify and enable 2FA");
            setTotpCode("");
            setIsLoggingIn(false);
        }
    };

    const handleBackToCredentials = () => {
        setStep("credentials");
        setTempToken(null);
        setTotpCode("");
        setError("");
    };

    const handleLogout = () => {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        sessionStorage.removeItem("admin_auth");
        setIsAuthenticated(false);
        setUsername("");
        setPassword("");
        setTotpCode("");
        setTempToken(null);
        setStep("credentials");
    };

    if (loading) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-slate-950">
                <Loader2 className="h-8 w-8 animate-spin text-primary" />
            </div>
        );
    }

    if (!isAuthenticated) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-900 via-slate-950 to-black px-4">
                <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/50 p-8 backdrop-blur-md shadow-2xl">
                    <div className="mb-8 text-center">
                        <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-primary/20 ring-1 ring-primary/50">
                            {step === "credentials" ? (
                                <Lock className="h-8 w-8 text-primary" />
                            ) : step === "setup" ? (
                                <QrCode className="h-8 w-8 text-primary" />
                            ) : (
                                <Smartphone className="h-8 w-8 text-primary" />
                            )}
                        </div>
                        <h1 className="text-2xl font-bold text-white">
                            {step === "credentials" ? "Admin Access" : step === "setup" ? "Setup 2FA" : "Two-Factor Authentication"}
                        </h1>
                        <p className="mt-2 text-sm text-slate-400">
                            {step === "credentials"
                                ? "Sign in to manage The AI News Hub"
                                : step === "setup"
                                    ? "Scan the QR code with your authenticator app"
                                    : "Enter the 6-digit code from your authenticator app"}
                        </p>
                    </div>

                    {error && (
                        <div className="mb-5 flex items-center gap-2 rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-400">
                            <AlertCircle className="h-4 w-4 shrink-0" />
                            <p>{error}</p>
                        </div>
                    )}

                    {step === "credentials" && (
                        <form onSubmit={handleLogin} className="space-y-5">
                            <div className="space-y-1">
                                <label className="text-xs font-medium uppercase tracking-wider text-slate-500">
                                    Username
                                </label>
                                <div className="relative">
                                    <User className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-500" />
                                    <input
                                        type="text"
                                        value={username}
                                        onChange={(e) => setUsername(e.target.value)}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 pl-10 pr-4 text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                        placeholder="Enter username"
                                        autoComplete="username"
                                        required
                                    />
                                </div>
                            </div>

                            <div className="space-y-1">
                                <label className="text-xs font-medium uppercase tracking-wider text-slate-500">
                                    Password
                                </label>
                                <div className="relative">
                                    <Key className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-500" />
                                    <input
                                        type="password"
                                        value={password}
                                        onChange={(e) => setPassword(e.target.value)}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 py-2.5 pl-10 pr-4 text-white placeholder-slate-500 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/50"
                                        placeholder="Enter password"
                                        autoComplete="current-password"
                                        required
                                    />
                                </div>
                            </div>

                            <button
                                type="submit"
                                disabled={isLoggingIn}
                                className="w-full rounded-lg bg-primary py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                            >
                                {isLoggingIn ? (
                                    <>
                                        <Loader2 className="h-4 w-4 animate-spin" />
                                        Authenticating...
                                    </>
                                ) : (
                                    "Continue"
                                )}
                            </button>
                        </form>
                    )}

                    {step === "setup" && (
                        <div className="space-y-6">
                            <div className="flex justify-center rounded-xl bg-white p-4">
                                {qrCodeBase64 && (
                                    <img
                                        src={`data:image/png;base64,${qrCodeBase64}`}
                                        alt="2FA QR Code"
                                        width={200}
                                        height={200}
                                        className="mx-auto"
                                    />
                                )}
                            </div>

                            <form onSubmit={handleEnable2FA} className="space-y-5">
                                <div className="space-y-1">
                                    <label className="text-xs font-medium uppercase tracking-wider text-slate-500">
                                        Verification Code
                                    </label>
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
                                    disabled={isLoggingIn || totpCode.length !== 6}
                                    className="w-full rounded-lg bg-primary py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                                >
                                    {isLoggingIn ? (
                                        <>
                                            <Loader2 className="h-4 w-4 animate-spin" />
                                            Verifying...
                                        </>
                                    ) : (
                                        "Enable & Login"
                                    )}
                                </button>
                            </form>
                        </div>
                    )}

                    {step === "2fa" && (
                        <form onSubmit={handleVerify2FA} className="space-y-5">
                            <div className="space-y-1">
                                <label className="text-xs font-medium uppercase tracking-wider text-slate-500">
                                    Authentication Code
                                </label>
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
                                disabled={isLoggingIn || totpCode.length !== 6}
                                className="w-full rounded-lg bg-primary py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                            >
                                {isLoggingIn ? (
                                    <>
                                        <Loader2 className="h-4 w-4 animate-spin" />
                                        Verifying...
                                    </>
                                ) : (
                                    "Verify & Login"
                                )}
                            </button>

                            <button
                                type="button"
                                onClick={handleBackToCredentials}
                                className="w-full text-sm text-slate-400 hover:text-white transition-colors"
                            >
                                ← Back to login
                            </button>
                        </form>
                    )}

                    <div className="mt-6 text-center">
                        <p className="text-xs text-slate-500">
                            {step === "credentials"
                                ? "Protected by secure JWT authentication"
                                : "Enter the code from your authenticator app"}
                        </p>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <>
            {/* Hidden logout trigger for testing/dev - usually this would be in the layout */}
            {/* <div className="fixed bottom-4 right-4 z-50 opacity-0 hover:opacity-100 transition-opacity">
                <button
                    onClick={handleLogout}
                    className="rounded-lg bg-red-500/10 px-3 py-1 text-xs text-red-400 hover:bg-red-500/20 border border-red-500/20"
                >
                    Force Logout
                </button>
            </div> */}
            {children}
        </>
    );
}
