"use client";

import Link from "next/link";
import { useRef } from "react";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import { reveal } from "@/lib/engrave";
import { calm, gsap, landing, settle, useGSAP } from "@/lib/motion";

type Props = {
  href: string;
  label: string;
  title: string;
  detail: string;
  name: string;
  alt: string;
};

export function Next({ href, label, title, detail, name, alt }: Props) {
  const root = useRef<HTMLAnchorElement>(null);
  const build = useRef<(target: number) => void>(() => {});

  useGSAP(
    () => {
      const link = root.current;
      const construct = link?.querySelector<HTMLElement>(".construct");
      const word = link?.querySelector<HTMLElement>(".drawn");
      if (!link || !construct || !word) return;
      const drive = { value: 0 };
      const draw = () => {
        reveal(construct, drive.value);
        gsap.set(word, { "--fill": drive.value });
      };
      if (calm()) {
        drive.value = 1;
        draw();
        return;
      }
      draw();
      const media = gsap.matchMedia();
      media.add("(hover: hover) and (min-width: 901px)", () => {
        build.current = (target) => gsap.to(drive, { value: target, duration: target ? 1.4 : 0.8, ease: settle, overwrite: true, onUpdate: draw });
        return () => {
          build.current = () => {};
        };
      });
      media.add("(hover: none), (max-width: 900px)", () => {
        gsap.to(drive, { value: 1, ease: "none", onUpdate: draw, scrollTrigger: { trigger: construct, start: "top bottom", end: landing(construct), scrub: 0.4 } });
      });
      return () => media.revert();
    },
    { scope: root },
  );

  return (
    <Link
      ref={root}
      href={href}
      className="next"
      onPointerEnter={() => build.current(1)}
      onPointerLeave={() => build.current(0)}
      onFocus={() => build.current(1)}
      onBlur={() => build.current(0)}
    >
      <span className="next-top">
        <span>{label}</span>
        <span>{detail}</span>
      </span>
      <span className="next-title" style={{ "--chars": title.length } as React.CSSProperties}>
        <Drawn text={title} mode="driven" />
      </span>
      <Construct name={name} alt={alt} shape="wide" mode="driven" sizes="100vw" className="next-picture" />
    </Link>
  );
}
