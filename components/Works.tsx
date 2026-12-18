"use client";

import Link from "next/link";
import { useRef } from "react";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import { reveal } from "@/lib/engrave";
import { calm, gsap, landing, useGSAP } from "@/lib/motion";

export type Work = {
  slug: string;
  name: string;
  place: string;
  year: string;
  type: string;
  area: string;
  summary: string;
  cover: { name: string; alt: string };
  plan?: string;
  drawing?: string;
};

export function Works({ works }: { works: Work[] }) {
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const scope = root.current;
      if (!scope) return;
      const frames = gsap.utils.toArray<HTMLElement>(".works-frame", scope);
      const entries = gsap.utils.toArray<HTMLElement>(".works-entry", scope);
      const marks = gsap.utils.toArray<HTMLElement>(".works-index a", scope);
      const names = entries.map((entry) => entry.querySelector<HTMLElement>(".drawn"));
      const constructs = frames.map((frame) => frame.querySelector<HTMLElement>(".construct"));
      const select = (active: number) => {
        entries.forEach((entry, index) => entry.toggleAttribute("data-active", index === active));
        marks.forEach((mark, index) => mark.toggleAttribute("data-active", index === active));
      };
      select(0);
      if (calm()) {
        constructs.forEach((construct) => reveal(construct, 1));
        gsap.set(names, { "--fill": 1 });
        return;
      }
      const media = gsap.matchMedia();
      media.add("(min-width: 901px)", () => {
        const drives = frames.map(() => ({ value: 0 }));
        const timeline = gsap.timeline({
          defaults: { ease: "none" },
          scrollTrigger: {
            trigger: scope,
            start: "top 45%",
            end: "bottom bottom",
            scrub: 0.7,
            onUpdate: (self) => select(Math.min(frames.length - 1, Math.floor(self.progress * frames.length))),
          },
        });
        frames.forEach((frame, index) => {
          if (index > 0) timeline.fromTo(frame, { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.14 }, index);
          timeline.to(
            drives[index],
            { value: 1, duration: 0.66, onUpdate: () => reveal(constructs[index], drives[index].value) },
            index + 0.1,
          );
          timeline.fromTo(names[index], { "--fill": 0 }, { "--fill": 1, duration: 0.2 }, index + 0.6);
        });
        timeline.to({}, { duration: 0.2 });
      });
      media.add("(max-width: 900px)", () => {
        frames.forEach((frame, index) => {
          const drive = { value: 0 };
          const picture = constructs[index] ?? frame;
          gsap.to(drive, {
            value: 1,
            ease: "none",
            onUpdate: () => reveal(picture, drive.value),
            scrollTrigger: { trigger: picture, start: "top bottom", end: landing(picture), scrub: 0.4 },
          });
          gsap.fromTo(
            names[index],
            { "--fill": 0 },
            { "--fill": 1, ease: "none", scrollTrigger: { trigger: frame, start: "center 60%", end: "bottom 40%", scrub: 0.7 } },
          );
        });
      });
      return () => media.revert();
    },
    { scope: root },
  );

  return (
    <section ref={root} className="works" aria-label="Projects" style={{ "--count": works.length } as React.CSSProperties}>
      <div className="works-stage">
        {works.map((work, index) => (
          <article key={work.slug} className="works-item">
            <div className="works-frame" style={{ zIndex: index + 1 }}>
              <Construct
                name={work.cover.name}
                alt={work.cover.alt}
                shape="wide"
                plan={work.plan}
                drawing={work.drawing}
                mode="driven"
                sizes="(min-width: 900px) 64vw, 100vw"
              />
            </div>
            <div className="works-entry">
              <h2 className="works-name">
                <Link href={`/projects/${work.slug}`}>
                  <Drawn text={work.name} mode="driven" />
                </Link>
              </h2>
              <p className="works-summary">{work.summary}</p>
              <dl className="works-facts">
                <div>
                  <dt>Place</dt>
                  <dd>{work.place}</dd>
                </div>
                <div>
                  <dt>Type</dt>
                  <dd>{work.type}</dd>
                </div>
                <div>
                  <dt>Area</dt>
                  <dd>{work.area}</dd>
                </div>
                <div>
                  <dt>Year</dt>
                  <dd>{work.year}</dd>
                </div>
              </dl>
              <Link href={`/projects/${work.slug}`} className="link">
                Open the project
              </Link>
            </div>
          </article>
        ))}
        <nav className="works-index" aria-label="Projects">
          {works.map((work) => (
            <Link key={work.slug} href={`/projects/${work.slug}`}>
              {work.name}
            </Link>
          ))}
        </nav>
      </div>
    </section>
  );
}
