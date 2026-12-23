import { COLOURS } from "./Marked";

const ROWS: [name: string, value: string, label: string, type: string][] = [
  ["Aadhaar", "9999 4105 7058", "[AADHAAR_1]", "AADHAAR"],
  ["PAN", "ABCPE1234F", "[PAN_1]", "PAN"],
  ["Phone", "98765 43210", "[PHONE_1]", "PHONE"],
  ["Email", "amit@example.com", "[EMAIL_1]", "EMAIL"],
  ["UPI ID", "amit@demobank", "[UPI_1]", "UPI"],
  ["IFSC", "SBIN0001234", "[IFSC_1]", "IFSC"],
  ["Name", "Amit Verma", "[NAME_1]", "NAME"],
  ["Address", "Lake Road, Pune", "[ADDRESS_1]", "ADDRESS"],
  ["Password", "Rocky@123", "[REMOVED_PASSWORD]", "PASSWORD"],
  ["API key", "sk-made-up-4f8a2c", "[REMOVED_API_KEY]", "API_KEY"],
];

/** The ten types, like a departure board: a label covers each value, one row after the other. */
export function Board() {
  return (
    <ul className="divide-y divide-panel/20" aria-label="What MaskMitra finds, and the label it puts in its place">
      {ROWS.map(([name, value, label, type], index) => (
        <li key={name} className="board-row grid grid-cols-[1fr_auto] items-center gap-6 py-[1.1vh]">
          <span className="font-display text-2xl xl:text-3xl">{name}</span>
          <span className="grid justify-items-end font-mono text-base xl:text-lg">
            <span className="col-start-1 row-start-1 px-2 py-0.5">{value}</span>
            <span
              className={`board-label cover col-start-1 row-start-1 min-w-full rounded-md px-2 py-0.5 text-right ${COLOURS[type]}`}
              style={{ animationDelay: `${700 + index * 320}ms` }}
            >
              {label}
            </span>
          </span>
        </li>
      ))}
    </ul>
  );
}
