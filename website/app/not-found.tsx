import Link from "next/link";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-24 text-center space-y-6">
      <p className="font-mono text-sm font-semibold text-cyan-500">404</p>
      <h1 className="text-3xl font-bold text-slate-900 dark:text-white">
        Page not found
      </h1>
      <p className="text-slate-600 dark:text-slate-400">
        The requested Portman page does not exist or has moved.
      </p>
      <Link
        href="/"
        className="inline-flex rounded-lg bg-cyan-500 px-5 py-2.5 text-sm font-semibold text-navy-950 hover:bg-cyan-400 transition-colors"
      >
        Back to Home
      </Link>
    </div>
  );
}
