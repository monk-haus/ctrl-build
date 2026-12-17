import type { Metadata } from "next";
import Link from "next/link";
import { Drawn } from "@/components/Drawn";
import { Plot } from "@/components/Plot";
import { plan } from "@/lib/drawings";

export const metadata: Metadata = {
  title: "Not found",
  description: "This page was drawn once and never built.",
  alternates: { canonical: null },
  robots: { index: false, follow: true },
};

export default function NotFound() {
  const sheet = plan("vavin-plan");
  return (
    <div className="lost">
      {sheet && <Plot svg={sheet} className="lost-plan" />}
      <h1 className="lost-title">
        <Drawn text="Not built" mode="outline" />
      </h1>
      <p>This page was drawn once and never built.</p>
      <Link href="/projects" className="link">
        See the projects
      </Link>
    </div>
  );
}
