import Link from "next/link";
import { Clock } from "@/components/Clock";
import { Coda } from "@/components/Coda";
import { Logo } from "@/components/Logo";

export function Footer() {
  return (
    <footer className="footer" data-tone="light">
      <Coda />
      <div className="footer-base">
        <Logo className="footer-mark" />
        <nav className="footer-nav" aria-label="Footer">
          <Link href="/projects">Projects</Link>
          <Link href="/studio">Studio</Link>
          <Link href="/contact">Contact</Link>
        </nav>
        <p className="footer-place">
          12 rue des Arquebusiers
          <br />
          75003 Paris, <Clock />
        </p>
        <p className="footer-reach">
          <a href="mailto:studio@ctrl-build.com">studio@ctrl-build.com</a>
          <br />
          +33 1 84 60 21 90
        </p>
        <p className="footer-note">
          A concept studio. The practice, its projects and its people are imagined. Every drawing and image was made in
          Blender.
        </p>
        <p className="footer-end">
          <Link href="/credits">Credits</Link>
          <span>
            Site by{" "}
            <a href="https://departmentofminordetail.com" target="_blank" rel="noopener">
              Department of Minor Detail
            </a>
          </span>
        </p>
      </div>
    </footer>
  );
}
