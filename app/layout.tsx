import type { Metadata, Viewport } from "next";
import { Host_Grotesk } from "next/font/google";
import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";
import { Schema } from "@/components/Schema";
import { SmoothScroll } from "@/components/SmoothScroll";
import { Transition } from "@/components/Transition";
import { address, page, site } from "@/lib/site";
import "./globals.css";

const text = Host_Grotesk({ variable: "--text", subsets: ["latin"] });

const home = page({
  title: "Ctrl Build, architecture and interiors in Paris",
  description: site.description,
  path: "/",
  image: "home",
  alt: "Casa Alba, a travertine house by Ctrl Build, with a pool that runs out to the sea",
  absolute: true,
});

export const metadata: Metadata = {
  ...home,
  metadataBase: new URL(site.url),
  title: { default: "Ctrl Build, architecture and interiors in Paris", template: "%s, Ctrl Build" },
  applicationName: site.name,
  authors: [site.maker],
  creator: site.maker.name,
  publisher: site.name,
  category: "architecture",
  formatDetection: { telephone: false, email: false, address: false },
  robots: { index: true, follow: true, googleBot: { index: true, follow: true, "max-image-preview": "large" } },
};

const graph = {
  "@graph": [
    {
      "@type": "Organization",
      "@id": `${site.url}/#studio`,
      name: site.name,
      url: address("/"),
      logo: { "@type": "ImageObject", url: `${site.url}/images/logo.png`, width: 512, height: 512 },
      image: `${site.url}/images/og/home.jpg`,
      description: site.description,
      email: "studio@ctrl-build.com",
      knowsAbout: ["Architecture", "Interior design", "Residential architecture", "Public buildings"],
    },
    {
      "@type": "WebSite",
      "@id": `${site.url}/#site`,
      url: address("/"),
      name: site.name,
      description: site.description,
      inLanguage: "en",
      publisher: { "@id": `${site.url}/#studio` },
      creator: { "@type": "Organization", name: site.maker.name, url: site.maker.url },
    },
  ],
};

export const viewport: Viewport = { themeColor: "#eee8dd", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={text.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: "document.documentElement.classList.add('js')" }} />
      </head>
      <body>
        <Schema data={graph} />
        <SmoothScroll />
        <Header />
        <main>{children}</main>
        <Footer />
        <Transition />
        <div className="grain" aria-hidden="true" />
      </body>
    </html>
  );
}
