"use client";

import Script from 'next/script';
import { usePathname, useSearchParams } from 'next/navigation';
import { useEffect } from 'react';

export function Analytics() {
    const pathname = usePathname();
    const searchParams = useSearchParams();

    useEffect(() => {
        // Track page views
        if (typeof window !== 'undefined' && (window as any).plausible) {
            (window as any).plausible('pageview');
        }
    }, [pathname, searchParams]);

    return (
        <>
            {/* Plausible Analytics */}
            <Script
                defer
                data-domain="theainewshub.com"
                src="https://plausible.io/js/script.js"
            />
        </>
    );
}

// Custom event tracking helper
export function trackEvent(eventName: string, props?: Record<string, any>) {
    if (typeof window !== 'undefined' && (window as any).plausible) {
        (window as any).plausible(eventName, { props });
    }
}
