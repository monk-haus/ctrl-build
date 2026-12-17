import type { Metadata, Viewport } from "next";
import { Host_Grotesk } from "next/font/google";
import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";
import { SmoothScroll } from "@/components/SmoothScroll";
import { Transition } from "@/components/Transition";
import "./globals.css";

const text = Host_Grotesk({ variable: "--text", subsets: ["latin"] });

const title = "Ctrl Build";
const description =
  "Ctrl Build is an architecture and interiors studio in Paris. Houses, apartments and public buildings in stone, timber and light.";

export const metadata: Metadata = {
  metadataBase: new URL("https://www.ctrl-build.com"),
  title: { default: `${title}, Architecture`, template: "%s, Ctrl Build" },
  description,
  authors: [{ name: "Department of Minor Detail", url: "https://departmentofminordetail.com" }],
  creator: "Department of Minor Detail",
  openGraph: { title, description, siteName: title, type: "website", images: ["/images/og.jpg"] },
  twitter: { card: "summary_large_image" },
};

export const viewport: Viewport = { themeColor: "#eee8dd", viewportFit: "cover" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={text.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: "document.documentElement.classList.add('js')" }} />
      </head>
      <body>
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
