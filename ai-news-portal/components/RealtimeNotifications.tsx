"use client";

import { useEffect, useState } from "react";
import { X, Bell } from "lucide-react";
import { useWebSocket } from "@/lib/useWebSocket";
import Link from "next/link";

interface ToastProps {
    id: number;
    title: string;
    category: string;
    onClose: () => void;
}

function Toast({ id, title, category, onClose }: ToastProps) {
    useEffect(() => {
        const timer = setTimeout(onClose, 8000); // Auto-close after 8 seconds
        return () => clearTimeout(timer);
    }, [onClose]);

    return (
        <div className="animate-slide-in-right rounded-lg border border-slate-700 bg-slate-900 p-4 shadow-2xl backdrop-blur-md">
            <div className="flex items-start space-x-3">
                <div className="rounded-full bg-primary/20 p-2">
                    <Bell className="h-4 w-4 text-primary" />
                </div>
                <div className="flex-1">
                    <p className="text-xs font-semibold text-primary uppercase">{category}</p>
                    <Link href={`/article/${id}`} className="mt-1 text-sm font-medium text-white hover:text-primary line-clamp-2">
                        {title}
                    </Link>
                </div>
                <button onClick={onClose} className="text-slate-500 hover:text-white">
                    <X className="h-4 w-4" />
                </button>
            </div>
        </div>
    );
}

export function RealtimeNotifications() {
    const [toasts, setToasts] = useState<Array<{ id: number; title: string; category: string }>>([]);

    // Build WebSocket URL from API URL env var (convert http(s) to ws(s))
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    const wsUrl = apiUrl.replace(/^http/, 'ws') + '/ws';
    const { lastMessage } = useWebSocket(wsUrl);

    useEffect(() => {
        if (lastMessage && lastMessage.type === 'new_article') {
            const { id, title, category } = lastMessage.data;
            setToasts(prev => [...prev, { id, title, category }]);
        }
    }, [lastMessage]);

    const removeToast = (id: number) => {
        setToasts(prev => prev.filter(t => t.id !== id));
    };

    return (
        <div className="fixed top-20 right-4 z-50 flex flex-col space-y-3">
            {toasts.map((toast) => (
                <Toast
                    key={toast.id}
                    id={toast.id}
                    title={toast.title}
                    category={toast.category}
                    onClose={() => removeToast(toast.id)}
                />
            ))}
        </div>
    );
}
