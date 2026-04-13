import { Article } from "./api";

// Use internal docker network URL for server-side fetching
const API_URL = "http://ai-news-backend:8000";

export async function fetchArticleByIdServer(id: number): Promise<Article | null> {
    try {
        // Prevent caching for real-time news
        const response = await fetch(`${API_URL}/articles/${id}`, {
            cache: 'no-store'
        });

        if (!response.ok) {
            console.error(`Error fetching article ${id}: ${response.statusText}`);
            return null;
        }

        return await response.json();
    } catch (error) {
        console.error("Error fetching article (server):", error);
        return null;
    }
}
