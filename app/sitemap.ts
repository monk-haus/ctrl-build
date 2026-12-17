import type { MetadataRoute } from "next";
import { projects } from "@/lib/projects";

export const dynamic = "force-static";

const site = "https://www.ctrl-build.com";

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = ["", "/projects", "/studio", "/contact", "/credits"];
  return [
    ...pages.map((path) => ({ url: `${site}${path}` })),
    ...projects.map((project) => ({ url: `${site}/projects/${project.slug}` })),
  ];
}
