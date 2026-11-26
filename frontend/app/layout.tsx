import type { Metadata } from "next";
import { IBM_Plex_Sans } from "next/font/google";
import "./globals.css";
import { cn } from "@/lib/utils";

const ibmPlexSans = IBM_Plex_Sans({ subsets: ["latin"], variable: "--font-sans" });

const description =
  "News explained in the language of what you already follow. Retell any story in terms of a domain you care about, without changing a single fact.";

export const metadata: Metadata = {
  // Link previews need absolute URLs; this turns the generated
  // /opengraph-image path into one.
  metadataBase: new URL("https://in-terms.vercel.app"),
  title: "In Terms",
  description,
  openGraph: {
    title: "In Terms",
    description,
    url: "/",
    siteName: "In Terms",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "In Terms",
    description,
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={cn("h-full", "antialiased", "font-sans", ibmPlexSans.variable)}
      suppressHydrationWarning
    >
      <body className="flex min-h-dvh flex-col">
        <main className="flex flex-1 flex-col">{children}</main>
      </body>
    </html>
  );
}
