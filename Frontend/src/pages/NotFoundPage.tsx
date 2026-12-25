import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <div className="container-page flex flex-col items-center py-24 text-center">
      <p className="text-xs font-bold uppercase tracking-widest text-terracotta-500">404</p>
      <h1 className="mt-2 font-display text-4xl font-bold text-stone-900">Page not found</h1>
      <p className="mt-2 text-sm text-stone-600">
        The page you're looking for doesn't exist or has been moved.
      </p>
      <Link to="/" className="btn-primary mt-6">
        Return Home
      </Link>
    </div>
  );
}
