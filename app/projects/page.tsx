import type { Metadata } from "next";
import { Drawn } from "@/components/Drawn";
import { Index } from "@/components/Index";
import { Schema } from "@/components/Schema";
import { projects } from "@/lib/projects";
import { address, page, site } from "@/lib/site";
import { works } from "@/lib/works";

export const metadata: Metadata = page({
  title: "Projects",
  description:
    "Casa Alba, Appartement Vavin, Marren Library and Sennhof Baths: a house, an apartment, a library and thermal baths by Ctrl Build.",
  path: "/projects",
  image: "home",
  alt: "Casa Alba, a travertine house by Ctrl Build, with a pool that runs out to the sea",
});

const collection = {
  "@type": "CollectionPage",
  name: "Projects",
  url: address("/projects"),
  isPartOf: { "@id": `${site.url}/#site` },
  mainEntity: {
    "@type": "ItemList",
    itemListElement: projects.map((project, index) => ({
      "@type": "ListItem",
      position: index + 1,
      name: project.name,
      url: address(`/projects/${project.slug}`),
    })),
  },
};

export default function Projects() {
  return (
    <div className="projects">
      <Schema data={collection} />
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
