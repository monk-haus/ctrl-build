import Link from "next/link";
import { Construct } from "@/components/Construct";
import { Drawn } from "@/components/Drawn";
import { Opening } from "@/components/Opening";
import { Statement } from "@/components/Statement";
import { Works } from "@/components/Works";
import { drawing, plan } from "@/lib/drawings";
import { works } from "@/lib/works";

const statement =
  "We draw every building by hand until it can stand on its own. Only then do we build it, in stone, timber and the light of one particular place.";

export default function Home() {
  return (
    <>
      <Opening
        title="Drawn before built"
        meta={["Ctrl Build, architecture and interiors in Paris", "Casa Alba, Menorca, 2026"]}
        name="alba-hero"
        alt="Casa Alba, a low travertine house beside an infinity pool that meets the sea"
        plan={plan("alba-plan")}
        drawing={drawing("alba-hero")}
      />
      <Statement
        text={statement}
        note="Casa Alba, the underside of the upper bar in Roman travertine."
        name="alba-stone"
        alt="Looking up at the travertine underside of the upper bar of Casa Alba"
      />
      <Works works={works()} />
      <section className="atelier" aria-label="The studio">
        <h2 className="atelier-title">
          <Drawn text="One long table" />
        </h2>
        <Construct
          name="atelier-wide"
          alt="The studio workshop, a long oak table of white card models under north light"
          shape="wide"
          drawing={drawing("atelier-wide")}
          start="top 85%"
          end="center 40%"
          className="atelier-picture"
        />
        <div className="atelier-text">
          <p>
            Eleven people in the Marais. Every project is worked out in card and timber at the long table, and stays there
            until the building is finished.
          </p>
          <Link href="/studio" className="link">
            Inside the studio
          </Link>
        </div>
      </section>
    </>
  );
}
