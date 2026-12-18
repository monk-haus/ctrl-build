"use client";

import { useRef } from "react";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import { reveal } from "@/lib/engrave";
import { calm, gsap, landing, useGSAP } from "@/lib/motion";

type Props = {
  text: string;
  note?: string;
  name: string;
  alt: string;
};

export function Statement({ text, note, name, alt }: Props) {
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const scope = root.current;
      const construct = scope?.querySelector<HTMLElement>(".construct");
      if (!scope || !construct) return;
      const words = gsap.utils.toArray<HTMLElement>(".statement-text .drawn", scope);
      if (calm()) {
        gsap.set(words, { "--fill": 1 });
        reveal(construct, 1);
        return;
      }
      const drive = { value: 0 };
      const timeline = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: { trigger: scope, start: "top 90%", end: "center 60%", scrub: 0.7 },
      });
      timeline.fromTo(words, { "--fill": 0 }, { "--fill": 1, duration: 0.12, stagger: 0.88 / words.length }, 0);
      gsap.to(drive, {
        value: 1,
        ease: "none",
        onUpdate: () => reveal(construct, drive.value),
        scrollTrigger: { trigger: construct, start: "top bottom", end: landing(construct), scrub: 0.4 },
      });
    },
    { scope: root },
  );

  return (
    <section ref={root} className="statement" aria-label="How we work">
      <p className="statement-text">
        {text.split(" ").map((word, index) => (
          <span key={`${word}-${index}`}>
            <Drawn text={word} mode="driven" />{" "}
          </span>
        ))}
      </p>
      <div className="statement-side">
        <Construct name={name} alt={alt} shape="tall" mode="driven" sizes="(min-width: 900px) 22vw, 60vw" />
        {note && <p className="statement-note">{note}</p>}
      </div>
    </section>
  );
}
