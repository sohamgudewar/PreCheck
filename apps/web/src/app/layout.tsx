import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000"),
  title: "PreCheck — Find application blockers before submission",
  description: "A mobile-first civic-tech prototype that finds likely document and eligibility blockers before a public-service application is submitted.",
  applicationName: "PreCheck",
  keywords: ["civic tech", "public services", "India", "application readiness", "Build What Moves India"],
  openGraph: {
    type: "website",
    title: "PreCheck — Find the rejection before you submit",
    description: "Follow Rahul’s Maharashtra application from 58% and three blockers to 100% ready to submit.",
    siteName: "PreCheck",
  },
  twitter: {
    card: "summary_large_image",
    title: "PreCheck — Find the rejection before you submit",
    description: "A working civic-tech journey: 58% and three blockers → guided fixes → 100% ready.",
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
