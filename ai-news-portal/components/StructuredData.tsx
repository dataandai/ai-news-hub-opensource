import React from 'react';

interface NewsArticleSchemaProps {
    article: {
        id: number;
        title: string;
        summary: string;
        source: string;
        timestamp: string;
        category: string;
        image_url?: string;
    };
}

export function NewsArticleSchema({ article }: NewsArticleSchemaProps) {
    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

    const schema = {
        '@context': 'https://schema.org',
        '@type': 'NewsArticle',
        headline: article.title,
        description: article.summary,
        image: article.image_url || `${baseUrl}/og-image.png`,
        datePublished: article.timestamp,
        dateModified: article.timestamp,
        author: {
            '@type': 'Organization',
            name: article.source,
        },
        publisher: {
            '@type': 'Organization',
            name: 'The AI News Hub',
            logo: {
                '@type': 'ImageObject',
                url: `${baseUrl}/logo.png`,
            },
        },
        mainEntityOfPage: {
            '@type': 'WebPage',
            '@id': `${baseUrl}/article/${article.id}`,
        },
    };

    return (
        <script
            type="application/ld+json"
            dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }}
        />
    );
}

interface OrganizationSchemaProps {
    name?: string;
}

export function OrganizationSchema({ name = 'The AI News Hub' }: OrganizationSchemaProps) {
    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

    const schema = {
        '@context': 'https://schema.org',
        '@type': 'Organization',
        name: name,
        url: baseUrl,
        logo: `${baseUrl}/logo.png`,
        description: 'Real-time AI news, research, and market insights curated by autonomous agents.',
        sameAs: [
            // Add social media links when available
        ],
    };

    return (
        <script
            type="application/ld+json"
            dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }}
        />
    );
}

export function WebSiteSchema() {
    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

    const schema = {
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        name: 'The AI News Hub',
        url: baseUrl,
        description: 'Professional AI intelligence platform',
        potentialAction: {
            '@type': 'SearchAction',
            target: {
                '@type': 'EntryPoint',
                urlTemplate: `${baseUrl}/search?q={search_term_string}`,
            },
            'query-input': 'required name=search_term_string',
        },
    };

    return (
        <script
            type="application/ld+json"
            dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }}
        />
    );
}
