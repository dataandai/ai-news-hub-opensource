import type { Metadata } from 'next';

export const metadata: Metadata = {
    title: 'Newsletter - The AI News Hub',
    description: 'Subscribe to our weekly AI newsletters. Choose from AI Tech News, General AI News, and AI & Human Relations topics.',
    openGraph: {
        title: 'Newsletter - The AI News Hub',
        description: 'Subscribe to our weekly AI newsletters',
        type: 'website',
    },
};

export default function NewsletterLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return children;
}
