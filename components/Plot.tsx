"use client";

import { useRef } from "react";
import { calm, gsap, landing, useGSAP } from "@/lib/motion";

export function Plot({ svg, className }: { svg: string; className?: string }) {
  const root = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const paths = root.current?.querySelectorAll("path");
      if (!root.current || !paths?.length) return;
      if (calm()) {
        gsap.set(paths, { strokeDashoffset: 0 });
        return;
      }
      gsap.fromTo(
        paths,
        { strokeDashoffset: 1 },
        {
          strokeDashoffset: 0,
          ease: "none",
          stagger: { amount: 0.6 },
          scrollTrigger: { trigger: root.current, start: "top bottom", end: landing(root.current), scrub: 0.4 },
        },
      );
    },
    { scope: root },
  );

  return <div ref={root} className={`sketch ${className ?? ""}`} aria-hidden="true" dangerouslySetInnerHTML={{ __html: svg }} />;
}
