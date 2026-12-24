import type { Piece } from "./labels";

// The names are written out in full, because Tailwind only creates the classes it can read here.
export const COLOURS: Record<string, string> = {
  AADHAAR: "bg-type-aadhaar text-ink",
  PAN: "bg-type-pan text-ink",
  PHONE: "bg-type-phone text-ink",
  EMAIL: "bg-type-email text-ink",
  UPI: "bg-type-upi text-ink",
  IFSC: "bg-type-ifsc text-ink",
  NAME: "bg-type-name text-ink",
  ADDRESS: "bg-type-address text-ink",
  REMOVED: "bg-ink text-panel", // black, because this value is gone for good
  API_KEY: "bg-ink text-panel",
  PASSWORD: "bg-ink text-panel",
};

type Props = {
  pieces: Piece[];
  hot?: string | null; // the label that somebody points at
  onHot?: (label: string | null) => void;
  arriving?: boolean; // lets the marks appear one after the other
};

/** Text in which every private value, or its label, stands in the colour of its type. */
export function Marked({ pieces, hot, onHot, arriving }: Props) {
  let marks = 0;
  return pieces.map((piece, index) => {
    if (!piece.type) return piece.text;
    const label = piece.label ?? piece.text;
    const colour = COLOURS[piece.type] ?? "bg-type-other text-ink";
    const wrap = piece.text.length > 24 ? "" : "whitespace-nowrap"; // only a long address may break
    return (
      <span
        key={index}
        onPointerEnter={() => onHot?.(label)}
        onPointerLeave={() => onHot?.(null)}
        // After some marks the rest come together, so a long message does not keep you waiting.
        style={arriving ? { animationDelay: `${Math.min(marks++, 8) * 120}ms` } : undefined}
        className={`mark ${colour} ${wrap} ${arriving ? "cover" : ""} ${hot === label ? "is-hot" : ""}`}
      >
        {/* Labels look like code. Their own element keeps every mark, and so every line, equally tall. */}
        {piece.label ? piece.text : <span className="font-mono text-[0.9em] leading-none">{piece.text}</span>}
      </span>
    );
  });
}
