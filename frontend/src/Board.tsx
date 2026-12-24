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
  ["API key", "sk-7d20-9b1e-4f8a", "[REMOVED_API_KEY]", "API_KEY"],
];

/** The ten types, like a departure board: a label covers each value, one row after the other. */
export function Board() {
  return (
    <ul className="grid flex-1 auto-rows-fr divide-y divide-panel/20 border-t border-panel/20" aria-label="What MaskMitra finds, and the label it puts in its place">
      {ROWS.map(([name, value, label, type], index) => (
        <li key={name} className="board-row grid min-h-11 grid-cols-[minmax(0,1fr)_14rem] items-center gap-6">
          <span className="font-display text-2xl">{name}</span>
          <span className="grid font-mono text-[1.0625rem]">
            <span className="col-start-1 row-start-1 px-3 py-1">{value}</span>
            <span
              className={`board-label cover col-start-1 row-start-1 rounded-md px-3 py-1 ${COLOURS[type]}`}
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
