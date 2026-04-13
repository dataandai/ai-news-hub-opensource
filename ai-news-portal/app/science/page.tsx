import { Metadata } from "next";
import SciencePageClient from "./SciencePageClient";

export const metadata: Metadata = {
    title: "Science | AI Research & Scientific Discoveries",
    description: "Cutting-edge AI research, scientific breakthroughs, and discoveries. The latest in AI science from The AI News Hub.",
    keywords: ["AI research", "scientific AI", "AI breakthroughs", "machine learning research", "AI discoveries", "neural networks"],
    openGraph: {
        title: "Science | The AI News Hub",
        description: "Cutting-edge AI research, breakthroughs, and scientific discoveries",
        type: "website",
    },
};

export default function SciencePage() {
    return <SciencePageClient />;
}
