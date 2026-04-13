/**
 * Extract keywords from article content using simple heuristics
 */
export function extractKeywords(title: string, content: string, category: string): string[] {
    const keywords: string[] = [];

    // Add category as keyword
    keywords.push(category.toLowerCase());

    // Common AI/tech terms to prioritize
    const techTerms = [
        'ai', 'artificial intelligence', 'machine learning', 'deep learning',
        'neural network', 'llm', 'gpt', 'transformer', 'model',
        'openai', 'google', 'anthropic', 'meta', 'microsoft',
        'research', 'paper', 'arxiv', 'conference', 'breakthrough',
        'algorithm', 'data', 'training', 'inference', 'deployment'
    ];

    // Extract tech terms from content
    const contentLower = (title + ' ' + content).toLowerCase();
    techTerms.forEach(term => {
        if (contentLower.includes(term) && !keywords.includes(term)) {
            keywords.push(term);
        }
    });

    // Extract capitalized words (proper nouns, acronyms)
    const words = (title + ' ' + content).split(/\s+/);
    const properNouns = words
        .filter(word => /^[A-Z][A-Za-z]+$/.test(word) && word.length > 2)
        .map(word => word.toLowerCase())
        .filter((word, index, self) => self.indexOf(word) === index) // unique
        .slice(0, 5); // limit to 5

    keywords.push(...properNouns);

    // Return unique keywords (max 15)
    return Array.from(new Set(keywords)).slice(0, 15);
}

/**
 * Generate JSON-LD structured data for article
 */
export function generateArticleSchema(article: {
    id: number;
    title: string;
    summary: string;
    category: string;
    timestamp: string;
    source: string;
}) {
    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

    return {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": article.title,
        "description": article.summary.substring(0, 200),
        "articleSection": article.category,
        "author": {
            "@type": "Organization",
            "name": article.source,
            "url": `${baseUrl}/about`
        },
        "publisher": {
            "@type": "Organization",
            "name": "The AI News Hub",
            "logo": {
                "@type": "ImageObject",
                "url": `${baseUrl}/logo.png`
            }
        },
        "datePublished": article.timestamp,
        "dateModified": article.timestamp,
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": `${baseUrl}/articles/${article.id}`
        }
    };
}

/**
 * Generate WebSite schema for homepage
 */
export function generateWebsiteSchema() {
    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

    return {
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        name: 'The AI News Hub',
        url: baseUrl,
        description: 'Real-time AI news, research, and market insights curated by autonomous agents.',
        potentialAction: {
            '@type': 'SearchAction',
            target: {
                '@type': 'EntryPoint',
                urlTemplate: `${baseUrl}/search?q={search_term_string}`,
            },
            'query-input': 'required name=search_term_string',
        },
    };
}

/**
 * Generate Breadcrumb schema for navigation
 */
export function generateBreadcrumbSchema(items: { name: string; url: string }[]) {
    return {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        itemListElement: items.map((item, index) => ({
            '@type': 'ListItem',
            position: index + 1,
            name: item.name,
            item: item.url,
        })),
    };
}

/**
 * Generate reading time estimate
 */
export function estimateReadingTime(text: string): string {
    const wordsPerMinute = 200;
    const wordCount = text.split(/\s+/).length;
    const minutes = Math.ceil(wordCount / wordsPerMinute);

    if (minutes === 1) return '1 min read';
    return `${minutes} min read`;
}

/**
 * Generate comprehensive meta tags for a page
 */
export interface SEOMetadata {
    title: string;
    description: string;
    keywords?: string[];
    author?: string;
    publishedTime?: string;
    modifiedTime?: string;
    category?: string;
    image?: string;
    url?: string;
}

export function generateMetaTags(meta: SEOMetadata) {
    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

    const title = `${meta.title} | The AI News Hub`;
    const description = meta.description?.slice(0, 160) || 'Stay ahead with The AI News Hub - Your premium source for AI news, insights, and research.';
    const keywords = meta.keywords?.join(', ') || 'AI news, artificial intelligence, machine learning, tech news';
    const image = meta.image || `${baseUrl}/og-image.png`;
    const url = meta.url || baseUrl;

    return {
        title,
        description,
        keywords,
        authors: meta.author ? [{ name: meta.author }] : [{ name: 'The AI News Hub Team' }],
        openGraph: {
            title,
            description,
            url,
            siteName: 'The AI News Hub',
            images: [
                {
                    url: image,
                    width: 1200,
                    height: 630,
                    alt: meta.title,
                },
            ],
            locale: 'en_US',
            type: meta.publishedTime ? 'article' : 'website',
            ...(meta.publishedTime && {
                article: {
                    publishedTime: meta.publishedTime,
                    modifiedTime: meta.modifiedTime,
                    section: meta.category,
                    tags: meta.keywords,
                },
            }),
        },
        twitter: {
            card: 'summary_large_image',
            title,
            description,
            images: [image],
            creator: '@theainewshub',
        },
        robots: {
            index: true,
            follow: true,
            googleBot: {
                index: true,
                follow: true,
                'max-video-preview': -1,
                'max-image-preview': 'large',
                'max-snippet': -1,
            },
        },
        alternates: {
            canonical: url,
        },
    };
}
