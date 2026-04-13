"use client";

import { HeroSection } from "@/components/HeroSection";
import { HeroAnimation } from "@/components/HeroAnimation";
import { NewsletterSignup } from "@/components/NewsletterSignup";
import { NewsCard } from "@/components/NewsCard";
import { Sparkles, TrendingUp, Zap } from "lucide-react";
import { fetchArticles, Article } from "@/lib/api";
import { useState, useEffect } from "react";
import { TrendingWidget } from "@/components/TrendingWidget";
import { AgentActivityWidget } from "@/components/AgentActivityWidget";
import { Bell, Check, Loader2, Radio, RefreshCw } from "lucide-react";
import { cn } from "@/lib/utils";
import { WebSiteSchema, OrganizationSchema } from "@/components/StructuredData";

const MOCK_NEWS = [
  {
    id: 1,
    title: "GPT-5 Architecture Leaked: What We Know So Far",
    summary: "Internal documents suggest a massive shift towards sparse mixture-of-experts models with enhanced reasoning capabilities. The new architecture promises 10x efficiency gains.",
    category: "Coding" as const,
    source: "The Information",
    timestamp: "2h ago",
    expertCount: 12,
    featured: true,
    hasKnowledgeGraph: true,
  },
  {
    id: 2,
    title: "DeepMind's AlphaFold 3 Solves Protein Folding at Scale",
    summary: "The latest iteration of AlphaFold can now predict the structure of nearly all known proteins with atomic accuracy, revolutionizing drug discovery.",
    category: "Science" as const,
    source: "Nature",
    timestamp: "4h ago",
    expertCount: 8,
    hasKnowledgeGraph: false,
  },
  {
    id: 3,
    title: "NVIDIA Stock Surges as AI Chip Demand Outstrips Supply",
    summary: "Jensen Huang announces new H200 chips are sold out until 2025. Analysts predict another record-breaking quarter for the chip giant.",
    category: "Business" as const,
    source: "Bloomberg",
    timestamp: "5h ago",
    expertCount: 24,
    hasKnowledgeGraph: false,
  },
  {
    id: 4,
    title: "Open Source LLMs Close the Gap with Proprietary Models",
    summary: "Meta's Llama 3 70B outperforms GPT-4 on several coding benchmarks, signaling a new era for open weights.",
    category: "Coding" as const,
    source: "Hugging Face",
    timestamp: "6h ago",
    expertCount: 15,
    hasKnowledgeGraph: false,
  },
  {
    id: 5,
    title: "AI Regulation: EU AI Act Enters Final Stages",
    summary: "Lawmakers agree on tiered risk categories. High-risk AI systems will face strict compliance requirements starting next year.",
    category: "Business" as const,
    source: "TechCrunch",
    timestamp: "8h ago",
    expertCount: 6,
    hasKnowledgeGraph: false,
  },
];

