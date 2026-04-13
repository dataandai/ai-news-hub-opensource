import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

export function cleanArticleData(article: any) {
    let title = article.title;
    let summary = article.summary;
    let category = article.category;
    let tldrPoints: string[] = [];

    // Check if summary is raw JSON
    if (summary && (summary.trim().startsWith("```json") || summary.trim().startsWith("{"))) {
        try {
            let jsonStr = summary.replace(/```json\s*|\s*```/g, "");
            // Remove trailing commas which are common in LLM output but invalid in JSON
            jsonStr = jsonStr.replace(/,\s*([\]}])/g, '$1');

            const data = JSON.parse(jsonStr);
            title = data.Title || title;
            summary = data.Summary || summary;
            category = data.Category || category;
            if (data["TL;DR"] && Array.isArray(data["TL;DR"])) {
                tldrPoints = data["TL;DR"];
            }
        } catch (e) {
            console.error("Failed to parse JSON summary", e);
            // Fallback: try to extract fields with regex if JSON parse fails
            const titleMatch = summary.match(/"Title":\s*"([^"]+)"/);
            if (titleMatch) title = titleMatch[1];

            const summaryMatch = summary.match(/"Summary":\s*"([^"]+)"/);
            if (summaryMatch) summary = summaryMatch[1];

            // If we still have raw JSON as summary, try to clean it up manually
            if (summary.trim().startsWith("{") || summary.trim().startsWith("```json")) {
                // Last resort: just strip the JSON wrapper and show the content if possible, 
                // or show a generic message. But better to leave it as is so we can debug, 
                // OR show the raw text but formatted? 
                // Let's try to extract the Summary field value more aggressively
            }
        }
    } else if (summary) {
        // Normal text content
        if (summary.includes("Key Points:")) {
            const parts = summary.split("Key Points:");
            summary = parts[0].trim();
            tldrPoints = parts[1].split("\n").filter((l: string) => l.trim().startsWith("-")).map((l: string) => l.trim().substring(2));
        } else {
            // If no explicit key points, maybe take the first sentence as TLDR or just leave empty
            // For now, let's just keep tldr empty if not found, or use the summary itself if short
        }
    }

    return { ...article, title, summary, category, tldrPoints };
}
