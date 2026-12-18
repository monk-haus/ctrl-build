"use client";

import { useRef } from "react";
import { Picture, type Shape } from "@/components/Picture";
import { attach, engrave, type View } from "@/lib/engrave";
import { calm, glide, gsap, landing, leave, settle, useGSAP } from "@/lib/motion";

type Mode = "scroll" | "intro" | "driven";

type Props = {
  name: string;
  alt: string;
  shape?: Shape;
  sizes?: string;
  eager?: boolean;
  plan?: string;
  drawing?: string;
  mode?: Mode;
  start?: string;
  end?: string;
  duration?: number;
  className?: string;
  lens?: boolean;
};

const palette = { ink: "#b3361c", paper: "#eee8dd" };
const closed = "inset(100% 0% 0% 0%)";
const open = "inset(0% 0% 0% 0%)";

function magnify(box: HTMLElement) {
  const spot = { x: 0, y: 0, size: 0 };
  const pointer = { x: 0, y: 0, inside: false };
  const show = () => {
    box.style.setProperty("--x", `${spot.x}px`);
    box.style.setProperty("--y", `${spot.y}px`);
    box.style.setProperty("--lens", `${spot.size}px`);
  };
  const follow = {
    x: gsap.quickTo(spot, "x", { duration: 0.45, ease: settle, onUpdate: show }),
    y: gsap.quickTo(spot, "y", { duration: 0.45, ease: settle, onUpdate: show }),
  };
  const reach = () => Math.min(box.clientWidth, box.clientHeight) * 0.24;
  const grow = (size: number) =>
    gsap.to(spot, { size, duration: size ? 0.7 : 0.4, ease: size ? settle : leave, overwrite: "auto", onUpdate: show });
  const aim = (jump: boolean) => {
    const bounds = box.getBoundingClientRect();
    const x = pointer.x - bounds.left;
    const y = pointer.y - bounds.top;
    if (jump) {
      gsap.set(spot, { x, y });
      show();
    }
    follow.x(x);
    follow.y(y);
  };
  const enter = (event: PointerEvent) => {
    Object.assign(pointer, { x: event.clientX, y: event.clientY, inside: true });
    aim(true);
    if (box.dataset.state === "built") grow(reach());
  };
  const move = (event: PointerEvent) => {
    Object.assign(pointer, { x: event.clientX, y: event.clientY });
    aim(false);
    if (box.dataset.state === "built" && spot.size === 0) grow(reach());
  };
  const exit = () => {
    pointer.inside = false;
    grow(0);
  };
  const scroll = () => {
    if (pointer.inside) aim(false);
  };
  box.addEventListener("pointerenter", enter);
  box.addEventListener("pointermove", move);
  box.addEventListener("pointerleave", exit);
  window.addEventListener("scroll", scroll, { passive: true });
  return () => {
    box.removeEventListener("pointerenter", enter);
    box.removeEventListener("pointermove", move);
    box.removeEventListener("pointerleave", exit);
    window.removeEventListener("scroll", scroll);
  };
}

function plot(timeline: gsap.core.Timeline, paths: NodeListOf<SVGPathElement>, at: number, duration: number) {
  timeline.fromTo(paths, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration, stagger: { amount: duration * 0.6 } }, at);
}

export function Construct({
  name,
  alt,
  shape = "frame",
  sizes,
  eager,
  plan,
  drawing,
  mode = "scroll",
  start = "top bottom",
  end,
  duration = 3.2,
  className,
  lens = false,
}: Props) {
  const root = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const box = root.current;
      let canvas = box?.querySelector("canvas");
      const hatch = box?.querySelector<HTMLElement>(".construct-hatch");
      const photo = box?.querySelector<HTMLImageElement>(".construct-photo");
      if (!box || !canvas || !hatch || !photo) return;
      const precise = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
      const release = lens && drawing && precise ? magnify(box) : null;
      if (calm()) {
        box.dataset.state = "built";
        return () => release?.();
      }
      const shade = { value: 0 };
      let view: View | null = null;
      let decoded = false;
      const paint = () => {
        view?.draw(shade.value);
        const settled = decoded || box.dataset.gl === "off";
        const state = shade.value >= 1 && settled ? "built" : "drawn";
        if (box.dataset.state !== state) box.dataset.state = state;
        if (box.dataset.gl === "off") photo.style.clipPath = `inset(${(1 - shade.value) * 100}% 0% 0% 0%)`;
      };
      const timeline = gsap.timeline({ paused: true, defaults: { ease: "none" }, onUpdate: paint });
      const plans = box.querySelectorAll<SVGPathElement>(".construct-plan path");
      const lines = box.querySelectorAll<SVGPathElement>(".construct-line path");
      let at = 0;
      if (plans.length) {
        plot(timeline, plans, 0, 1);
        at = 1.25;
      }
      if (lines.length) {
        timeline.fromTo(".construct-line", { clipPath: closed }, { clipPath: open, duration: 0.3 }, at);
        plot(timeline, lines, at + 0.2, 1);
        at += 1.45;
      }
      if (at > 0) {
        timeline.fromTo(hatch, { clipPath: closed }, { clipPath: open, duration: 0.45 }, at);
        at += 0.55;
      } else {
        gsap.set(hatch, { clipPath: open });
      }
      timeline.fromTo(shade, { value: 0 }, { value: 1, duration: 1.5 }, at);
      timeline.progress(0);
      paint();
      attach(box, (progress) => timeline.progress(progress));

      const watcher = new IntersectionObserver(
        ([entry]) => {
          if (entry.isIntersecting && !view && canvas) {
            view = engrave(canvas, photo, palette);
            if (!view) box.dataset.gl = "off";
            else
              view.ready.then(() => {
                decoded = true;
                paint();
              });
          } else if (!entry.isIntersecting && view && canvas) {
            view.destroy();
            view = null;
            decoded = false;
            const fresh = canvas.cloneNode() as HTMLCanvasElement;
            canvas.replaceWith(fresh);
            canvas = fresh;
          }
        },
        { rootMargin: "60% 60% 60% 60%" },
      );
      watcher.observe(box);
      const observer = new ResizeObserver(() => view?.resize());
      observer.observe(box);

      if (mode === "scroll") {
        gsap.to(timeline, { progress: 1, ease: "none", scrollTrigger: { trigger: box, start, end: end ?? landing(box), scrub: 0.4 } });
      }
      if (mode === "intro") {
        gsap.to(timeline, { progress: 1, duration, ease: glide, delay: 0.2 });
      }
      return () => {
        watcher.disconnect();
        observer.disconnect();
        view?.destroy();
        release?.();
      };
    },
    { scope: root },
  );

  return (
    <div
      ref={root}
      className={`construct construct-${shape} ${className ?? ""}`}
      data-state="drawn"
      data-lens={lens && drawing ? "" : undefined}
    >
      {plan && <div className="construct-layer construct-plan sketch" aria-hidden="true" dangerouslySetInnerHTML={{ __html: plan }} />}
      {drawing && (
        <div className="construct-layer construct-line sketch" aria-hidden="true" dangerouslySetInnerHTML={{ __html: drawing }} />
      )}
      <div className="construct-layer construct-hatch" aria-hidden="true">
        <canvas />
      </div>
      <Picture name={name} alt={alt} shape={shape} sizes={sizes} eager={eager} className="construct-layer construct-photo" />
    </div>
  );
}
