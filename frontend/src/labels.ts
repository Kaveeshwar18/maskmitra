/** Finds the labels in masked text, such as [PHONE_1] or [REMOVED_PASSWORD]. */

export type Piece = { text: string; type: string | null };

const LABEL = /(\[[A-Z]+_[0-9]+\]|\[REMOVED_[A-Z_]+\])/;

/** Cuts text into plain pieces (type null) and labels (type "PHONE", "REMOVED" and so on). */
export function splitLabels(text: string): Piece[] {
  // Splitting with a group in round brackets keeps the labels: every second piece is one.
  return text
    .split(LABEL)
    .map((piece, index) => ({
      text: piece,
      type: index % 2 === 1 ? piece.slice(1, piece.indexOf("_")) : null,
    }))
    .filter((piece) => piece.text !== "");
}
