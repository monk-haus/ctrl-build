export type Shape = "wide" | "frame" | "tall";

type Props = {
  name: string;
  alt: string;
  shape?: Shape;
  sizes?: string;
  eager?: boolean;
  className?: string;
};

const focus: Record<string, string> = {
  "alba-hero": "90% 50%",
  "vavin-wide": "45% 50%",
  "marren-hero": "50% 50%",
  "sennhof-hero": "62% 50%",
  "atelier-wide": "35% 50%",
};

function source(name: string, size: "small" | "large" = "small") {
  return `/images/renders/${name}-${size}.webp`;
}

export function Picture({ name, alt, shape = "frame", sizes = "100vw", eager = false, className }: Props) {
  const tall = shape === "tall";
  return (
    <img
      className={className}
      src={source(name, "large")}
      srcSet={`${source(name)} ${tall ? 600 : 1200}w, ${source(name, "large")} ${tall ? 1200 : 2400}w`}
      sizes={sizes}
      alt={alt}
      width={tall ? 1200 : 2400}
      height={tall ? 1500 : 1350}
      loading={eager ? "eager" : "lazy"}
      fetchPriority={eager ? "high" : "auto"}
      decoding="async"
      draggable={false}
      style={focus[name] ? { objectPosition: focus[name] } : undefined}
    />
  );
}
