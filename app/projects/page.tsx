import type { Metadata } from "next";
import { Drawn } from "@/components/Drawn";
import { Index } from "@/components/Index";
import { works } from "@/lib/works";

export const metadata: Metadata = {
  title: "Projects",
  description: "Houses, apartments and public buildings by Ctrl Build, drawn in Paris.",
};

export default function Projects() {
  return (
    <div className="projects">
      <header className="projects-head">
        <h1 className="projects-title">
          <Drawn text="Projects" mode="intro" delay={0.2} />
        </h1>
        <p className="projects-note">Four buildings, from a flat in Paris to baths in the mountains. Each one drawn by hand before it was built.</p>
      </header>
      <Index works={works()} />
    </div>
  );
}
