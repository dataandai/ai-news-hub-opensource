// PRODUCTION API URL - hardcoded for reliability
const API_URL = 'https://theainewshub.com';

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
    knowledge_graph?: string | null;
}

export interface User {
    id: number;
    email: string;
    is_active: boolean;
    is_superuser: boolean;
    role?: string;
    tier?: string;
    display_name?: string;
    articles_read_today?: number;
    articles_read_month?: number;
    saved_articles_count?: number;
    streak_days?: number;
}

export async function fetchUser(): Promise<User> {
    const token = localStorage.getItem("access_token");
    const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

    if (!token) throw new Error("No token found");

    const response = await fetch(`${API_URL}/api/dashboard/me`, {
        headers: {
            "Authorization": `Bearer ${token}`
        }
    });

    if (!response.ok) {
        throw new Error(`Failed to fetch user: ${response.status}`);
    }

    return await response.json();
}

export function logoutUser() {
    localStorage.removeItem("access_token");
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

export async function searchArticles(query: string, limit: number = 10) {
    try {
        const response = await fetch(
            `${API_URL}/api/search?q=${encodeURIComponent(query)}&limit=${limit}`
        );
        const data = await response.json();
        return data.results || [];
    } catch (error) {
        console.error('Search failed:', error);
        return [];
    }
}