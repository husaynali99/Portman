export const BASE_PATH = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

export function assetPath(path: string): string {
  return `${BASE_PATH}${path}`;
}

export const SITE_CONFIG = {
  name: "Portman",
  tagline: "Find it. Inspect it. Free it.",
  description:
    "Discover, inspect, and safely free local ports with one powerful cross-platform command-line tool.",
  version: "0.1.0",
  siteUrl: process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  githubUrl:
    process.env.NEXT_PUBLIC_GITHUB_URL ?? "https://github.com/portman-cli/portman",
  releasesUrl:
    process.env.NEXT_PUBLIC_RELEASES_URL ??
    "https://github.com/portman-cli/portman/releases",
  pypiUrl:
    process.env.NEXT_PUBLIC_PYPI_URL ?? "https://pypi.org/project/portman/",
  installCommand: "pip install portman",
};
