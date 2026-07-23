import Link from 'next/link';

export default function NotFound() {
    return (
        <div className="flex min-h-screen items-center justify-center bg-background">
            <div className="max-w-md text-center px-6">
                <div className="mb-4 text-8xl font-black text-gradient">404</div>
                <h1 className="mb-2 text-2xl font-bold">Page not found</h1>
                <p className="mb-8 text-muted-foreground">
                    The route you&#39;re looking for doesn&#39;t exist or has been moved.
                </p>
                <Link
                    href="/dashboard"
                    className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
                >
                    Back to Dashboard
                </Link>
            </div>
        </div>
    );
}
