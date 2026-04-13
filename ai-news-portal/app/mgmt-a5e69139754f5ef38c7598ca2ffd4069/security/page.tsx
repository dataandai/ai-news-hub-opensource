"use client";

import { useState } from "react";
import { AdminGuard } from "@/components/AdminGuard";
import { Shield, Key, Smartphone, LogOut, AlertTriangle, Check, Copy, Download, ChevronRight } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getAuthHeaders(): HeadersInit {
    const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
    return token
        ? { "Authorization": `Bearer ${token}`, "Content-Type": "application/json" }
        : { "Content-Type": "application/json" };
}

interface SetupData {
    secret: string;
    qr_code: string;
    recovery_codes: string[];
}

export default function SecurityPage() {
    const [twoFactorEnabled, setTwoFactorEnabled] = useState(false);
    const [setupData, setSetupData] = useState<SetupData | null>(null);
    const [verifyCode, setVerifyCode] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);
    const [step, setStep] = useState<'idle' | 'setup' | 'verify' | 'complete'>('idle');
    const [copiedIndex, setCopiedIndex] = useState<number | null>(null);

    // Start 2FA Setup
    const handleStartSetup = async () => {
        setIsLoading(true);
        setMessage(null);

        try {
            const res = await fetch(`${API_URL}/api/auth/2fa/setup`, {
                method: "POST",
                headers: getAuthHeaders()
            });

            if (res.ok) {
                const data = await res.json();
                setSetupData(data);
                setStep('setup');
            } else {
                setMessage({ type: 'error', text: "Failed to start 2FA setup" });
            }
        } catch (error) {
            setMessage({ type: 'error', text: "Network error" });
        } finally {
            setIsLoading(false);
        }
    };

    // Verify and Enable 2FA
    const handleEnable = async () => {
        if (!setupData || !verifyCode) return;

        setIsLoading(true);
        setMessage(null);

        try {
            const res = await fetch(`${API_URL}/api/auth/2fa/enable`, {
                method: "POST",
                headers: getAuthHeaders(),
                body: JSON.stringify({ code: verifyCode })
            });

            if (res.ok) {
                setTwoFactorEnabled(true);
                setStep('complete');
                setMessage({ type: 'success', text: "2FA is now enabled! Make sure you saved your recovery codes." });
            } else {
                setMessage({ type: 'error', text: "Invalid code. Please try again." });
            }
        } catch (error) {
            setMessage({ type: 'error', text: "Network error" });
        } finally {
            setIsLoading(false);
        }
    };

    // Copy recovery code
    const copyCode = (code: string, index: number) => {
        navigator.clipboard.writeText(code);
        setCopiedIndex(index);
        setTimeout(() => setCopiedIndex(null), 2000);
    };

    // Download all recovery codes
    const downloadCodes = () => {
        if (!setupData) return;
        const content = `The AI News Hub - Recovery Codes\n================================\nGenerated: ${new Date().toISOString()}\n\n${setupData.recovery_codes.map((c, i) => `${i + 1}. ${c}`).join('\n')}\n\n⚠️ Keep these codes safe! Each code can only be used once.`;
        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'ainews-recovery-codes.txt';
        a.click();
    };

    return (
        <AdminGuard>
            <div className="mx-auto max-w-3xl space-y-8 px-4 py-8">
                {/* Header */}
                <div className="flex items-center justify-between border-b border-slate-800 pb-6">
                    <div>
                        <h1 className="flex items-center heading-hero text-white">
                            <Shield className="mr-3 h-10 w-10 text-green-500" />
                            Security Settings
                        </h1>
                        <p className="mt-2 text-slate-400">
                            Manage your account security and two-factor authentication
                        </p>
                    </div>
                    <a href="/mgmt-a5e69139754f5ef38c7598ca2ffd4069" className="text-sm text-slate-400 hover:text-white">
                        ← Back to Dashboard
                    </a>
                </div>

                {/* Message */}
                {message && (
                    <div className={`rounded-lg p-4 ${message.type === 'success' ? 'bg-green-500/10 text-green-400 border border-green-500/20' : 'bg-red-500/10 text-red-400 border border-red-500/20'
                        }`}>
                        {message.text}
                    </div>
                )}

                {/* 2FA Section */}
                <section className="rounded-xl border border-slate-800 bg-slate-900/50 overflow-hidden">
                    <div className="flex items-center justify-between p-6 border-b border-slate-800">
                        <div className="flex items-center space-x-4">
                            <div className={`rounded-full p-3 ${twoFactorEnabled ? 'bg-green-500/20' : 'bg-slate-800'}`}>
                                <Smartphone className={`h-6 w-6 ${twoFactorEnabled ? 'text-green-500' : 'text-slate-500'}`} />
                            </div>
                            <div>
                                <h2 className="text-xl font-bold text-white">Two-Factor Authentication</h2>
                                <p className="text-sm text-slate-400">
                                    {twoFactorEnabled
                                        ? "Your account is protected with 2FA"
                                        : "Add an extra layer of security to your account"}
                                </p>
                            </div>
                        </div>
                        <div className={`px-3 py-1 rounded-full text-xs font-medium ${twoFactorEnabled
                            ? 'bg-green-500/20 text-green-400'
                            : 'bg-yellow-500/20 text-yellow-400'
                            }`}>
                            {twoFactorEnabled ? 'Enabled' : 'Disabled'}
                        </div>
                    </div>

                    <div className="p-6">
                        {step === 'idle' && !twoFactorEnabled && (
                            <div className="text-center py-8">
                                <Key className="mx-auto h-12 w-12 text-slate-600 mb-4" />
                                <p className="text-slate-400 mb-6 max-w-md mx-auto">
                                    Two-factor authentication adds an extra layer of security. You'll need your phone to log in.
                                </p>
                                <button
                                    onClick={handleStartSetup}
                                    disabled={isLoading}
                                    className="px-6 py-3 bg-primary rounded-lg font-medium text-white hover:bg-primary/90 disabled:opacity-50"
                                >
                                    {isLoading ? "Loading..." : "Set Up 2FA"}
                                </button>
                            </div>
                        )}

                        {step === 'setup' && setupData && (
                            <div className="space-y-6">
                                {/* Step 1: QR Code */}
                                <div className="bg-slate-800/50 rounded-lg p-6">
                                    <h3 className="text-lg font-medium text-white mb-4 flex items-center">
                                        <span className="w-6 h-6 rounded-full bg-primary text-white text-sm flex items-center justify-center mr-3">1</span>
                                        Scan QR Code
                                    </h3>
                                    <div className="flex flex-col md:flex-row items-center gap-6">
                                        <div className="bg-white p-4 rounded-lg">
                                            <img
                                                src={`data:image/png;base64,${setupData.qr_code}`}
                                                alt="2FA QR Code"
                                                className="w-48 h-48"
                                            />
                                        </div>
                                        <div className="text-slate-400 text-sm">
                                            <p className="mb-2">Open your authenticator app and scan this QR code:</p>
                                            <ul className="list-disc list-inside space-y-1">
                                                <li>Google Authenticator</li>
                                                <li>Microsoft Authenticator</li>
                                                <li>Authy</li>
                                            </ul>
                                            <p className="mt-4 text-xs text-slate-500">
                                                Manual key: <code className="bg-slate-700 px-2 py-1 rounded">{setupData.secret}</code>
                                            </p>
                                        </div>
                                    </div>
                                </div>

                                {/* Step 2: Recovery Codes */}
                                <div className="bg-slate-800/50 rounded-lg p-6">
                                    <h3 className="text-lg font-medium text-white mb-4 flex items-center">
                                        <span className="w-6 h-6 rounded-full bg-primary text-white text-sm flex items-center justify-center mr-3">2</span>
                                        Save Recovery Codes
                                    </h3>
                                    <div className="bg-yellow-500/10 border border-yellow-500/20 rounded-lg p-4 mb-4">
                                        <div className="flex items-start space-x-3">
                                            <AlertTriangle className="h-5 w-5 text-yellow-400 flex-shrink-0 mt-0.5" />
                                            <p className="text-sm text-yellow-400">
                                                Save these codes securely! You'll need them if you lose access to your authenticator app. Each code can only be used once.
                                            </p>
                                        </div>
                                    </div>
                                    <div className="grid grid-cols-2 md:grid-cols-5 gap-2 mb-4">
                                        {setupData.recovery_codes.map((code, i) => (
                                            <button
                                                key={i}
                                                onClick={() => copyCode(code, i)}
                                                className="flex items-center justify-between px-3 py-2 bg-slate-700 rounded text-sm font-mono text-white hover:bg-slate-600"
                                            >
                                                {code}
                                                {copiedIndex === i ? (
                                                    <Check className="h-3 w-3 text-green-400 ml-1" />
                                                ) : (
                                                    <Copy className="h-3 w-3 text-slate-400 ml-1" />
                                                )}
                                            </button>
                                        ))}
                                    </div>
                                    <button
                                        onClick={downloadCodes}
                                        className="flex items-center space-x-2 text-sm text-primary hover:text-primary/80"
                                    >
                                        <Download className="h-4 w-4" />
                                        <span>Download all codes</span>
                                    </button>
                                </div>

                                {/* Step 3: Verify */}
                                <div className="bg-slate-800/50 rounded-lg p-6">
                                    <h3 className="text-lg font-medium text-white mb-4 flex items-center">
                                        <span className="w-6 h-6 rounded-full bg-primary text-white text-sm flex items-center justify-center mr-3">3</span>
                                        Verify Setup
                                    </h3>
                                    <p className="text-slate-400 text-sm mb-4">
                                        Enter the 6-digit code from your authenticator app to complete setup:
                                    </p>
                                    <div className="flex items-center space-x-4">
                                        <input
                                            type="text"
                                            value={verifyCode}
                                            onChange={(e) => setVerifyCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                            placeholder="000000"
                                            className="w-32 px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white text-center text-xl tracking-widest font-mono"
                                            maxLength={6}
                                        />
                                        <button
                                            onClick={handleEnable}
                                            disabled={verifyCode.length !== 6 || isLoading}
                                            className="px-6 py-2 bg-green-600 rounded-lg font-medium text-white hover:bg-green-500 disabled:opacity-50 flex items-center space-x-2"
                                        >
                                            <Check className="h-4 w-4" />
                                            <span>{isLoading ? "Verifying..." : "Enable 2FA"}</span>
                                        </button>
                                    </div>
                                </div>
                            </div>
                        )}

                        {step === 'complete' && (
                            <div className="text-center py-8">
                                <div className="w-16 h-16 rounded-full bg-green-500/20 flex items-center justify-center mx-auto mb-4">
                                    <Check className="h-8 w-8 text-green-500" />
                                </div>
                                <h3 className="text-xl font-bold text-white mb-2">2FA Enabled Successfully!</h3>
                                <p className="text-slate-400 mb-6">
                                    Your account is now protected with two-factor authentication.
                                </p>
                                <a
                                    href="/mgmt-a5e69139754f5ef38c7598ca2ffd4069"
                                    className="inline-flex items-center space-x-2 text-primary hover:text-primary/80"
                                >
                                    <span>Back to Dashboard</span>
                                    <ChevronRight className="h-4 w-4" />
                                </a>
                            </div>
                        )}

                        {twoFactorEnabled && step === 'idle' && (
                            <div className="flex items-center justify-between py-4">
                                <p className="text-slate-400">
                                    2FA is currently active on your account.
                                </p>
                                <button
                                    className="px-4 py-2 border border-red-500/30 text-red-400 rounded-lg hover:bg-red-500/10"
                                >
                                    Disable 2FA
                                </button>
                            </div>
                        )}
                    </div>
                </section>
            </div>
        </AdminGuard>
    );
}
