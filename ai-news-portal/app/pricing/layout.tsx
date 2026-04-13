import type { Metadata } from "next";

export const metadata: Metadata = {
    title: "Pricing - Subscribe to The AI News Hub",
    description: "Choose from Free, Custom Builder, or Grand Master AI news subscriptions. Get personalized newsletters, Knowledge Graphs, and custom AI research.",
    keywords: "AI subscription, premium AI news, newsletter pricing, AI insights, personalized AI news",
    alternates: {
        canonical: "https://theainewshub.com/pricing",
    },
    openGraph: {
        title: "Pricing - Subscribe to The AI News Hub",
        description: "Choose your AI news subscription tier. Free newsletters, Custom categories, or Premium Grand Master access.",
        url: "https://theainewshub.com/pricing",
        type: "website",
    },
    twitter: {
        card: "summary_large_image",
        title: "Subscribe to The AI News Hub",
        description: "AI news subscriptions from €0 to €9.99/month. Get personalized insights.",
    },
};

export default function PricingLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return children;
}
