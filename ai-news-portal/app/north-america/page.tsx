import { Metadata } from "next";
import NorthAmericaPageClient from "./NorthAmericaPageClient";

export const metadata: Metadata = {
    title: "North America Research | AI Developments from US & Canada",
    description: "Cutting-edge AI research and developments from North American universities, labs, and tech companies. The latest from The AI News Hub.",
    keywords: ["North America AI", "US AI research", "Canadian AI", "AI labs", "university AI research", "tech developments"],
    openGraph: {
        title: "North America Research | The AI News Hub",
        description: "Cutting-edge AI research from North American universities and labs",
        type: "website",
    },
};

export default function NorthAmericaPage() {
    return <NorthAmericaPageClient />;
}
