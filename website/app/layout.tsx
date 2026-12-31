import type { Metadata } from "next";
import React from "react";
import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { ThemeProvider } from "@/components/ThemeProvider";
import { SITE_CONFIG } from "@/lib/site-config";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_CONFIG.siteUrl),
  title: {
    default: "Portman — Local Port Manager",
    template: "%s | Portman",
  },
  description: SITE_CONFIG.description,
  icons: {
    icon: "/favicon.svg",
  },
  openGraph: {
    title: "Portman — Local Port Manager",
    description: SITE_CONFIG.description,
    url: SITE_CONFIG.siteUrl,
    siteName: "Portman",
    images: [{ url: "/og-image.svg", width: 1200, height: 630 }],
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <body className="min-h-screen flex flex-col bg-white text-slate-900 dark:bg-navy-950 dark:text-slate-100 antialiased">
        <ThemeProvider>
          <Navbar />
          <main className="flex-1">{children}</main>
          <Footer />
        </ThemeProvider>
      </body>
    </html>
  );
}
