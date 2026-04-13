"use client";

import { Search, Menu, X, ChevronDown, LayoutDashboard, Code2, CalendarDays, Settings, Edit, Activity, GraduationCap, Atom, Users, Globe2, Archive, Cpu, Sparkles, FlaskConical, Newspaper, User, Moon, Sun } from "lucide-react";
import { useRouter, usePathname } from "next/navigation";
import { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { cn } from "@/lib/utils";
import { NotificationDropdown } from "./NotificationDropdown";

// Mega-menu category groups - Only Research and Geography
const categoryGroups = {
    research: {
        title: "📊 Research",
        items: [
            { name: "Coding", href: "/coding", icon: Code2 },
            { name: "Medical Science", href: "/medical", icon: Activity },
            { name: "Chemistry", href: "/chemistry", icon: FlaskConical },
            { name: "Social Science", href: "/social-science", icon: Users },
            { name: "General Science", href: "/science", icon: GraduationCap },
            { name: "Editorial", href: "/editorial", icon: Edit },
        ]
    },
    geography: {
        title: "🌍 Geography",
        items: [
            { name: "North America", href: "/north-america", icon: Globe2 },
            { name: "China AI", href: "/china-ai", icon: Globe2 },
            { name: "Research Nexus", href: "/research-nexus", icon: Globe2 },
        ]
    }
};

// Secondary nav items
const secondaryNavItems = [
    { name: "Archive", href: "/archive", icon: Archive },
    { name: "Calendar", href: "/calendar", icon: CalendarDays },
];

export function TopBar() {
    const router = useRouter();
    const pathname = usePathname();
    const [query, setQuery] = useState("");
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
    const [isCategoriesOpen, setIsCategoriesOpen] = useState(false);
    const [isDarkMode, setIsDarkMode] = useState(true);
    const categoriesRef = useRef<HTMLDivElement>(null);

    // Load and apply theme from localStorage
    useEffect(() => {
        const savedTheme = localStorage.getItem('ai-news-theme');
        const prefersDark = savedTheme === 'dark' || (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches);
        setIsDarkMode(prefersDark);
        if (prefersDark) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    }, []);

    // Toggle theme function
    const toggleTheme = () => {
        const newMode = !isDarkMode;
        setIsDarkMode(newMode);
        localStorage.setItem('ai-news-theme', newMode ? 'dark' : 'light');
        if (newMode) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    };

    // Handle "/" keyboard shortcut for search focus
    useEffect(() => {
        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.key === "/" && !["INPUT", "TEXTAREA"].includes((e.target as HTMLElement).tagName)) {
                e.preventDefault();
                document.getElementById("search-input")?.focus();
            }
        };
        window.addEventListener("keydown", handleKeyDown);
        return () => window.removeEventListener("keydown", handleKeyDown);
    }, []);

    // Close mega-menu when clicking outside
    useEffect(() => {
        const handleClickOutside = (e: MouseEvent) => {
            if (categoriesRef.current && !categoriesRef.current.contains(e.target as Node)) {
                setIsCategoriesOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    const handleSearch = (e: React.KeyboardEvent<HTMLInputElement>) => {
        if (e.key === "Enter" && query.trim()) {
            router.push(`/search?q=${encodeURIComponent(query)}`);
            setIsMobileMenuOpen(false);
        }
    };

    return (
        <>
            <header className="fixed top-0 left-0 right-0 z-50 border-b border-slate-800 bg-slate-900/98 backdrop-blur-xl">
                {/* Main Top Bar */}
                <div className="flex h-16 items-center justify-between px-4 md:px-6">
                    {/* Left: Logo + Mobile Menu Button */}
                    <div className="flex items-center space-x-2 lg:space-x-4">
                        <button
                            className="lg:hidden text-slate-400 hover:text-white transition-colors"
                            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                            aria-label="Toggle menu"
                        >
                            {isMobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
                        </button>

                        <Link href="/" className="flex items-center space-x-2">
                            <Cpu className="h-7 w-7 text-primary animate-pulse" />
                            <span className="hidden sm:inline text-xl font-bold tracking-tight text-white">
                                The AI <span className="text-primary">News Hub</span>
                            </span>
                        </Link>

                        {/* Mobile Visible Login */}
                        <Link href="/login" className="lg:hidden p-3 min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:text-white transition-colors" aria-label="Login">
                            <User className="h-5 w-5" />
                        </Link>
                    </div>

                    {/* Center: Desktop Navigation with Categories Mega-Menu */}
                    <nav className="hidden lg:flex items-center space-x-1">
                        {/* Home */}
                        <Link
                            href="/"
                            className={cn(
                                "flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-all",
                                pathname === "/"
                                    ? "bg-primary/10 text-primary"
                                    : "text-slate-400 hover:bg-slate-800/50 hover:text-white"
                            )}
                        >
                            <LayoutDashboard className="h-4 w-4" />
                            <span>Home</span>
                        </Link>

                        {/* About Us */}
                        <Link
                            href="/about"
                            className={cn(
                                "flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-all",
                                pathname === "/about"
                                    ? "bg-primary/10 text-primary"
                                    : "text-slate-400 hover:bg-slate-800/50 hover:text-white"
                            )}
                        >
                            <Newspaper className="h-4 w-4" />
                            <span>About</span>
                        </Link>

                        {/* Categories Mega-Menu Trigger */}
                        <div ref={categoriesRef} className="relative">
                            <button
                                onClick={() => setIsCategoriesOpen(!isCategoriesOpen)}
                                onMouseEnter={() => setIsCategoriesOpen(true)}
                                aria-label="Open categories menu"
                                aria-expanded={isCategoriesOpen}
                                className={cn(
                                    "flex items-center space-x-2 px-3 py-2 min-h-[44px] rounded-lg text-sm font-medium transition-all",
                                    isCategoriesOpen
                                        ? "bg-primary/10 text-primary"
                                        : "text-slate-400 hover:bg-slate-800/50 hover:text-white"
                                )}
                            >
                                <span>Categories</span>
                                <ChevronDown className={cn("h-4 w-4 transition-transform", isCategoriesOpen && "rotate-180")} />
                            </button>

                            {/* Mega-Menu Dropdown */}
                            {isCategoriesOpen && (
                                <div
                                    className="absolute top-full left-0 mt-2 w-[500px] rounded-xl border border-slate-700 bg-slate-950 shadow-2xl shadow-black/70 p-6"
                                    onMouseLeave={() => setIsCategoriesOpen(false)}
                                >
                                    <div className="grid grid-cols-2 gap-6">
                                        {/* Research Column */}
                                        <div>
                                            <h3 className="text-sm font-bold text-slate-300 mb-3">
                                                {categoryGroups.research.title}
                                            </h3>
                                            <div className="space-y-1">
                                                {categoryGroups.research.items.map((item) => (
                                                    <Link
                                                        key={item.name}
                                                        href={item.href}
                                                        onClick={() => setIsCategoriesOpen(false)}
                                                        className="flex items-center space-x-2 px-2 py-2 rounded-lg text-sm text-slate-400 hover:bg-slate-800 hover:text-white transition-all"
                                                    >
                                                        <item.icon className="h-4 w-4" />
                                                        <span>{item.name}</span>
                                                    </Link>
                                                ))}
                                            </div>
                                        </div>

                                        {/* Geography Column */}
                                        <div>
                                            <h3 className="text-sm font-bold text-slate-300 mb-3">
                                                {categoryGroups.geography.title}
                                            </h3>
                                            <div className="space-y-1">
                                                {categoryGroups.geography.items.map((item) => (
                                                    <Link
                                                        key={item.name}
                                                        href={item.href}
                                                        onClick={() => setIsCategoriesOpen(false)}
                                                        className="flex items-center space-x-2 px-2 py-2 rounded-lg text-sm text-slate-400 hover:bg-slate-800 hover:text-white transition-all"
                                                    >
                                                        <item.icon className="h-4 w-4" />
                                                        <span>{item.name}</span>
                                                    </Link>
                                                ))}
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Secondary Nav Items (Archive, Calendar) */}
                        {secondaryNavItems.map((item) => (
                            <Link
                                key={item.name}
                                href={item.href}
                                className={cn(
                                    "flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-all",
                                    pathname === item.href
                                        ? "bg-primary/10 text-primary"
                                        : "text-slate-400 hover:bg-slate-800/50 hover:text-white"
                                )}
                            >
                                <item.icon className="h-4 w-4" />
                                <span>{item.name}</span>
                            </Link>
                        ))}
                    </nav>

                    {/* Right: Search + Actions */}
                    <div className="flex items-center space-x-2 md:space-x-4">
                        {/* Search - More Prominent */}
                        <div className="relative w-40 sm:w-56 md:w-72">
                            <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
                                <Search className="h-4 w-4 text-slate-500" />
                            </div>
                            <input
                                id="search-input"
                                type="text"
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                                onKeyDown={handleSearch}
                                className="block w-full rounded-full border border-slate-700 bg-slate-800/50 py-2 pl-10 pr-12 text-sm text-white placeholder-slate-400 focus:border-primary focus:ring-2 focus:ring-primary/50 focus:outline-none transition-all"
                                placeholder="Search AI news..."
                            />
                            <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-slate-500 hidden sm:inline bg-slate-700/50 px-1.5 py-0.5 rounded">
                                /
                            </span>
                        </div>

                        {/* Desktop Actions */}
                        <div className="hidden md:flex items-center space-x-2">
                            <Link
                                href="/pricing"
                                className="flex items-center space-x-1.5 px-4 py-2 rounded-full bg-gradient-to-r from-purple-500 to-pink-500 text-white text-sm font-medium hover:from-purple-600 hover:to-pink-600 transition-all shadow-lg hover:shadow-purple-500/30"
                            >
                                <Sparkles className="h-4 w-4" />
                                <span>Subscribe</span>
                            </Link>

                            {/* Theme Toggle */}
                            <button
                                onClick={toggleTheme}
                                className="rounded-full p-3 min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:bg-slate-800 hover:text-white transition-colors"
                                aria-label={isDarkMode ? "Switch to light mode" : "Switch to dark mode"}
                                title={isDarkMode ? "Light mode" : "Dark mode"}
                            >
                                {isDarkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
                            </button>

                            <NotificationDropdown />
                            <Link href="/login" className="rounded-full p-3 min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:bg-slate-800 hover:text-white transition-colors" aria-label="Login or account">
                                <User className="h-5 w-5" />
                            </Link>
                        </div>
                    </div>
                </div>
            </header>

            {/* Mobile Menu Overlay */}
            {isMobileMenuOpen && (
                <div className="fixed inset-0 z-40 mt-16 bg-slate-950/98 backdrop-blur-xl lg:hidden overflow-y-auto">
                    <nav className="flex flex-col p-4 space-y-6 pb-24">
                        {/* Quick Links */}
                        <div>
                            <Link
                                href="/"
                                onClick={() => setIsMobileMenuOpen(false)}
                                className="flex items-center space-x-4 rounded-xl p-4 text-slate-300 hover:bg-slate-800 transition-all border border-transparent hover:border-slate-700"
                            >
                                <LayoutDashboard className="h-6 w-6 text-slate-400" />
                                <span className="text-lg font-semibold">Home</span>
                            </Link>
                        </div>

                        {/* Highlighted Links - About Us & Subscribe */}
                        <div className="space-y-2">
                            <Link
                                href="/about"
                                onClick={() => setIsMobileMenuOpen(false)}
                                className="flex items-center space-x-4 rounded-xl p-4 bg-gradient-to-r from-cyan-500/10 to-blue-500/10 text-cyan-400 hover:from-cyan-500/20 hover:to-blue-500/20 transition-all border border-cyan-500/30"
                            >
                                <Newspaper className="h-6 w-6" />
                                <span className="text-lg font-semibold">About Us</span>
                            </Link>
                            <Link
                                href="/pricing"
                                onClick={() => setIsMobileMenuOpen(false)}
                                className="flex items-center space-x-4 rounded-xl p-4 bg-gradient-to-r from-purple-500/20 to-pink-500/20 text-purple-400 hover:from-purple-500/30 hover:to-pink-500/30 transition-all border border-purple-500/30"
                            >
                                <Sparkles className="h-6 w-6" />
                                <span className="text-lg font-semibold">Subscribe</span>
                                <span className="ml-auto text-xs bg-purple-500/30 px-2 py-0.5 rounded-full text-purple-300">PRO</span>
                            </Link>

                            {/* Mobile Theme Toggle */}
                            <button
                                onClick={toggleTheme}
                                className="flex items-center space-x-4 rounded-xl p-4 bg-slate-800/50 text-slate-300 hover:bg-slate-800 transition-all border border-slate-700"
                            >
                                {isDarkMode ? <Sun className="h-6 w-6 text-yellow-400" /> : <Moon className="h-6 w-6 text-blue-400" />}
                                <span className="text-lg font-semibold">{isDarkMode ? "Light Mode" : "Dark Mode"}</span>
                            </button>
                        </div>

                        {/* Research Category */}
                        <div>
                            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 px-4">
                                {categoryGroups.research.title}
                            </h3>
                            {categoryGroups.research.items.map((item) => (
                                <Link
                                    key={item.name}
                                    href={item.href}
                                    onClick={() => setIsMobileMenuOpen(false)}
                                    className="flex items-center space-x-4 rounded-xl p-4 text-slate-300 hover:bg-slate-800 transition-all"
                                >
                                    <item.icon className="h-5 w-5 text-slate-400" />
                                    <span className="font-medium">{item.name}</span>
                                </Link>
                            ))}
                        </div>

                        {/* Login Link for Mobile */}
                        <div>
                            <Link
                                href="/login"
                                onClick={() => setIsMobileMenuOpen(false)}
                                className="flex items-center space-x-4 rounded-xl p-4 text-slate-300 hover:bg-primary/10 hover:text-primary transition-all border border-transparent hover:border-primary/30"
                            >
                                <User className="h-5 w-5 text-primary" />
                                <span className="font-medium">Login / Sign Up</span>
                            </Link>
                        </div>

                        {/* Geography Category */}
                        <div>
                            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 px-4">
                                {categoryGroups.geography.title}
                            </h3>
                            {categoryGroups.geography.items.map((item) => (
                                <Link
                                    key={item.name}
                                    href={item.href}
                                    onClick={() => setIsMobileMenuOpen(false)}
                                    className="flex items-center space-x-4 rounded-xl p-4 text-slate-300 hover:bg-slate-800 transition-all"
                                >
                                    <item.icon className="h-5 w-5 text-slate-400" />
                                    <span className="font-medium">{item.name}</span>
                                </Link>
                            ))}
                        </div>

                        {/* Secondary Items */}
                        <div className="border-t border-slate-800 pt-4">
                            {secondaryNavItems.map((item) => (
                                <Link
                                    key={item.name}
                                    href={item.href}
                                    onClick={() => setIsMobileMenuOpen(false)}
                                    className="flex items-center space-x-4 rounded-xl p-4 text-slate-300 hover:bg-slate-800 transition-all"
                                >
                                    <item.icon className="h-5 w-5 text-slate-400" />
                                    <span className="font-medium">{item.name}</span>
                                </Link>
                            ))}
                        </div>
                    </nav>
                </div>
            )
            }
        </>
    );
}
