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

/** Text as the AI saw it, with each label on its own colour of tape. */
export function MaskedText({ text }: { text: string }) {
  return splitLabels(text).map((piece, index) =>
    piece.type ? (
      <span
        key={index}
        className={`rounded-xs px-1 py-0.5 whitespace-nowrap ${COLOURS[piece.type] ?? "bg-tape-other"}`}
      >
        {piece.text}
      </span>
    ) : (
      piece.text
    ),
  );
}
