"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useRef, useState } from "react";
import { Clock } from "@/components/Clock";
import { Drawn } from "@/components/Drawn";
import { Logo } from "@/components/Logo";
import { calm, gsap, leave, settle, ScrollTrigger, useGSAP } from "@/lib/motion";
import { projects } from "@/lib/projects";
import { hold } from "@/lib/scroll";

const links = [
  { href: "/projects", label: "Projects", note: "Four buildings" },
  { href: "/studio", label: "Studio", note: "Eleven people, one table" },
  { href: "/contact", label: "Contact", note: "Write to us" },
];

const shut = "inset(100% 0% 0% 0%)";

function doorway(open: boolean) {
  const mark = document.querySelector(".header-mark .mark");
  if (!mark) return;
  const reach = Math.max(1, ScrollTrigger.maxScroll(window));
  const value = open ? 1 : 0.12 + Math.min(1, window.scrollY / reach) * 0.88;
  gsap.to(mark, { "--open": value, duration: calm() ? 0 : 0.8, ease: settle, overwrite: true });
}
const whole = "inset(0% 0% 0% 0%)";

function lock(locked: boolean) {
  document.querySelector("main")?.toggleAttribute("inert", locked);
  document.querySelector("footer")?.toggleAttribute("inert", locked);
  hold(locked);
}

export function Header() {
  const pathname = usePathname();
  const root = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);
  const keys = useRef<((event: KeyboardEvent) => void) | null>(null);

  useGSAP(
    () => {
      const mark = root.current?.querySelector<SVGElement>(".header-mark .mark");
      if (!mark) return;
      if (calm()) gsap.set(mark, { "--open": 1 });
      const trigger = ScrollTrigger.create({
        start: 0,
        end: "max",
        onUpdate: (self) => {
          if (!calm()) gsap.set(mark, { "--open": 0.12 + self.progress * 0.88 });
          const bar = root.current?.querySelector<HTMLElement>(".header");
          const away = self.direction === 1 && self.scroll() > 160;
          if (bar && bar.hasAttribute("data-away") !== away) bar.toggleAttribute("data-away", away);
        },
      });
      gsap.set(mark, { "--open": 0.12 });
      const header = root.current?.querySelector<HTMLElement>(".header");
      const zones: ScrollTrigger[] = [];
      const shade = () => header?.toggleAttribute("data-light", zones.some((item) => item.isActive));
      document.querySelectorAll<HTMLElement>("[data-tone='light']").forEach((zone) => {
        zones.push(
          ScrollTrigger.create({
            trigger: zone,
            start: zone.classList.contains("opening") ? "top -112%" : "top 48px",
            end: "bottom 48px",
            onToggle: shade,
          }),
        );
      });
      shade();
      return () => {
        trigger.kill();
        zones.forEach((zone) => zone.kill());
        header?.removeAttribute("data-light");
      };
    },
    { dependencies: [pathname], revertOnUpdate: true, scope: root },
  );

  function close(focus = true) {
    const menu = root.current?.querySelector<HTMLElement>(".menu");
    if (!menu) return;
    if (keys.current) window.removeEventListener("keydown", keys.current);
    keys.current = null;
    setOpen(false);
    lock(false);
    doorway(false);
    gsap.to(menu, {
      clipPath: "inset(0% 0% 100% 0%)",
      duration: calm() ? 0 : 0.5,
      ease: leave,
      overwrite: true,
      onComplete: () => {
        gsap.set(menu, { visibility: "hidden", clipPath: shut });
      },
    });
    if (focus) root.current?.querySelector<HTMLElement>(".header-toggle")?.focus();
  }

  function show() {
    const menu = root.current?.querySelector<HTMLElement>(".menu");
    if (!menu) return;
    setOpen(true);
    lock(true);
    doorway(true);
    keys.current = (event: KeyboardEvent) => {
      if (event.key === "Escape") close();
    };
    window.addEventListener("keydown", keys.current);
    const items = menu.querySelectorAll(".menu-link, .menu-side li, .menu-base p");
    const timeline = gsap.timeline();
    timeline.set(menu, { visibility: "visible" });
    if (calm()) {
      timeline.set(menu, { clipPath: whole });
    } else {
      timeline.fromTo(menu, { clipPath: shut }, { clipPath: whole, duration: 0.8, ease: settle });
      timeline.fromTo(
        items,
        { clipPath: "inset(130% -3% -30% -3%)" },
        { clipPath: "inset(-30% -3% -30% -3%)", duration: 0.7, ease: settle, stagger: (index) => [0, 0.07, 0.15, 0.25, 0.3, 0.36, 0.43, 0.5, 0.55][index] ?? 0.55 },
        0.3,
      );
    }
    timeline.call(() => menu.querySelector<HTMLElement>(".menu-link")?.focus());
  }

  return (
    <div ref={root}>
      <header className="header" data-open={open || undefined}>
        <Link href="/" className="header-mark" aria-label="Ctrl Build, home" onClick={() => open && close(false)}>
          <Logo open={0.12} />
        </Link>
        <p className="header-time">
          Paris <Clock />
        </p>
        <button
          type="button"
          className="header-toggle"
          aria-expanded={open}
          aria-controls="menu"
          aria-label={open ? "Close menu" : "Open menu"}
          onClick={() => (open ? close() : show())}
        >
          <span className="toggle-line" />
          <span className="toggle-line" />
        </button>
      </header>
      <div id="menu" className="menu" inert={!open} data-lenis-prevent="">
        <nav className="menu-main" aria-label="Main">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="menu-link"
              aria-current={pathname.startsWith(link.href) ? "page" : undefined}
              onClick={() => close(false)}
            >
              <Drawn text={link.label} mode="hover" />
              <span className="menu-note">{link.note}</span>
            </Link>
          ))}
        </nav>
        <div className="menu-side">
          <p className="menu-heading">Projects</p>
          <ul>
            {projects.map((project) => (
              <li key={project.slug}>
                <Link href={`/projects/${project.slug}`} onClick={() => close(false)}>
                  <span>{project.name}</span>
                  <span>
                    {project.place}, {project.year}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </div>
        <div className="menu-base">
          <p>
            12 rue des Arquebusiers
            <br />
            75003 Paris
          </p>
          <p>
            <a href="mailto:studio@ctrl-build.com">studio@ctrl-build.com</a>
            <br />
            +33 1 84 60 21 90
          </p>
        </div>
      </div>
    </div>
  );
}
