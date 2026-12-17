"use client";

import { usePathname, useRouter } from "next/navigation";
import { useRef } from "react";
import { calm, gsap, leave, settle, useGSAP } from "@/lib/motion";
import { passage } from "@/lib/transition";

const columns = Array.from({ length: 22 }, (_, index) => index);

function stagger(index: number) {
  return (Math.abs(Math.sin(index * 91.3458) * 47453.5453) % 1) * 0.28;
}

function internal(event: MouseEvent) {
  if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return null;
  const anchor = (event.target as Element | null)?.closest("a");
  if (!anchor || anchor.target === "_blank" || anchor.hasAttribute("download")) return null;
  const url = new URL(anchor.href, location.href);
  if (url.origin !== location.origin || url.hash || url.pathname === location.pathname) return null;
  return url.pathname + url.search;
}

export function Transition() {
  const router = useRouter();
  const pathname = usePathname();
  const root = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const bars = root.current?.querySelectorAll(".veil-bar");
      if (!bars) return;
      const click = (event: MouseEvent) => {
        const target = internal(event);
        if (!target) return;
        event.preventDefault();
        if (calm() || passage.moving) {
          router.push(target);
          return;
        }
        passage.moving = true;
        gsap.set(root.current, { visibility: "visible" });
        gsap.fromTo(
          bars,
          { scaleY: 0, transformOrigin: "50% 100%" },
          {
            scaleY: 1,
            duration: 0.62,
            ease: settle,
            stagger: (index) => stagger(index),
            onComplete: () => router.push(target),
          },
        );
      };
      document.addEventListener("click", click, true);
      return () => document.removeEventListener("click", click, true);
    },
    { scope: root },
  );

  useGSAP(
    () => {
      const bars = root.current?.querySelectorAll(".veil-bar");
      if (!bars || !passage.moving) return;
      gsap.fromTo(
        bars,
        { scaleY: 1, transformOrigin: "50% 0%" },
        {
          scaleY: 0,
          duration: 0.7,
          delay: 0.12,
          ease: leave,
          stagger: (index) => stagger(index + 5),
          onComplete: () => {
            passage.moving = false;
            gsap.set(root.current, { visibility: "hidden" });
          },
        },
      );
    },
    { dependencies: [pathname] },
  );

  return (
    <div ref={root} className="veil" aria-hidden="true">
      {columns.map((index) => (
        <span key={index} className="veil-bar" />
      ))}
    </div>
  );
}
