import type { Work } from "@/components/Works";
import { drawing, plan } from "@/lib/drawings";
import { projects } from "@/lib/projects";

export function works(): Work[] {
  return projects.map((project) => ({
    slug: project.slug,
    name: project.name,
    place: `${project.place}, ${project.country}`,
    year: project.year,
    type: project.type,
    area: project.area,
    summary: project.summary,
    cover: project.cover,
    plan: plan(project.plan),
    drawing: drawing(project.cover.name),
  }));
}
