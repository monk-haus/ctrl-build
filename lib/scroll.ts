import type Lenis from "lenis";

export const scroller: { lenis: Lenis | null } = { lenis: null };

export function hold(paused: boolean) {
  if (paused) scroller.lenis?.stop();
  else scroller.lenis?.start();
  document.documentElement.style.overflow = paused ? "hidden" : "";
}
