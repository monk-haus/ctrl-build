import type { Metadata } from "next";

export const site = {
  name: "Ctrl Build",
  url: "https://www.ctrl-build.com",
  description:
    "Ctrl Build is a concept architecture and interiors studio in Paris: a house, an apartment, a library and baths in stone, timber and light.",
  maker: { name: "Department of Minor Detail", url: "https://departmentofminordetail.com" },
};

type Page = {
  title: string;
  description: string;
  path: string;
  image: string;
  alt: string;
  absolute?: boolean;
};

export function address(path: string) {
  return `${site.url}${path === "/" ? "" : path}`;
}

export function page({ title, description, path, image, alt, absolute = false }: Page): Metadata {
  const shown = absolute ? title : `${title}, ${site.name}`;
  const picture = { url: `/images/og/${image}.jpg`, width: 1200, height: 630, alt };
  return {
    title: absolute ? { absolute: title } : title,
    description,
    alternates: { canonical: path },
    openGraph: { title: shown, description, url: path, siteName: site.name, type: "website", locale: "en_GB", images: [picture] },
    twitter: { card: "summary_large_image", title: shown, description, images: [picture] },
  };
}
