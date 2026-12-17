import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import { Next } from "@/components/Next";
import { Opening } from "@/components/Opening";
import { Plot } from "@/components/Plot";
import { drawing, plan, section } from "@/lib/drawings";
import { findProject, nextProject, type Picture, projects } from "@/lib/projects";

export const dynamicParams = false;

export function generateStaticParams() {
  return projects.map((project) => ({ slug: project.slug }));
}

export async function generateMetadata({ params }: PageProps<"/projects/[slug]">): Promise<Metadata> {
  const { slug } = await params;
  const project = findProject(slug);
  if (!project) return {};
  return {
    title: project.name,
    description: project.summary,
    openGraph: { images: [`/images/renders/${project.cover.name}-large.webp`] },
  };
}

function rows(pictures: Picture[]) {
  const result: Picture[][] = [];
  let open: Picture[] | null = null;
  for (const picture of pictures) {
    if (picture.shape === "wide") {
      open = null;
      result.push([picture]);
    } else if (open && open.length === 1) {
      open.push(picture);
      open = null;
    } else {
      open = [picture];
      result.push(open);
    }
  }
  return result;
}

const sizes = {
  wide: "100vw",
  frame: "(min-width: 900px) 50vw, 100vw",
  tall: "(min-width: 900px) 36vw, 100vw",
};

export default async function ProjectPage({ params }: PageProps<"/projects/[slug]">) {
  const { slug } = await params;
  const project = findProject(slug);
  if (!project) notFound();
  const next = nextProject(slug);
  const sheet = plan(project.plan);
  const cut = section(project.section);
  const facts = [
    ["Type", project.type],
    ["Place", `${project.place}, ${project.country}`],
    ["Area", project.area],
    ["Status", project.status],
    ["Year", project.year],
    ["Site", project.site],
    ["Orientation", project.facing],
  ];

  return (
    <article className="project">
      <Opening
        title={project.name}
        meta={[`${project.place}, ${project.country}`, `${project.type}, ${project.year}`]}
        name={project.cover.name}
        alt={project.cover.alt}
        plan={sheet}
        drawing={drawing(project.cover.name)}
        dark={project.contrast === "light"}
      />
      <section className="about" aria-label="About the project">
        <p className="about-summary">{project.summary}</p>
        <div className="about-story">
          {project.story.map((paragraph) => (
            <p key={paragraph.slice(0, 24)}>{paragraph}</p>
          ))}
        </div>
        <dl className="about-facts">
          {facts.map(([term, value]) => (
            <div key={term}>
              <dt>{term}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </section>
      <section className="gallery" aria-label="Pictures">
        {rows(project.pictures).map((row, index) => (
          <div key={row[0].name} className={`gallery-row gallery-${row.map((picture) => picture.shape ?? "frame").join("-")}`} data-flip={index % 2 ? "" : undefined}>
            {row.map((picture) => (
              <figure key={picture.name} className={`gallery-item gallery-${picture.shape ?? "frame"}`}>
                <Construct
                  name={picture.name}
                  alt={picture.alt}
                  shape={picture.shape}
                  drawing={drawing(picture.name)}
                  sizes={sizes[picture.shape ?? "frame"]}
                  lens
                />
                <figcaption>{picture.alt}</figcaption>
              </figure>
            ))}
          </div>
        ))}
      </section>
      <section className="materials" aria-label="Materials">
        <h2 className="materials-title">
          <Drawn text="Made of" />
        </h2>
        <ul>
          {project.materials.map((material, index) => (
            <li key={material.sample}>
              <Construct
                name={material.sample}
                alt={`A sample of ${material.name.toLowerCase()} on the drawing table`}
                shape="tall"
                sizes="(min-width: 900px) 30vw, 100vw"
                start={`top ${92 - index * 8}%`}
                end={`center ${58 - index * 8}%`}
              />
              <p>{material.name}</p>
              <p>{material.note}</p>
            </li>
          ))}
        </ul>
      </section>
      {sheet && (
        <figure className="sheet">
          <Plot svg={sheet} className="sheet-plan" />
          <figcaption>
            {project.name}, plan cut at {project.cut} m above the floor
          </figcaption>
        </figure>
      )}
      {cut && (
        <figure className="sheet sheet-section">
          <Plot svg={cut} className="sheet-cut" />
          <figcaption>
            {project.name}, section through {project.through}
          </figcaption>
        </figure>
      )}
      <Next
        href={`/projects/${next.slug}`}
        label="Next project"
        detail={`${next.place}, ${next.country}`}
        title={next.name}
        name={next.cover.name}
        alt={next.cover.alt}
      />
    </article>
  );
}
