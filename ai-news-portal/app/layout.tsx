import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import Script from "next/script";
import { TopBar } from "@/components/TopBar";
import { Footer } from "@/components/Footer";
import { CookieConsent } from "@/components/CookieConsent";
import { Analytics } from "@/components/Analytics";
import { RealtimeNotifications } from "@/components/RealtimeNotifications";
import { GoogleAnalytics } from "@/components/GoogleAnalytics";
import { WebVitals } from "@/components/WebVitals";
import { WebSiteSchema } from "@/components/StructuredData";
import { SkipNavigation } from "@/components/SkipNavigation";
import "./globals.css";
import { cn } from "@/lib/utils";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains-mono"
});

export const metadata: Metadata = {
  title: {
    default: 'The AI News Hub | Professional Intelligence',
    template: '%s | The AI News Hub',
  },
  description: 'Real-time AI news, research, and market insights curated by autonomous agents.',
  keywords: ['AI news', 'artificial intelligence', 'machine learning', 'AI research', 'AI agents', 'tech news'],
  authors: [{ name: 'The AI News Hub Team' }],
  creator: 'The AI News Hub',
  publisher: 'The AI News Hub',
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com'),
  themeColor: '#020617',
  viewport: {
    width: 'device-width',
    initialScale: 1,
    maximumScale: 5,
  },
  appleWebApp: {
    capable: true,
    statusBarStyle: 'black-translucent',
    title: 'The AI News Hub',
  },
  formatDetection: {
    telephone: false,
  },
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: process.env.NEXT_PUBLIC_SITE_URL || 'https://theainewshub.com',
    title: 'The AI News Hub | Professional Intelligence',
    description: 'Real-time AI news, research, and market insights curated by autonomous agents.',
    siteName: 'The AI News Hub',
    images: [
      {
        url: '/og-image.png', // TODO: Create OG image
        width: 1200,
        height: 630,
        alt: 'The AI News Hub - Professional Intelligence',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'The AI News Hub | Professional Intelligence',
    description: 'Real-time AI news, research, and market insights curated by autonomous agents.',
    images: ['/og-image.png'], // TODO: Create Twitter image
    creator: '@theainewshub',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  alternates: {
    canonical: '/',
    types: {
      'application/rss+xml': 'https://theainewshub.com/rss',
    },
  },
  verification: {
    // TODO: Add Google Search Console verification token
    // google: 'your-verification-token',
  },
};

import { AuthProvider } from "@/lib/AuthContext";

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <head>
        <Script
          async
          src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4494158828967606"
          crossOrigin="anonymous"
          strategy="afterInteractive"
        />
      </head>
      <body className={cn(
        inter.variable,
        jetbrainsMono.variable,
        "min-h-screen bg-background font-sans antialiased selection:bg-primary/20 selection:text-primary"
      )}>
        <AuthProvider>
          <SkipNavigation />
          <TopBar />
          <main id="main-content" className="min-h-[calc(100vh-4rem)] pt-20 pb-4 px-4 md:pb-8 md:px-8">
            {children}
            <Footer />
            <CookieConsent />
          </main>
          <Analytics />
          <RealtimeNotifications />
          <GoogleAnalytics />
          <WebVitals />
          <WebSiteSchema />
        </AuthProvider>
      </body>
    </html>
  );
}
