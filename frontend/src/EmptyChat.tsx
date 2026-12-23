import { plainText, TapedText, type Part } from "./TapedText";

const EXAMPLES: { title: string; parts: Part[] }[] = [
  {
    title: "A letter to the bank",
    parts: [
      "Write a short letter to my bank. My PAN is ",
      { value: "ABCPE1234F", type: "PAN", label: "[PAN_1]" },
      " and my phone is ",
      { value: "98765 43210", type: "PHONE", label: "[PHONE_1]" },
      ".",
    ],
  },
  {
    title: "Help in Hinglish",
    parts: [
      "mera aadhar ",
      { value: "9999 4105 7058", type: "AADHAAR", label: "[AADHAAR_1]" },
      " PAN se link nahi ho raha, kya karu?",
    ],
  },
  {
    title: "A secret by mistake",
    parts: [
      "Is ",
      { value: "Rocky@123", type: "PASSWORD", label: "[REMOVED]" },
      " a good password?",
    ],
  },
];

/** What you see before the first message: the idea, and examples to click. */
export function EmptyChat({ onPick }: { onPick: (text: string) => void }) {
  return (
    <div className="rise py-10 md:py-16">
      <h2 className="max-w-2xl text-4xl leading-[1.05] font-bold tracking-tight text-balance md:text-5xl">
        See exactly what the AI gets
      </h2>
      <p className="mt-4 max-w-xl text-lg leading-7 text-quiet">
        Type a message with made-up private details, or send one of these.
      </p>

      <ul className="mt-10 grid gap-4 md:grid-cols-3">
        {EXAMPLES.map(({ title, parts }) => (
          <li key={title}>
            <button
              type="button"
              onClick={() => onPick(plainText(parts))}
              className="lift group flex h-full w-full flex-col rounded-lg border border-line bg-panel p-5 text-left hover:border-ink"
            >
              <span className="text-lg font-semibold">{title}</span>
              <span className="mt-2 leading-8">
                <TapedText parts={parts} when="hover" />
              </span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
