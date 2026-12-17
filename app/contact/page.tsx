import type { Metadata } from "next";
import { Opening } from "@/components/Opening";
import { drawing } from "@/lib/drawings";
import { page } from "@/lib/site";

export const metadata: Metadata = page({
  title: "Contact",
  description:
    "Write to Ctrl Build about a new project, a visit to the studio in Paris or joining the team. We reply to every letter within a week.",
  path: "/contact",
  image: "contact",
  alt: "Sennhof Baths by Ctrl Build, a stone hall lit through slots in the roof",
});

const notes = [
  { title: "Studio", text: "12 rue des Arquebusiers, 75003 Paris. +33 1 84 60 21 90. Visits by appointment." },
  { title: "New projects", text: "Tell us about the site, the brief and the timing. We reply to every letter within a week." },
  { title: "Joining", text: "We look for architects and model makers twice a year. Send a short portfolio to the same address." },
  { title: "Press", text: "Drawings and images are available on request for publication." },
];

export default function Contact() {
  return (
    <div className="contact">
      <Opening
        title="Write to us"
        meta={["New projects, visits and roles", "We reply within a week"]}
        name="sennhof-hero"
        alt="Sennhof Baths, a stone bath hall with light falling through roof slots into steam"
        drawing={drawing("sennhof-hero")}
        dark
      />
      <section className="letter" aria-label="Contact details">
        <a className="letter-mail link" href="mailto:studio@ctrl-build.com">
          studio@ctrl-build.com
        </a>
        <dl className="letter-notes">
          {notes.map((note) => (
            <div key={note.title}>
              <dt>{note.title}</dt>
              <dd>{note.text}</dd>
            </div>
          ))}
        </dl>
      </section>
    </div>
  );
}
