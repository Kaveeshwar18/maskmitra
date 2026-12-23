import { COLOURS } from "./MaskedText";

/** A plain piece of text, or a private value with the label that covers it. */
export type Part = string | { value: string; type: string; label: string };

export function plainText(parts: Part[]): string {
  return parts.map((part) => (typeof part === "string" ? part : part.value)).join("");
}

/** Made-up text in which tape rolls over each private value when you point at it. */
export function TapedText({ parts }: { parts: Part[] }) {
  return parts.map((part, index) =>
    typeof part === "string" ? (
      part
    ) : (
      <span key={index} className="inline-grid align-bottom whitespace-nowrap">
        <span className="col-start-1 row-start-1">{part.value}</span>
        <span
          aria-hidden
          className={`tape-hover col-start-1 row-start-1 rounded-xs text-center ${COLOURS[part.type]}`}
          style={{ transitionDelay: `${index * 50}ms` }}
        >
          {part.label}
        </span>
      </span>
    ),
  );
}
