"use client";

import Link from "next/link";
import { ChevronRight, Home } from "lucide-react";
import { usePathname } from "next/navigation";

interface BreadcrumbItem {
    label: string;
    href: string;
}

interface BreadcrumbsProps {
    items?: BreadcrumbItem[];
}

export function Breadcrumbs({ items = [] }: BreadcrumbsProps) {
    const pathname = usePathname();

    // If no items provided, try to generate from pathname
    const breadcrumbs = items.length > 0 ? items : generateBreadcrumbs(pathname);

    // Schema.org JSON-LD
    const jsonLd = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": breadcrumbs.map((item, index) => ({
            "@type": "ListItem",
            "position": index + 1,
            "name": item.label,
            "item": `${process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com'}${item.href}`
        }))
    };

    if (breadcrumbs.length === 0) return null;

    return (
        <nav aria-label="Breadcrumb" className="mb-4">
            <script
                type="application/ld+json"
                dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
            />
            <ol className="flex items-center space-x-2 text-sm text-slate-400">
                <li>
                    <Link href="/" className="flex items-center hover:text-primary transition-colors">
                        <Home className="h-4 w-4" />
                        <span className="sr-only">Home</span>
                    </Link>
                </li>
                {breadcrumbs.map((item, index) => (
                    <li key={item.href} className="flex items-center">
                        <ChevronRight className="h-4 w-4 text-slate-600 mx-1" />
                        {index === breadcrumbs.length - 1 ? (
                            <span className="font-medium text-white truncate max-w-[200px] md:max-w-xs" aria-current="page">
                                {item.label}
                            </span>
                        ) : (
                            <Link href={item.href} className="hover:text-primary transition-colors">
                                {item.label}
                            </Link>
                        )}
                    </li>
                ))}
            </ol>
        </nav>
    );
}

function generateBreadcrumbs(pathname: string): BreadcrumbItem[] {
    if (pathname === "/") return [];

    const segments = pathname.split("/").filter(Boolean);
    return segments.map((segment, index) => {
        const href = `/${segments.slice(0, index + 1).join("/")}`;
        // Capitalize and replace hyphens
        const label = segment
            .split("-")
            .map(word => word.charAt(0).toUpperCase() + word.slice(1))
            .join(" ");

        return { label, href };
    });
}
