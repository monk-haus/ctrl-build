"use client";

import { useSyncExternalStore } from "react";

const format = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Paris", hour: "2-digit", minute: "2-digit" });

function subscribe(change: () => void) {
  const timer = window.setInterval(change, 15000);
  return () => window.clearInterval(timer);
}

export function Clock() {
  const time = useSyncExternalStore(subscribe, () => format.format(new Date()), () => "");
  return <span className="clock">{time || "00:00"}</span>;
}
