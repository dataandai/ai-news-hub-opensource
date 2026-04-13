import { Metadata } from "next";
import ChinaPageClient from "./ChinaPageClient";

export const metadata: Metadata = {
    title: "China AI | Chinese AI Research & Technology",
    description: "Deep dives into the Chinese artificial intelligence ecosystem, research, and regulations. The latest on China's AI developments from The AI News Hub.",
    keywords: ["China AI", "Chinese artificial intelligence", "AI regulations China", "Chinese tech", "AI research China"],
    openGraph: {
        title: "China AI | The AI News Hub",
        description: "Deep dives into the Chinese AI ecosystem, research, and regulations",
        type: "website",
    },
};

export default function ChinaAIPage() {
    return <ChinaPageClient />;
}
