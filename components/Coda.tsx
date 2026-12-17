"use client";

import { usePathname } from "next/navigation";
import { Drawn } from "@/components/Drawn";

export function Coda() {
  const pathname = usePathname();
  if (pathname.startsWith("/contact")) return null;

  return (
    <div className="coda">
      <p className="coda-title">
        <Drawn text="Begin with a line" start="top 95%" end="bottom 98%" />
      </p>
      <a className="coda-mail link" href="mailto:studio@ctrl-build.com">
        studio@ctrl-build.com
      </a>
    </div>
  );
}
