import type { Metadata } from "next";
import { Drawn } from "@/components/Drawn";

export const metadata: Metadata = {
  title: "Credits",
  description: "Who made the Ctrl Build site, and how.",
};

const credits = [
  { term: "Concept", text: "Ctrl Build is an imagined practice. Its studio, people and four buildings do not exist." },
  {
    term: "Design and development",
    text: "Department of Minor Detail",
    href: "https://departmentofminordetail.com",
  },
  { term: "Images", text: "Modelled, lit and rendered in Blender with Cycles." },
  { term: "Drawings", text: "Plans, sections and perspectives cut and traced from the same Blender models." },
  { term: "Type", text: "Host Grotesk" },
  { term: "Built with", text: "Next.js, GSAP, Lenis and WebGL" },
  { term: "Privacy", text: "This site sets no cookies and runs no analytics." },
];

export default function Credits() {
  return (
    <div className="credits">
      <h1 className="credits-title">
        <Drawn text="Credits" mode="intro" delay={0.3} />
      </h1>
      <dl className="credits-list">
        {credits.map((credit) => (
          <div key={credit.term}>
            <dt>{credit.term}</dt>
            <dd>
              {credit.href ? (
                <a href={credit.href} target="_blank" rel="noopener">
                  {credit.text}
                </a>
              ) : (
                credit.text
              )}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
