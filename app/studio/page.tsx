import type { Metadata } from "next";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import { Opening } from "@/components/Opening";
import { Statement } from "@/components/Statement";
import { drawing } from "@/lib/drawings";
import { page } from "@/lib/site";

export const metadata: Metadata = page({
  title: "Studio",
  description:
    "Inside Ctrl Build, a concept architecture studio of eleven people in Paris: one long table, models in card and timber, and what we believe.",
  path: "/studio",
  image: "studio",
  alt: "The Ctrl Build atelier, with one long table of card and timber models",
});

const beliefs = [
  {
    title: "One material",
    text: "We choose a single main material for each building and follow it from the ground to the roof and indoors. It keeps the work calm, and it ages as one thing.",
  },
  {
    title: "Light first",
    text: "We draw where the sun falls before we draw walls. Every room is planned around the hour it is used and the light it gets at that hour.",
  },
  {
    title: "Models you can hold",
    text: "Every project is worked out in card and timber at the long table. Clients see the building in their hands long before they see an image.",
  },
];

const people = [
  { name: "Inès Aubert", role: "Founding partner" },
  { name: "Tomas Lind", role: "Founding partner" },
  { name: "Clara Moreau", role: "Associate, interiors" },
  { name: "Joon Park", role: "Associate, public work" },
  { name: "Elena Rossi", role: "Architect" },
  { name: "Matthieu Garnier", role: "Architect" },
  { name: "Sara Holm", role: "Architect" },
  { name: "Yusuf Kaya", role: "Model maker" },
];

export default function Studio() {
  return (
    <div className="studio">
      <Opening
        title="Studio"
        meta={["Founded in Paris, 2016", "Eleven people at one long table"]}
        name="atelier-wide"
        alt="The studio workshop, a long oak table of white card models under north light"
        drawing={drawing("atelier-wide")}
      />
      <Statement
        text="We are eleven people working on houses, apartments and a small number of public buildings, mostly in Europe and always with local builders."
        note="Card massing models at one to two hundred, on the long table."
        name="atelier-model"
        alt="White card massing models on an oak base"
      />
      <section className="beliefs" aria-label="How we work">
        {beliefs.map((belief) => (
          <div key={belief.title} className="belief">
            <h2 className="belief-title">
              <Drawn text={belief.title} />
            </h2>
            <p>{belief.text}</p>
          </div>
        ))}
      </section>
      <section className="model" aria-label="The models">
        <Construct
          name="atelier-model"
          alt="White card massing models on an oak base"
          shape="wide"
          drawing={drawing("atelier-model")}
          sizes="(min-width: 900px) 66vw, 100vw"
          className="model-picture"
        />
        <p>
          The long table holds every project we have open. Models are cut from white card at one to two hundred, then in
          timber at one to fifty, and they stay on the table until the building is finished.
        </p>
      </section>
      <section className="people" aria-label="People">
        <h2 className="people-title">
          <Drawn text="People" />
        </h2>
        <ul>
          {people.map((person) => (
            <li key={person.name}>
              <span>{person.name}</span>
              <span>{person.role}</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
