import { Metadata } from "next";
import EditorialPageClient from "./EditorialPageClient";

export const metadata: Metadata = {
    title: "Editorial | AI Thought Leadership & Analysis",
    description: "Weekly perspective pieces and thought leadership on AI trends from our Editor-in-Chief. Editorial insights from The AI News Hub.",
    keywords: ["AI editorial", "AI opinion", "AI analysis", "AI thought leadership", "AI trends", "AI perspective"],
    openGraph: {
        title: "Editorial | The AI News Hub",
        description: "Weekly perspective pieces and thought leadership on AI trends",
        type: "website",
    },
};

export default function EditorialPage() {
    return <EditorialPageClient />;
}
