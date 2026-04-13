"use client";

import { CalendarDays, MapPin, Users, Video, RefreshCw, AlertCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import { useState, useEffect } from "react";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Event {
    name: string;
    date: string;
    location: string;
    description: string;
    url: string;
}

export default function CalendarPage() {
    const [events, setEvents] = useState<Event[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const fetchEvents = async () => {
        setLoading(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE_URL}/api/events`);
            if (!response.ok) throw new Error("Failed to fetch events");
            const data = await response.json();

            // Handle different JSON structures
            const eventList = data.events || data || [];
            if (Array.isArray(eventList)) {
                setEvents(eventList);
            } else {
                setEvents([]);
            }
        } catch (err) {
            console.error(err);
            setError("Could not load events. The Event Assistant might be sleeping.");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchEvents();
    }, []);

    const triggerEventAssistant = async () => {
        setLoading(true);
        try {
            await fetch(`${API_BASE_URL}/run-event-assistant`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({})
            });
            // Wait a bit then reload (in reality, agent takes time, but this gives feedback)
            setTimeout(fetchEvents, 2000);
        } catch (e) {
            console.error(e);
        }
    };

    return (
        <div className="space-y-8">
            <div className="flex items-center justify-between border-b border-slate-800 pb-6">
                <div className="flex items-center space-x-4">
                    <div className="rounded-lg bg-orange-500/10 p-3">
                        <CalendarDays className="h-8 w-8 text-orange-400" />
                    </div>
                    <div>
                        <h1 className="text-3xl font-bold tracking-tight text-white">
                            Event <span className="text-orange-400">Horizon</span>
                        </h1>
                        <p className="text-slate-400">
                            Upcoming AI conferences, deadlines, and launches.
                        </p>
                    </div>
                </div>
                <button
                    onClick={triggerEventAssistant}
                    className="flex items-center space-x-2 rounded-lg bg-slate-800 px-4 py-2 text-sm font-medium text-slate-300 hover:bg-slate-700 transition-colors"
                >
                    <RefreshCw className={cn("h-4 w-4", loading && "animate-spin")} />
                    <span>Refresh Events</span>
                </button>
            </div>

            {error && (
                <div className="rounded-lg border border-red-500/20 bg-red-500/10 p-4 text-red-400 flex items-center space-x-2">
                    <AlertCircle className="h-5 w-5" />
                    <span>{error}</span>
                </div>
            )}

            {loading && events.length === 0 ? (
                <div className="flex justify-center py-20">
                    <div className="h-8 w-8 animate-spin rounded-full border-2 border-orange-500 border-t-transparent" />
                </div>
            ) : events.length === 0 ? (
                <div className="text-center py-20 text-slate-500">
                    <CalendarDays className="mx-auto h-12 w-12 opacity-20 mb-4" />
                    <p>No upcoming events found. Try refreshing.</p>
                </div>
            ) : (
                <div className="grid gap-4">
                    {events.map((event, index) => (
                        <div
                            key={index}
                            className="group flex flex-col md:flex-row md:items-center justify-between rounded-xl border border-slate-800 bg-slate-900/40 p-4 transition-all hover:border-slate-700 hover:bg-slate-900/60"
                        >
                            <div className="flex items-start space-x-6">
                                <div className="hidden md:flex flex-col items-center justify-center rounded-lg bg-slate-800 p-3 font-bold text-white group-hover:bg-slate-700 min-w-[80px]">
                                    <span className="text-xs uppercase text-slate-400 text-center">{event.date.split(" ")[0]}</span>
                                    <span className="text-lg text-center leading-tight">{event.date.replace(event.date.split(" ")[0], "")}</span>
                                </div>

                                <div>
                                    <h3 className="text-lg font-bold text-white group-hover:text-primary transition-colors">
                                        {event.name}
                                    </h3>
                                    <p className="text-sm text-slate-400 mt-1 mb-2 max-w-2xl">
                                        {event.description}
                                    </p>
                                    <div className="flex items-center space-x-4 text-sm text-slate-500">
                                        <span className="flex items-center">
                                            {event.location.toLowerCase().includes("online") ? (
                                                <Video className="mr-1.5 h-3 w-3" />
                                            ) : (
                                                <MapPin className="mr-1.5 h-3 w-3" />
                                            )}
                                            {event.location}
                                        </span>
                                        <span className="flex items-center text-orange-400/80">
                                            <CalendarDays className="mr-1.5 h-3 w-3" />
                                            {event.date}
                                        </span>
                                    </div>
                                </div>
                            </div>

                            <div className="mt-4 md:mt-0 flex md:flex-col gap-2">
                                <a
                                    href={event.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex-1 whitespace-nowrap rounded-lg bg-primary/10 px-4 py-2 text-center text-sm font-medium text-primary hover:bg-primary/20 transition-colors"
                                >
                                    View Details
                                </a>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
