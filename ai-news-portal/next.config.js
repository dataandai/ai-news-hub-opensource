/** @type {import('next').NextConfig} */
const nextConfig = {
    output: "standalone",
    images: {
        remotePatterns: [
            {
                protocol: 'https',
                hostname: 'theainewshub.com',
                pathname: '/article-images/**',
            },
            {
                protocol: 'http',
                hostname: 'localhost',
                pathname: '/article-images/**',
            },
        ],
        // Disable optimization since sharp is not installed in standalone
        unoptimized: true,
        formats: ['image/avif', 'image/webp'],
        deviceSizes: [640, 750, 828, 1080, 1200],
        imageSizes: [16, 32, 48, 64, 96, 128, 256, 384],
        minimumCacheTTL: 31536000, // 1 year cache
    },
}

module.exports = nextConfig
