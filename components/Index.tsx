"use client";

import Link from "next/link";
import { useRef } from "react";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import type { Work } from "@/components/Works";
import { reveal } from "@/lib/engrave";
import { calm, gsap, landing, settle, useGSAP } from "@/lib/motion";

export function Index({ works }: { works: Work[] }) {
  const root = useRef<HTMLDivElement>(null);
  const show = useRef<(index: number) => void>(() => {});

  useGSAP(
    () => {
      const scope = root.current;
      if (!scope) return;
      const frames = gsap.utils.toArray<HTMLElement>(".index-preview .construct", scope);
      const layers = gsap.utils.toArray<HTMLElement>(".index-preview .index-layer", scope);
      const rows = gsap.utils.toArray<HTMLElement>(".index-row", scope);
      const inline = gsap.utils.toArray<HTMLElement>(".index-inline .construct", scope);
      const drives = frames.map(() => ({ value: 0 }));
      let current = -1;
      let depth = 1;
      if (calm()) {
        frames.forEach((frame) => reveal(frame, 1));
        inline.forEach((frame) => reveal(frame, 1));
        return;
      }
      const media = gsap.matchMedia();
      media.add("(min-width: 901px)", () => {
        show.current = (index) => {
          if (index === current) return;
          current = index;
          depth += 1;
          rows.forEach((row, position) => row.toggleAttribute("data-active", position === index));
          gsap.set(layers[index], { zIndex: depth });
          gsap.fromTo(layers[index], { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: settle });
          gsap.fromTo(
            drives[index],
            { value: 0 },
            { value: 1, duration: 2.2, ease: settle, overwrite: true, onUpdate: () => reveal(frames[index], drives[index].value) },
          );
        };
        show.current(0);
        return () => {
          show.current = () => {};
          current = -1;
        };
      });
      media.add("(max-width: 900px)", () => {
        inline.forEach((frame) => {
          const drive = { value: 0 };
          gsap.to(drive, {
            value: 1,
            ease: "none",
            onUpdate: () => reveal(frame, drive.value),
            scrollTrigger: { trigger: frame, start: "top bottom", end: landing(frame), scrub: 0.4 },
          });
        });
      });
      return () => media.revert();
    },
    { scope: root },
  );

  return (
    <div ref={root} className="index">
      <ul className="index-list">
        {works.map((work, index) => (
          <li key={work.slug} className="index-row" onPointerEnter={() => show.current(index)}>
            <Link href={`/projects/${work.slug}`} onFocus={() => show.current(index)}>
              <span className="index-name">
                <Drawn text={work.name} mode="hover" />
              </span>
              <span className="index-meta">
                <span>{work.place}</span>
                <span>{work.type}</span>
                <span>{work.year}</span>
              </span>
            </Link>
            <div className="index-inline">
              <Construct name={work.cover.name} alt={work.cover.alt} shape="wide" mode="driven" sizes="100vw" />
            </div>
          </li>
        ))}
      </ul>
      <div className="index-preview" aria-hidden="true">
        {works.map((work) => (
          <div key={work.slug} className="index-layer">
            <Construct
              name={work.cover.name}
              alt=""
              shape="tall"
              plan={work.plan}
              mode="driven"
              sizes="36vw"
            />
          </div>
        ))}
      </div>
    </div>
  );
}
