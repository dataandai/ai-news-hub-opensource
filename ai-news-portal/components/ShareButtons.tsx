"use client";

import { useState } from "react";
import { Share2, Link2, Rss, Check, Facebook, Twitter, Linkedin } from "lucide-react";

interface ShareButtonsProps {
    articleId: number;
    title: string;
}

export function ShareButtons({ articleId, title }: ShareButtonsProps) {
    const [copied, setCopied] = useState(false);
    const [showMenu, setShowMenu] = useState(false);

    const articleUrl = `${typeof window !== 'undefined' ? window.location.origin : ''}/article/${articleId}`;

    const copyLink = async () => {
        try {
            await navigator.clipboard.writeText(articleUrl);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        } catch (err) {
            console.error('Failed to copy:', err);
        }
    };

    const shareLinks = {
        twitter: `https://twitter.com/intent/tweet?text=${encodeURIComponent(title)}&url=${encodeURIComponent(articleUrl)}`,
        facebook: `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(articleUrl)}`,
        linkedin: `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(articleUrl)}`
    };

    return (
        <div className="relative">
            <button
                onClick={() => setShowMenu(!showMenu)}
                className="flex items-center space-x-2 rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-sm text-slate-300 transition-colors hover:bg-slate-700 hover:text-white"
            >
                <Share2 className="h-4 w-4" />
                <span>Share</span>
            </button>

            {showMenu && (
                <div className="absolute right-0 top-12 z-50 w-64 rounded-lg border border-slate-700 bg-slate-900 p-3 shadow-xl">
                    <div className="space-y-2">
                        {/* Copy Link */}
                        <button
                            onClick={copyLink}
                            className="flex w-full items-center space-x-3 rounded-lg p-2 text-left text-slate-300 transition-colors hover:bg-slate-800"
                        >
                            {copied ? (
                                <Check className="h-5 w-5 text-green-400" />
                            ) : (
                                <Link2 className="h-5 w-5" />
                            )}
                            <span>{copied ? "Copied!" : "Copy Link"}</span>
                        </button>

                        {/* Social Shares */}
                        <a
                            href={shareLinks.twitter}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex w-full items-center space-x-3 rounded-lg p-2 text-slate-300 transition-colors hover:bg-slate-800"
                        >
                            <Twitter className="h-5 w-5" />
                            <span>Share on Twitter</span>
                        </a>

                        <a
                            href={shareLinks.facebook}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex w-full items-center space-x-3 rounded-lg p-2 text-slate-300 transition-colors hover:bg-slate-800"
                        >
                            <Facebook className="h-5 w-5" />
                            <span>Share on Facebook</span>
                        </a>

                        <a
                            href={shareLinks.linkedin}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex w-full items-center space-x-3 rounded-lg p-2 text-slate-300 transition-colors hover:bg-slate-800"
                        >
                            <Linkedin className="h-5 w-5" />
                            <span>Share on LinkedIn</span>
                        </a>

                        {/* RSS Feed */}
                        <a
                            href="/api/feed"
                            className="flex w-full items-center space-x-3 rounded-lg p-2 text-slate-300 transition-colors hover:bg-slate-800"
                        >
                            <Rss className="h-5 w-5" />
                            <span>RSS Feed</span>
                        </a>
                    </div>
                </div>
            )}
        </div>
    );
}
