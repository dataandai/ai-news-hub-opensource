import { Metadata } from "next";
import { fetchArticleByIdServer } from "@/lib/server-api";
import ArticleClient from "./ArticleClient";
import { cleanArticleData } from "@/lib/utils";
import { extractKeywords, generateArticleSchema } from "@/lib/seo";

interface Props {
    params: { id: string };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
    const article = await fetchArticleByIdServer(Number(params.id));

    if (!article) {
        return {
            title: "Article Not Found | The AI News Hub",
        };
    }

    const cleaned = cleanArticleData(article);
    const keywords = extractKeywords(cleaned.title, cleaned.summary, cleaned.category);

    return {
        title: `${cleaned.title} | The AI News Hub`,
        description: cleaned.summary.substring(0, 160) + "...",
        keywords: keywords.join(", "),
        alternates: {
            canonical: `https://theainewshub.com/articles/${params.id}`,
        },
        openGraph: {
            title: cleaned.title,
            description: cleaned.summary.substring(0, 160) + "...",
            type: "article",
            authors: [cleaned.source],
            publishedTime: cleaned.timestamp || undefined,
            url: `https://theainewshub.com/articles/${params.id}`,
        },
        twitter: {
            card: "summary_large_image",
            title: cleaned.title,
            description: cleaned.summary.substring(0, 160) + "...",
        }
    };
}

export default async function Page({ params }: Props) {
    const article = await fetchArticleByIdServer(Number(params.id));
    const cleanedArticle = article ? cleanArticleData(article) : null;

    // Generate JSON-LD structured data
    const schema = cleanedArticle ? generateArticleSchema(cleanedArticle) : null;

    return (
        <>
            {schema && (
                <script
                    type="application/ld+json"
                    dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }}
                />
            )}
            <ArticleClient initialArticle={cleanedArticle} />
        </>
    );
}
