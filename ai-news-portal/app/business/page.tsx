import { Metadata } from "next";
import BusinessPageClient from "./BusinessPageClient";

export const metadata: Metadata = {
    title: "Business | AI Market Intelligence",
    description: "AI market trends, investments, valuations, and strategic industry analysis. Stay ahead with real-time business intelligence from The AI News Hub.",
    keywords: ["AI business", "AI investments", "AI market", "tech stocks", "AI valuations", "enterprise AI"],
    openGraph: {
        title: "Business | The AI News Hub",
        description: "AI market trends, investments, and industry analysis",
        type: "website",
    },
};

export default function BusinessPage() {
    return <BusinessPageClient />;
}
