"use client";

import { useRef } from "react";
import { Drawn } from "@/components/Drawn";
import { Picture } from "@/components/Picture";
import { engrave, type View } from "@/lib/engrave";
import { calm, even, gsap, settle, useGSAP } from "@/lib/motion";
import { arriving } from "@/lib/transition";

type Props = {
  title: string;
  meta: string[];
  name: string;
  alt: string;
  plan?: string;
  drawing?: string;
  dark?: boolean;
};

const palette = { ink: "#b3361c", paper: "#eee8dd" };
let first = true;

function pad(value: number) {
  return String(Math.round(value * 100)).padStart(3, "0");
}

function brush(stage: HTMLElement) {
  const mask = document.createElement("canvas");
  const context = mask.getContext("2d");
  const point = { x: 0, y: 0, active: false };
  let energy = 0;
  const size = () => {
    mask.width = 200;
    mask.height = Math.max(1, Math.round((200 * stage.clientHeight) / Math.max(1, stage.clientWidth)));
    context?.clearRect(0, 0, mask.width, mask.height);
  };
  size();
  const move = (event: PointerEvent) => {
    if (event.pointerType !== "mouse") return;
    const box = stage.getBoundingClientRect();
    point.x = ((event.clientX - box.left) / box.width) * mask.width;
    point.y = ((event.clientY - box.top) / box.height) * mask.height;
    point.active = true;
    energy = 1;
  };
  const leave = () => {
    point.active = false;
  };
  stage.addEventListener("pointermove", move);
  stage.addEventListener("pointerleave", leave);
  const step = () => {
    if (!context || energy <= 0.002) return false;
    context.globalCompositeOperation = "source-over";
    context.fillStyle = "rgba(0, 0, 0, 0.045)";
    context.fillRect(0, 0, mask.width, mask.height);
    if (point.active) {
      const radius = mask.width * 0.09;
      const glow = context.createRadialGradient(point.x, point.y, 0, point.x, point.y, radius);
      glow.addColorStop(0, "rgba(255, 255, 255, 0.5)");
      glow.addColorStop(1, "rgba(255, 255, 255, 0)");
      context.globalCompositeOperation = "lighter";
      context.fillStyle = glow;
      context.fillRect(point.x - radius, point.y - radius, radius * 2, radius * 2);
    } else {
      energy *= 0.965;
    }
    return true;
  };
  return {
    mask,
    step,
    size,
    destroy: () => {
      stage.removeEventListener("pointermove", move);
      stage.removeEventListener("pointerleave", leave);
    },
  };
}

export function Opening({ title, meta, name, alt, plan, drawing, dark }: Props) {
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const section = root.current;
      const stage = section?.querySelector<HTMLElement>(".opening-stage");
      const holder = section?.querySelector<HTMLElement>(".opening-canvas");
      const photo = section?.querySelector<HTMLImageElement>(".opening-photo");
      const counter = section?.querySelector<HTMLElement>(".opening-count");
      const word = section?.querySelector<HTMLElement>(".opening-title .drawn");
      if (!section || !stage || !holder || !photo || !counter || !word) return;
      const plans = section.querySelectorAll<SVGPathElement>(".opening-plan path");
      const lines = section.querySelectorAll<SVGPathElement>(".opening-line path");
      const state = { build: 0, cover: 0 };
      if (calm()) {
        stage.dataset.state = "built";
        gsap.set(word, { "--fill": 1 });
        return;
      }
      const canvas = document.createElement("canvas");
      holder.append(canvas);
      const view: View | null = engrave(canvas, photo, palette);
      let decoded = false;
      const paint = () => {
        view?.draw(state.build, state.cover);
        const built = state.build >= 1 && (decoded || !view);
        const next = built ? "built" : "drawn";
        if (stage.dataset.state !== next) stage.dataset.state = next;
        if (!view) photo.style.clipPath = `inset(${(1 - state.build) * 100}% 0% 0% 0%)`;
      };
      if (!view) stage.dataset.gl = "off";
      else
        view.ready.then(() => {
          decoded = true;
          paint();
        });
      paint();
      const touch = brush(stage);
      const tick = () => {
        if (view && touch.step()) view.paint(touch.mask);
      };
      const observer = new ResizeObserver(() => {
        touch.size();
        view?.resize();
      });
      observer.observe(stage);

      const span = first ? 1 : 0.55;
      const count = { value: 0 };
      const intro = gsap.timeline({
        delay: arriving() ? 0.75 : 0.15,
        defaults: { ease: "none" },
        onComplete: () => {
          stage.dataset.done = "true";
          first = false;
          gsap.ticker.add(tick);
        },
      });
      if (plans.length) {
        intro.fromTo(plans, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.4 * span, ease: even, stagger: { amount: 0.5 * span } }, 0);
        intro.to(".opening-plan", { clipPath: "inset(0% 0% 100% 0%)", duration: 0.5 * span, ease: settle }, 1.75 * span);
      }
      const at = plans.length ? 1.9 * span : 0;
      if (lines.length) {
        intro.fromTo(lines, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.5 * span, ease: even, stagger: { amount: 0.7 * span } }, at);
      }
      intro.fromTo(word, { clipPath: "inset(130% -3% -30% -3%)" }, { clipPath: "inset(-30% -3% -30% -3%)", duration: 0.9 * span, ease: settle }, Math.max(0, at - 0.1));
      intro.fromTo(word, { "--fill": 0 }, { "--fill": 1, duration: 1.1 * span, ease: settle }, at + 1.4 * span);
      intro.to(count, { value: 1, duration: at + 1.9 * span, onUpdate: () => (counter.textContent = pad(count.value)) }, 0);

      const scroll = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: { trigger: section, start: "top top", end: "bottom bottom", scrub: 0.8 },
      });
      scroll.fromTo(".opening-title", { clipPath: "inset(-30% -3% -30% -3%)" }, { clipPath: "inset(-30% -3% 130% -3%)", duration: 0.3 }, 0.02);
      scroll.to(".opening-meta", { autoAlpha: 0, duration: 0.1 }, 0.15);
      scroll.to(state, { cover: 1, duration: 0.4, onUpdate: paint }, 0.05);
      scroll.to(state, { build: 1, duration: 0.5, onUpdate: paint }, 0.4);
      scroll.to({}, { duration: 0.1 });

      return () => {
        gsap.ticker.remove(tick);
        touch.destroy();
        observer.disconnect();
        view?.destroy();
        canvas.remove();
      };
    },
    { scope: root },
  );

  return (
    <section ref={root} className="opening" aria-label={title} data-tone={dark ? "light" : undefined}>
      <div className="opening-stage" data-state="drawn">
        {plan && <div className="opening-plan sketch" aria-hidden="true" dangerouslySetInnerHTML={{ __html: plan }} />}
        {drawing && <div className="opening-line sketch" aria-hidden="true" dangerouslySetInnerHTML={{ __html: drawing }} />}
        <div className="opening-canvas" aria-hidden="true" />
        <Picture name={name} alt={alt} shape="wide" sizes="100vw" eager className="opening-photo" />
        <h1 className="opening-title">
          <Drawn text={title} mode="driven" />
        </h1>
        <p className="opening-meta">
          {meta.map((item) => (
            <span key={item}>{item}</span>
          ))}
          <span className="opening-hint" aria-hidden="true">
            Move across the drawing to build it
          </span>
          <span className="opening-count" aria-hidden="true">
            000
          </span>
        </p>
      </div>
    </section>
  );
}
