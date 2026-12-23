/** Finds the labels in masked text, such as [PHONE_1] or [REMOVED_PASSWORD], and the values behind them. */

/** "type" is set for a label, and for a value that a label stands for. A value also names its label. */
export type Piece = { text: string; type: string | null; label?: string };

/** A private value, and the label that stands for it on the AI's side. */
export type Pair = { value: string; label: string; type: string };

const LABEL = /(\[[A-Z]+_[0-9]+\]|\[REMOVED_[A-Z_]+\])/;

/** Cuts text into plain pieces (type null) and labels (type "PHONE", "REMOVED" and so on). */
export function splitLabels(text: string): Piece[] {
  // Splitting with a group in round brackets keeps the labels: every second piece is one.
  return text
    .split(LABEL)
    .map((piece, index) => ({ text: piece, type: index % 2 === 1 ? typeOf(piece) : null }))
    .filter((piece) => piece.text !== "");
}

/** How many different labels stand in these texts. */
export function countLabels(texts: string[]): number {
  const labels = texts.flatMap(splitLabels).filter((piece) => piece.type);
  return new Set(labels.map((piece) => piece.text)).size;
}

/**
 * Finds which value each label stands for, by laying the typed and the masked text side by side.
 * If they do not fit, or could fit in more than one way, there are no pairs: a wrong one would mislead.
 */
export function pairUp(typed: string, masked: string): Pair[] {
  const parts = masked.split(LABEL); // text, label, text, label, text
  const texts = parts.filter((_, index) => index % 2 === 0);
  const labels = parts.filter((_, index) => index % 2 === 1);
  const [first, last] = [texts[0], texts[texts.length - 1]];
  const end = typed.length - last.length;
  if (labels.length === 0 || !typed.startsWith(first) || !typed.endsWith(last)) return [];

  // Where each text between two labels stands: as early as possible, and as late as possible.
  const between = texts.slice(1, -1);
  let from = first.length;
  const earliest = between.map((text) => {
    const at = typed.indexOf(text, from + 1);
    from = at + text.length;
    return at;
  });
  let to = end;
  const latest = [...between]
    .reverse()
    .map((text) => (to = typed.lastIndexOf(text, to - 1 - text.length)))
    .reverse();

  const fits = earliest.every((at, index) => at > 0 && at === latest[index]) && from < end;
  if (!fits) return [];
  const starts = [first.length, ...between.map((text, index) => earliest[index] + text.length)];
  const ends = [...earliest, end];
  return labels.map((label, index) => ({
    value: typed.slice(starts[index], ends[index]),
    label,
    type: typeOf(label),
  }));
}

/** Cuts text at every known value and at every label. */
export function splitValues(text: string, pairs: Pair[]): Piece[] {
  if (pairs.length === 0) return splitLabels(text);
  // The longest value first, or "Amit" would win over "Amit Verma". A value inside a longer word is another word.
  const values = pairs.map((pair) => pair.value).sort((a, b) => b.length - a.length);
  const escaped = values.map((value) => value.replace(/[\\^$.*+?()[\]{}|/]/g, "\\$&"));
  const known = new RegExp(`(?<![\\p{L}\\p{N}])(${escaped.join("|")})(?![\\p{L}\\p{N}])`, "u");
  return text.split(known).flatMap((piece, index) => {
    const pair = index % 2 === 1 && pairs.find((pair) => pair.value === piece);
    return pair ? [{ text: piece, type: pair.type, label: pair.label }] : splitLabels(piece);
  });
}

function typeOf(label: string): string {
  return label.slice(1, label.indexOf("_"));
}
