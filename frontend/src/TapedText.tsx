import { COLOURS } from "./MaskedText";

/** A plain piece of text, or a private value with the label that covers it. */
export type Part = string | { value: string; type: string; label: string };

export function plainText(parts: Part[]): string {
  return parts.map((part) => (typeof part === "string" ? part : part.value)).join("");
}

/** Made-up text in which tape rolls over each private value: by itself, or when you point at it. */
export function TapedText({ parts, when }: { parts: Part[]; when: "now" | "hover" }) {
  let covered = 0;
  return parts.map((part, index) => {
    if (typeof part === "string") return part;
    const delay = when === "now" ? 1000 + covered++ * 600 : covered++ * 90;
    return (
      <span key={index} className="inline-grid align-bottom whitespace-nowrap">
        <span className="col-start-1 row-start-1">{part.value}</span>
        <span
          aria-hidden
          className={`col-start-1 row-start-1 rounded-xs text-center ${when === "now" ? "tape-now" : "tape-hover"} ${COLOURS[part.type]}`}
          style={when === "now" ? { animationDelay: `${delay}ms` } : { transitionDelay: `${delay}ms` }}
        >
          {part.label}
        </span>
      </span>
    );
  });
}
