import type { MetadataRoute } from "next";
import { projects } from "@/lib/projects";
import { address, site } from "@/lib/site";

export const dynamic = "force-static";

const built = new Date();

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = ["/", "/projects", "/studio", "/contact", "/credits"];
  return [
    ...pages.map((path) => ({ url: address(path), lastModified: built })),
    ...projects.map((project) => ({
      url: address(`/projects/${project.slug}`),
      lastModified: built,
      images: [project.cover, ...project.pictures].map((picture) => `${site.url}/images/renders/${picture.name}-large.webp`),
    })),
  ];
}
