import Link from "next/link";
import { assetPath, SITE_CONFIG } from "@/lib/site-config";

export function Footer() {
  return (
    <footer className="border-t border-slate-200 dark:border-navy-800 bg-slate-50 dark:bg-navy-950">
      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
        <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
          <div className="col-span-2 md:col-span-1">
            <div className="flex items-center gap-2 font-semibold text-slate-900 dark:text-white">
              <img src={assetPath("/logo.svg")} alt="Portman logo" className="h-6 w-6" />
              <span>Portman</span>
            </div>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
              {SITE_CONFIG.tagline}
            </p>
          </div>
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Product
            </h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li><Link href="/features" className="hover:text-cyan-500">Features</Link></li>
              <li><Link href="/installation" className="hover:text-cyan-500">Installation</Link></li>
              <li><Link href="/demo" className="hover:text-cyan-500">Interactive Demo</Link></li>
              <li><Link href="/downloads" className="hover:text-cyan-500">Downloads</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Resources
            </h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li><Link href="/docs" className="hover:text-cyan-500">Documentation</Link></li>
              <li><Link href="/changelog" className="hover:text-cyan-500">Changelog</Link></li>
              <li><Link href="/security" className="hover:text-cyan-500">Security</Link></li>
              <li><Link href="/contributing" className="hover:text-cyan-500">Contributing</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Open Source
            </h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li>
                <a
                  href={SITE_CONFIG.githubUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-cyan-500"
                >
                  GitHub Repository
                </a>
              </li>
              <li>
                <a
                  href={SITE_CONFIG.releasesUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-cyan-500"
                >
                  GitHub Releases
                </a>
              </li>
              <li><span className="text-slate-500 dark:text-slate-400">MIT License</span></li>
            </ul>
          </div>
        </div>
        <div className="mt-8 border-t border-slate-200 dark:border-navy-800 pt-6 text-xs text-slate-500 dark:text-slate-400 flex flex-col sm:flex-row justify-between gap-2">
          <span>Portman v{SITE_CONFIG.version} — Local Port Manager</span>
          <span>Built with Python, Typer, Rich, psutil &amp; Next.js</span>
        </div>
      </div>
    </footer>
  );
}
