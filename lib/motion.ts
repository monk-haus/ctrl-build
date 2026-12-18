"use client";

import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { CustomEase } from "gsap/CustomEase";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger, CustomEase, useGSAP);

export const settle = CustomEase.create("settle", "M0,0 C0.62,0.02 0.16,1 1,1");
export const even = CustomEase.create("even", "M0,0 C0.42,0 0.6,1 1,1");
export const leave = CustomEase.create("leave", "M0,0 C0.55,0 0.85,0.45 1,1");
export const glide = CustomEase.create("glide", "M0,0 C0.3,0.1 0.1,1 1,1");

export function calm() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function landing(element: Element) {
  return () => (element.getBoundingClientRect().height > window.innerHeight * 0.92 ? "top 4%" : "bottom 104%");
}

export { gsap, ScrollTrigger, useGSAP };
