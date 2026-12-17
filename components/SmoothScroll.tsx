"use client";

import Lenis from "lenis";
import { usePathname } from "next/navigation";
import { calm, gsap, ScrollTrigger, useGSAP } from "@/lib/motion";
import { scroller } from "@/lib/scroll";

export function SmoothScroll() {
  const pathname = usePathname();

  useGSAP(() => {
    history.scrollRestoration = "manual";
    if (calm()) return;
    const lenis = new Lenis({ lerp: 0.085 });
    scroller.lenis = lenis;
    lenis.on("scroll", ScrollTrigger.update);
    const tick = (time: number) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => {
      gsap.ticker.remove(tick);
      scroller.lenis = null;
      lenis.destroy();
    };
  });

  useGSAP(
    () => {
      scroller.lenis?.scrollTo(0, { immediate: true, force: true });
      window.scrollTo(0, 0);
      ScrollTrigger.refresh();
    },
    { dependencies: [pathname] },
  );

  return null;
}
