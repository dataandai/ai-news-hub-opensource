import { MetadataRoute } from 'next';

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com';

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
    // Static pages
    const staticPages = [
        '',
        '/archive',
        '/calendar',
        '/pricing',
        '/about',
        '/business',
        '/science',
        '/coding',
        '/medical',
        '/chemistry',
        '/editorial',
        '/social-science',
    ].map((route) => ({
        url: `${SITE_URL}${route}`,
        lastModified: new Date(),
        changeFrequency: (route === '' ? 'hourly' : 'daily') as 'hourly' | 'daily',
        priority: route === '' ? 1.0 : 0.8,
    }));

    // Fetch articles from backend for dynamic pages
    let articlePages: MetadataRoute.Sitemap = [];
    try {
        const response = await fetch(`${SITE_URL}/api/articles?limit=100`, {
            next: { revalidate: 3600 } // Revalidate every hour
        });

        if (response.ok) {
            const articles = await response.json();
            articlePages = articles.map((article: { id: number; updated_at?: string }) => ({
                url: `${SITE_URL}/articles/${article.id}`,
                lastModified: article.updated_at ? new Date(article.updated_at) : new Date(),
                changeFrequency: 'weekly' as const,
                priority: 0.6,
            }));
        }
    } catch (error) {
        console.error('Failed to fetch articles for sitemap:', error);
    }

    return [...staticPages, ...articlePages];
}
