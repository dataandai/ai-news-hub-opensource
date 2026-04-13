const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Article {
    id: number;
    title: string;
    summary: string;
    category: string;
    source: string;
    timestamp: string;
    expert_count: number;
    featured: boolean;
    image_url?: string;
}

export async function fetchArticles(): Promise<Article[]> {
    try {
        const response = await fetch(`${API_URL}/articles`);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error fetching articles:', error);
        return [];
    }
}

export async function fetchArticleById(id: number): Promise<Article | null> {
    try {
        const response = await fetch(`${API_URL}/articles/${id}`);

        if (!response.ok) {
            if (response.status === 404) return null;
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`Error fetching article ${id}:`, error);
        return null;
    }
}

export async function triggerScout(topic: string = "Artificial Intelligence") {
    try {
        const response = await fetch(`${API_URL}/trigger-scout`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ topic, category: 'general' }),
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error triggering scout agent:', error);
        throw error;
    }
}

export async function triggerInsight() {
    try {
        const response = await fetch(`${API_URL}/trigger-insight`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error triggering insight agent:', error);
        throw error;
    }
}

export async function triggerArxiv() {
    try {
        const response = await fetch(`${API_URL}/trigger-arxiv`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error triggering arxiv agent:', error);
        throw error;
    }
}

export async function triggerEditorial() {
    try {
        const response = await fetch(`${API_URL}/trigger-editorial`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error triggering editorial agent:', error);
        throw error;
    }
}

export interface ArchiveArticle {
    id: number;
    title: string;
    author: string;
    lead: string;
    keywords: string;
    category: string;
    timestamp: string;
}



export async function checkBackendStatus() {
    try {
        const response = await fetch(`${API_URL}/`);
        return await response.json();
    } catch (error) {
        console.error('Backend is not reachable:', error);
        return { status: 'offline', message: 'Backend unavailable' };
    }
}

export async function searchArticles(query: string, limit: number = 10): Promise<Article[]> {
    try {
        const response = await fetch(
            `${API_URL}/api/search?q=${encodeURIComponent(query)}&limit=${limit}`
        );
        if (!response.ok) {
            console.error('Search response not ok:', response.status);
            return [];
        }
        const data = await response.json();
        return Array.isArray(data.results) ? data.results : [];
    } catch (error) {
        console.error('Search failed:', error);
        return [];
    }
}