import { Metadata } from "next";
import SocialSciencePageClient from "./SocialSciencePageClient";

export const metadata: Metadata = {
    title: "Social Science | AI Impact on Society",
    description: "AI's impact on society and human behavior through psychology and sociology research. Social science AI news from The AI News Hub.",
    keywords: ["AI sociology", "AI psychology", "AI ethics", "AI society", "human behavior AI", "social impact AI"],
    openGraph: {
        title: "Social Science | The AI News Hub",
        description: "AI's impact on society and human behavior through psychology and sociology",
        type: "website",
    },
};

export default function SocialSciencePage() {
    return <SocialSciencePageClient />;
}
