import type { Shape } from "@/components/Picture";

export type Picture = {
  name: string;
  alt: string;
  shape?: Shape;
};

export type Material = {
  name: string;
  note: string;
  sample: string;
};

export type Project = {
  slug: string;
  name: string;
  place: string;
  country: string;
  year: string;
  type: string;
  area: string;
  status: string;
  tone: string;
  contrast: "ink" | "light";
  plan: string;
  cut: string;
  section: string;
  through: string;
  site: string;
  facing: string;
  summary: string;
  story: string[];
  materials: Material[];
  cover: Picture;
  pictures: Picture[];
};

export const projects: Project[] = [
  {
    slug: "casa-alba",
    name: "Casa Alba",
    place: "Cala Morell",
    country: "Menorca",
    year: "2026",
    type: "House",
    area: "410 m²",
    status: "Completed",
    tone: "#b9a58c",
    plan: "alba-plan",
    cut: "1.2",
    section: "alba-section",
    through: "the living bar and the bedrooms above",
    site: "40.0526° N, 3.9946° E",
    facing: "Living rooms open north-west to the sea",
    contrast: "ink",
    summary: "Two travertine bars set on a headland, with a pool that runs out to the sea.",
    story: [
      "The site is a shelf of limestone above the water, open to wind from the north and sun from the south. We kept the house low and long, so it reads as part of the ground rather than something placed on it.",
      "The lower bar holds the living spaces and opens fully onto the terrace. The upper bar sits across it, turned slightly, and carries the bedrooms out toward the view. Between them, a shaded loggia catches the breeze in summer.",
      "Everything is built from one stone. The same Roman travertine runs from the terrace into the house, up the walls and into the kitchen, cut thicker outside and honed inside. Frames are bronze, left to darken with the salt.",
    ],
    materials: [
      { name: "Roman travertine, vein cut", note: "Terrace and outer walls, cut thick and left unfilled", sample: "alba-travertine" },
      { name: "Roman travertine, honed", note: "Floors, walls and kitchen inside, cross cut and filled", sample: "alba-honed" },
      { name: "Bronze", note: "Window frames, left to darken with the salt", sample: "alba-bronze" },
    ],
    cover: { name: "alba-hero", alt: "A low travertine house beside an infinity pool that meets the sea at golden hour" },
    pictures: [
      { name: "alba-terrace", alt: "Travertine terrace with bronze loungers along the pool", shape: "wide" },
      { name: "alba-pool", alt: "The infinity edge of the pool meeting the horizon", shape: "tall" },
      { name: "alba-inside", alt: "Living room with a bouclé sofa, travertine floor and full-height glazing" },
      { name: "alba-stone", alt: "Looking up at the travertine underside of the upper bar", shape: "tall" },
      { name: "alba-bedroom", alt: "Upper bedroom opening along its whole length to the sea", shape: "wide" },
      { name: "alba-detail", alt: "Corner of the upper bar where travertine meets a bronze window frame" },
      { name: "alba-dusk", alt: "The house at dusk with warm light inside, reflected in the pool", shape: "wide" },
    ],
  },
  {
    slug: "appartement-vavin",
    name: "Appartement Vavin",
    place: "Paris",
    country: "France",
    year: "2025",
    type: "Interior",
    area: "140 m²",
    status: "Completed",
    tone: "#a89176",
    plan: "vavin-plan",
    cut: "1.0",
    section: "vavin-section",
    through: "the salon, looking toward the fireplace",
    site: "48.8432° N, 2.3297° E",
    facing: "Street rooms face south-east",
    contrast: "ink",
    summary: "A Haussmann apartment on rue Vavin, returned to its proportions and furnished in oak and wool.",
    story: [
      "Over a century the apartment had been divided into small rooms and lowered ceilings. We took it back to the original plan: an enfilade of three rooms facing the street, each with two tall windows and a fireplace.",
      "The cornices and panelling were repaired by hand and painted a single warm white. The oak floor was relaid in herringbone from the reclaimed boards, with new oak only where the old could not be saved.",
      "Furniture was drawn for the rooms. A curved sofa follows the line of the windows, and a fluted walnut table sits by the fire. The rest is linen, wool and morning light.",
    ],
    materials: [
      { name: "Oak herringbone", note: "The floor, relaid from the reclaimed boards", sample: "vavin-oak" },
      { name: "Walnut", note: "The fluted table by the fire, oiled by hand", sample: "vavin-walnut" },
      { name: "Wool", note: "The curved sofa and the window seats", sample: "vavin-wool" },
    ],
    cover: { name: "vavin-wide", alt: "A Parisian salon with herringbone oak floor, tall French windows and a curved sofa" },
    pictures: [
      { name: "vavin-windows", alt: "Two French windows with linen curtains and iron balconies", shape: "wide" },
      { name: "vavin-curtain", alt: "Linen curtain lit by the window, the street beyond", shape: "tall" },
      { name: "vavin-detail", alt: "Ceramic vases on a travertine table in soft daylight" },
      { name: "vavin-floor", alt: "Morning sun across the herringbone oak floor", shape: "tall" },
      { name: "vavin-mantel", alt: "Marble fireplace with a tall mirror above it", shape: "wide" },
    ],
  },
  {
    slug: "marren-library",
    name: "Marren Library",
    place: "Aarhus",
    country: "Denmark",
    year: "2027",
    type: "Public",
    area: "3,200 m²",
    status: "In construction",
    tone: "#8f8b84",
    plan: "marren-plan",
    cut: "1.5",
    section: "marren-section",
    through: "the reading room and the glazed ground floor",
    site: "56.1572° N, 10.2107° E",
    facing: "Reading room lit from a north slot",
    contrast: "light",
    summary: "A board-formed concrete reading room lifted over a glass ground floor and a still pool.",
    story: [
      "The library sits at the edge of a new square. We gave the square a pool rather than a forecourt, so the building is seen twice, once in concrete and once in water.",
      "The ground floor is fully glazed and open to the street, with the lending desk, a café and the children's library. Above, the reading room is a single heavy volume lit from a long slot that runs the length of the building.",
      "The concrete was cast against rough-sawn spruce, and the grain of the boards stays in the wall. Inside, the ceiling and shelves are oak, so the building is warm wherever you can touch it.",
    ],
    materials: [
      { name: "Board-formed concrete", note: "Cast against rough-sawn spruce and left as struck", sample: "marren-concrete" },
      { name: "White oak", note: "Ceiling and shelves, wherever a hand can reach", sample: "marren-oak" },
      { name: "Spruce boards", note: "The formwork that gave the concrete its grain", sample: "marren-spruce" },
    ],
    cover: { name: "marren-hero", alt: "A concrete library at dusk, its glazed ground floor reflected in a pool" },
    pictures: [
      { name: "marren-hall", alt: "Reading hall with oak ceiling, open shelves and table lamps", shape: "wide" },
      { name: "marren-fins", alt: "Bronze fins of the glazed ground floor under the concrete volume", shape: "tall" },
      { name: "marren-corner", alt: "Corner of the board-formed concrete volume against the sky" },
      { name: "marren-stacks", alt: "Oak shelving running the length of the reading room", shape: "tall" },
      { name: "marren-desk", alt: "A reading table and lamp at dusk", shape: "wide" },
      { name: "marren-pool", alt: "The library seen across its pool from the square", shape: "tall" },
    ],
  },
  {
    slug: "sennhof-baths",
    name: "Sennhof Baths",
    place: "Graubünden",
    country: "Switzerland",
    year: "2028",
    type: "Wellness",
    area: "1,850 m²",
    status: "Competition, first prize",
    tone: "#6f6a62",
    plan: "sennhof-plan",
    cut: "1.5",
    section: "sennhof-section",
    through: "the main hall and the roof slots",
    site: "46.6560° N, 9.5780° E",
    facing: "The one opening faces east, up the valley",
    contrast: "light",
    summary: "Thermal baths cut into a hillside, built from layered gneiss and lit through slots in the roof.",
    story: [
      "The baths are set into the slope below the village, so from above they are only a stone roof in the meadow. Thin slots in that roof bring the light down in blades that move through the day.",
      "The walls are laid from gneiss quarried a few kilometres up the valley, in courses of varying height. Water runs over the stone in the main hall and collects in a single deep pool.",
      "At the far end, one opening frames the mountain. It is the only view in the building, and you reach it by swimming.",
    ],
    materials: [
      { name: "Valley gneiss", note: "Walls laid in courses of varying height", sample: "sennhof-gneiss" },
      { name: "Gneiss, wet", note: "The hall floor, where water runs over the stone", sample: "sennhof-wet" },
      { name: "Larch", note: "Benches along the pool, left untreated", sample: "sennhof-larch" },
    ],
    cover: { name: "sennhof-hero", alt: "A stone bath hall with light falling through roof slots into steam" },
    pictures: [
      { name: "sennhof-water", alt: "Still water at the edge of the pool, low view across the hall", shape: "wide" },
      { name: "sennhof-roof", alt: "Looking up into the roof slots and the light they let in", shape: "tall" },
      { name: "sennhof-shafts", alt: "Blades of daylight crossing the gneiss walls" },
      { name: "sennhof-opening", alt: "The single opening at the end of the hall, framing the mountain", shape: "tall" },
      { name: "sennhof-bench", alt: "A stone bench along the wall in the steam", shape: "wide" },
    ],
  },
];

export function findProject(slug: string) {
  return projects.find((project) => project.slug === slug);
}

export function nextProject(slug: string) {
  const index = projects.findIndex((project) => project.slug === slug);
  return projects[(index + 1) % projects.length];
}
