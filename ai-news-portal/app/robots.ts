import { MetadataRoute } from 'next';

export default function robots(): MetadataRoute.Robots {
    return {
        rules: {
            userAgent: '*',
            allow: '/',
            disallow: ['/mgmt-a5e69139754f5ef38c7598ca2ffd4069/', '/dashboard/', '/api/'],
        },
        sitemap: 'https://theainewshub.com/sitemap.xml',
    };
}
