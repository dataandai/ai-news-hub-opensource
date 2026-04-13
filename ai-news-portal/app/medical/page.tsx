import { Metadata } from "next";
import MedicalPageClient from "./MedicalPageClient";

export const metadata: Metadata = {
    title: "Medical AI | Healthcare Technology & Research",
    description: "Latest research in medical AI, healthcare technology, diagnostics, and biomedical breakthroughs. Medical AI news from The AI News Hub.",
    keywords: ["medical AI", "healthcare AI", "AI diagnostics", "biomedical AI", "health technology", "AI in medicine"],
    openGraph: {
        title: "Medical AI | The AI News Hub",
        description: "Latest research in medical AI, healthcare technology, and biomedical breakthroughs",
        type: "website",
    },
};

export default function MedicalPage() {
    return <MedicalPageClient />;
}