export default function Home() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [lastRefreshed, setLastRefreshed] = useState<string | null>(null);
  const [dailyTopics, setDailyTopics] = useState<string[]>([]);
  const [pushNotifications, setPushNotifications] = useState({
    breakingNews: true,
    newEditorial: false
  });
  const [settingsLoaded, setSettingsLoaded] = useState(false);

  async function loadArticles(showLoading: boolean = true) {
    if (showLoading) setLoading(true);
    const data = await fetchArticles();

    // If no articles from backend, use mock data
    if (data.length === 0) {
      setArticles(MOCK_NEWS as any);
    } else {
      setArticles(data);
    }

    if (showLoading) setLoading(false);
  }

  // Refresh button handler - silent refresh without spinner
  const handleRefresh = async () => {
    setIsRefreshing(true);
    await loadArticles(false);
    setIsRefreshing(false);
    setLastRefreshed(new Date().toLocaleTimeString());
  };

  useEffect(() => {
    loadArticles();
    fetchTopics();

    // Load settings for notifications
    const savedSettings = localStorage.getItem('ai-news-settings');
    if (savedSettings) {
      try {
        const settings = JSON.parse(savedSettings);
        if (settings.pushNotifications) {
          setPushNotifications(settings.pushNotifications);
        }
      } catch (e) {
        console.error("Failed to load settings", e);
      }
    }
    setSettingsLoaded(true);

    // Auto-refresh articles every 30 seconds (silent, no spinner)
    const refreshInterval = setInterval(() => {
      loadArticles(false);
    }, 30000);

    return () => clearInterval(refreshInterval);
  }, []);

  // Save notification settings when changed (only after initial load)
  useEffect(() => {
    if (settingsLoaded) {
      const savedSettings = localStorage.getItem('ai-news-settings');
      let settings = {};
      if (savedSettings) {
        try {
          settings = JSON.parse(savedSettings);
        } catch (e) { }
      }

      localStorage.setItem('ai-news-settings', JSON.stringify({
        ...settings,
        pushNotifications
      }));
    }
  }, [pushNotifications, settingsLoaded]);

  const fetchTopics = () => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/daily-topics`)
      .then(res => res.json())
      .then(data => {
        if (data.topics && data.topics.length > 0) {
          setDailyTopics(data.topics);

          // If still waiting, poll again
          const isWaiting = data.topics.some((t: string) => t.includes("Waiting") || t.includes("Initializing"));
          if (isWaiting) {
            setTimeout(fetchTopics, 5000);
          }
        } else {
          setTimeout(fetchTopics, 5000);
        }
      })
      .catch(err => {
        console.error("Failed to fetch daily topics:", err);
        setTimeout(fetchTopics, 10000);
      });
  };

  // Combine real articles with mock data for display
  const displayNews = articles.length > 0
    ? articles.map(a => ({
      id: a.id,
      title: a.title,
      summary: a.summary,
      category: a.category as any,
      source: a.source,
      timestamp: a.timestamp,
      expertCount: a.expert_count,
      featured: a.featured,
      hasKnowledgeGraph: !!(a as any).knowledge_graph,
      imageUrl: a.image_url
    }))
    : MOCK_NEWS;

  // Split into Hero carousel (top 3) and Grid
  const heroArticles = displayNews.slice(0, 3).map(n => ({
    id: n.id,
    title: n.title,
    summary: n.summary,
    category: n.category,
    source: n.source,
    timestamp: n.timestamp,
    featured: n.featured ? 1 : 0,
    image_url: (n as any).imageUrl
  }));
  const gridArticles = displayNews.slice(3, 8);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-12 w-12 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
      </div>
    );
  }

  return (
    <>
      <WebSiteSchema />
      <OrganizationSchema />
      <div className="space-y-16 pb-20">
        {/* HeroSection at the top */}
        {heroArticles.length > 0 && (
          <HeroSection articles={heroArticles} autoRotateInterval={8000} />
        )}

        <div className="space-y-6">
          <TrendingWidget />
          <AgentActivityWidget />
        </div>

        {/* Editorial Synthesis Showcase */}
        {(() => {
          const synthesisArticles = displayNews.filter(n => n.category === "Editorial Synthesis");
          if (synthesisArticles.length > 0) {
            return (
              <section className="relative">
                {/* Background Glow */}
                <div className="absolute inset-0 bg-gradient-to-r from-amber-500/5 via-orange-500/5 to-rose-500/5 blur-3xl" />

                <div className="relative">
                  <div className="mb-8 flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-amber-500/20 to-orange-500/20 border border-amber-500/30">
                        <Sparkles className="h-5 w-5 text-amber-400" />
                      </div>
                      <div>
                        <h2 className="heading-xl text-transparent bg-clip-text bg-gradient-to-r from-amber-200 via-orange-200 to-rose-200">
                          Editorial Synthesis
                        </h2>
                        <p className="text-xs text-amber-400/70 mt-0.5">
                          Multi-specialist innovation reports
                        </p>
                      </div>
                    </div>
                    <div className="hidden md:flex items-center space-x-2 rounded-full border border-amber-500/20 bg-amber-500/10 px-4 py-2 backdrop-blur-sm">
                      <Zap className="h-3.5 w-3.5 text-amber-400" />
                      <span className="text-xs font-medium text-amber-300">
                        8 AI Specialists
                      </span>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
                    {synthesisArticles.slice(0, 2).map((news) => (
                      <NewsCard
                        key={news.id}
                        id={news.id}
                        title={news.title}
                        summary={news.summary}
                        category={news.category}
                        source={news.source}
                        timestamp={news.timestamp}
                        expertCount={news.expertCount}
                        hasKnowledgeGraph={news.hasKnowledgeGraph}
                        imageUrl={(news as any).imageUrl}
                      />
                    ))}
                  </div>
                </div>
              </section>
            );
          }
          return null;
        })()}

        {/* Latest News Grid */}
        <section>
          <div className="mb-8 flex items-center justify-between">
            <h2 className="flex items-center heading-xl tracking-tight text-white">
              <Sparkles className="mr-2 md:mr-3 h-6 w-6 md:h-7 md:w-7 text-primary" />
              Latest Stories
            </h2>
            <button
              onClick={handleRefresh}
              disabled={isRefreshing}
              className="group touch-target btn-mobile rounded-lg border border-slate-800 bg-slate-900/50 text-sm font-medium text-slate-300 transition-all hover:border-primary/50 hover:bg-primary/10 hover:text-primary disabled:opacity-50"
            >
              <Zap className={`h-4 w-4 md:h-5 md:w-5 transition-transform group-hover:scale-110 ${isRefreshing ? 'animate-spin' : ''}`} />
              <span className="ml-2">{isRefreshing ? 'Refreshing...' : 'Refresh'}</span>
            </button>
            {lastRefreshed && (
              <span className="text-xs text-slate-500 ml-3">Updated: {lastRefreshed}</span>
            )}
          </div>

          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {gridArticles
              .filter(n => n.category !== "Editorial Synthesis")
              .map((news) => (
                <NewsCard
                  key={news.id}
                  id={news.id}
                  title={news.title}
                  summary={news.summary}
                  category={news.category}
                  source={news.source}
                  timestamp={news.timestamp}
                  expertCount={news.expertCount}
                  hasKnowledgeGraph={news.hasKnowledgeGraph}
                  imageUrl={(news as any).imageUrl}
                />
              ))}
          </div>
        </section>

        {/* Newsroom Status */}
        <section>
          {/* Daily Topics */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="flex items-center heading-lg text-white">
                <TrendingUp className="mr-2 h-5 w-5 text-primary" />
                Newsroom Agenda
              </h2>
              <span className="flex items-center text-xs text-slate-400">
                <span className="relative mr-2 flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-green-400 opacity-75"></span>
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-green-500"></span>
                </span>
                Live Updates
              </span>
            </div>

            <div className="space-y-3">
              {dailyTopics.length > 0 ? (
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  {dailyTopics.map((topic, index) => (
                    <div key={index} className="flex items-start space-x-3 rounded-lg border border-slate-800 bg-slate-950/50 p-3">
                      <div className="mt-1.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-primary animate-pulse" />
                      <span className="text-sm text-slate-300 leading-snug">{topic}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center py-8 text-slate-500">
                  <Loader2 className="mb-2 h-6 w-6 animate-spin text-slate-600" />
                  <span className="text-sm">Waiting for Editor-in-Chief to assign topics...</span>
                </div>
              )}
            </div>
          </div>
        </section>

        <NewsletterSignup />
      </div>
    </>
  );
}
