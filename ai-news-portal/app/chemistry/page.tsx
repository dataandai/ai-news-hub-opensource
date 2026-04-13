import { Metadata } from "next";
import ChemistryPageClient from "./ChemistryPageClient";

export const metadata: Metadata = {
    title: "Chemistry AI | Materials Science & Drug Discovery",
    description: "AI in chemistry, materials science, molecular design, and drug discovery. Chemistry AI news from The AI News Hub.",
    keywords: ["chemistry AI", "drug discovery AI", "materials science", "molecular AI", "computational chemistry", "AI pharmaceuticals"],
    openGraph: {
        title: "Chemistry AI | The AI News Hub",
        description: "AI in chemistry, materials science, and drug discovery",
        type: "website",
    },
};

export default function ChemistryPage() {
    return <ChemistryPageClient />;
}
