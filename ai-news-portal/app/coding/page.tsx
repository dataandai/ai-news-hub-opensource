import { Metadata } from "next";
import CodingPageClient from "./CodingPageClient";

export const metadata: Metadata = {
    title: "Coding | AI Development Tools & Programming",
    description: "AI development tools, frameworks, LLMs, and programming breakthroughs. Stay updated with the latest in AI coding from The AI News Hub.",
    keywords: ["AI coding", "LLM development", "AI frameworks", "machine learning tools", "programming AI", "developer tools"],
    openGraph: {
        title: "Coding | The AI News Hub",
        description: "AI development tools, frameworks, and programming breakthroughs",
        type: "website",
    },
};

export default function CodingPage() {
    return <CodingPageClient />;
}
