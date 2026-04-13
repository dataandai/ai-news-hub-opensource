import Link from "next/link";

export default function NotFound() {
    return (
        <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
            <div className="mb-8 text-9xl font-bold text-slate-800">404</div>
            <h1 className="mb-4 text-3xl font-bold text-white">Page Not Found</h1>
            <p className="mb-8 max-w-md text-slate-400">
                The page you're looking for doesn't exist or has been moved. Our AI agents are still searching for it.
            </p>
            <Link
                href="/"
                className="rounded-lg bg-primary px-6 py-3 font-semibold text-slate-900 transition-all hover:bg-primary/90"
            >
                Return to Homepage
            </Link>
        </div>
    );
}
