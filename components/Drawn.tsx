"use client";

import { useRef } from "react";
import { calm, gsap, settle, useGSAP } from "@/lib/motion";

type Mode = "scroll" | "intro" | "driven" | "hover" | "outline";

type Props = {
  text: string;
  mode?: Mode;
  delay?: number;
  start?: string;
  end?: string;
  className?: string;
};

export function Drawn({ text, mode = "scroll", delay = 0, start = "top 92%", end = "bottom 60%", className }: Props) {
  const root = useRef<HTMLSpanElement>(null);

  useGSAP(
    () => {
      const element = root.current;
      if (!element || mode === "driven" || mode === "hover" || mode === "outline") return;
      if (calm()) {
        gsap.set(element, { "--fill": 1 });
        return;
      }
      if (mode === "intro") {
        gsap.fromTo(element, { "--fill": 0 }, { "--fill": 1, duration: 1.3, delay, ease: settle });
      }
      if (mode === "scroll") {
        gsap.fromTo(element, { "--fill": 0 }, { "--fill": 1, ease: "none", scrollTrigger: { trigger: element, start, end, scrub: 0.6 } });
      }
    },
    { scope: root },
  );

  return (
    <span ref={root} className={`drawn ${className ?? ""}`} data-mode={mode}>
      <span className="drawn-line">{text}</span>
      <span className="drawn-fill" aria-hidden="true">
        {text}
      </span>
    </span>
  );
}
