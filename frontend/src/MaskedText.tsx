import { splitLabels } from "./labels";

// The names are written out in full, because Tailwind only creates the classes it can read here.
export const COLOURS: Record<string, string> = {
  AADHAAR: "bg-tape-aadhaar",
  PAN: "bg-tape-pan",
  PHONE: "bg-tape-phone",
  EMAIL: "bg-tape-email",
  UPI: "bg-tape-upi",
  IFSC: "bg-tape-ifsc",
  NAME: "bg-tape-name",
  ADDRESS: "bg-tape-address",
  REMOVED: "bg-ink text-paper", // a black strip, because this value is gone for good
  API_KEY: "bg-ink text-paper",
  PASSWORD: "bg-ink text-paper",
};

/** Text as the AI saw it. The labels are stuck on one after the other, each in its own colour. */
export function MaskedText({ text }: { text: string }) {
  let labels = 0;
  return splitLabels(text).map((piece, index) =>
    piece.type ? (
      <span
        key={index}
        className={`tape-now rounded-xs px-1 py-0.5 whitespace-nowrap ${COLOURS[piece.type] ?? "bg-tape-other"}`}
        // After some labels the rest come together, so a long message does not keep you waiting.
        style={{ animationDelay: `${Math.min(labels++, 8) * 120}ms` }}
      >
        {piece.text}
      </span>
    ) : (
      piece.text
    ),
  );
}
