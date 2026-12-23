import { COLOURS } from "./MaskedText";

/** Where each piece floats, in percent, how far it is turned, and what it is. */
const PIECES: [left: number, top: number, turn: number, what: string][] = [
  [6, 20, 20, "leaf"],
  [18, 6, -35, "leaf"],
  [38, 0, 10, "PAN"],
  [66, 3, 60, "leaf"],
  [82, 10, -12, "PHONE"],
  [94, 26, 30, "leaf"],
  [0, 50, -18, "EMAIL"],
  [96, 52, -50, "leaf"],
  [4, 78, 40, "leaf"],
  [22, 94, -20, "leaf"],
  [70, 95, 14, "UPI"],
  [90, 82, 75, "leaf"],
];

/** Leaves and labels that float around the mascot. */
export function Drifting() {
  return PIECES.map(([left, top, turn, what], index) => (
    <span key={index} className="absolute" style={{ left: `${left}%`, top: `${top}%`, rotate: `${turn}deg` }}>
      <span className="drift block" style={{ animationDelay: `${index * -0.9}s` }}>
        {what === "leaf" ? (
          <span className="block h-3 w-7 rounded-[100%_0] bg-leaf" />
        ) : (
          <span className={`block rounded-xs px-1.5 text-sm font-semibold ${COLOURS[what]}`}>[{what}_1]</span>
        )}
      </span>
    </span>
  ));
}
