/**
 * Converts an ISO timestamp to a human-readable relative time
 * Examples: "Just now", "5 min ago", "2h ago", "3d ago", "Dec 5, 2024"
 */
export function relativeTime(timestamp: string | Date): { text: string; isNew: boolean } {
    const now = Date.now();
    const date = new Date(timestamp);
    const diff = now - date.getTime();

    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);

    // Less than 1 minute = "Just now" with pulse animation
    if (minutes < 1) {
        return { text: "Just now", isNew: true };
    }

    // Less than 1 hour = "X min ago"
    if (minutes < 60) {
        return { text: `${minutes} min ago`, isNew: minutes < 5 };
    }

    // Less than 24 hours = "Xh ago"
    if (hours < 24) {
        return { text: `${hours}h ago`, isNew: false };
    }

    // Less than 7 days = "Xd ago"
    if (days < 7) {
        return { text: `${days}d ago`, isNew: false };
    }

    // Older than 7 days = formatted date "Dec 5, 2024"
    return {
        text: date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        }),
        isNew: false
    };
}

/**
 * Get the exact timestamp for tooltip display
 */
export function exactTime(timestamp: string | Date): string {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}
