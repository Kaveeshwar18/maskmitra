import { useState } from "react";
import { pairUp, splitLabels, splitValues } from "./labels";
import { Marked } from "./Marked";

// The second text is what the app really makes of the first one.
const EXAMPLES = [
  {
    title: "A letter to the bank",
    typed: "Tell my bank that I lost my debit card. My name is Amit Verma and my PAN is ABCPE1234F.",
    masked: "Tell my bank that I lost my debit card. My name is [NAME_1] and my PAN is [PAN_1].",
  },
  {
    title: "Help in Hinglish",
    typed: "mera Aadhaar 9999 4105 7058 PAN se link nahi ho raha, kya karu?",
    masked: "mera Aadhaar [AADHAAR_1] PAN se link nahi ho raha, kya karu?",
  },
  {
    title: "A password by mistake",
    typed: "Is Rocky@123 a good password?",
    masked: "Is [REMOVED_PASSWORD] a good password?",
  },
];

/** What you see before the first message: examples, and on the other side what the AI would get of them. */
export function EmptyChat({ onPick }: { onPick: (text: string) => void }) {
  const [shown, setShown] = useState(EXAMPLES[0]);
  return (
    // The AI's text starts beside the first example, because it shows what the AI would get of it.
    <div className="grid min-h-full md:grid-cols-2 md:grid-rows-[auto_1fr]">
      <div className="rise px-5 pt-6 md:px-6 lg:px-8 lg:pt-8">
        <h2 className="max-w-[16ch] font-display text-4xl leading-[1.05] tracking-tight text-balance xl:text-5xl">
          Write something the AI should not know
        </h2>
        <p className="mt-4 text-lg text-quiet">Type your own message, or send one of these.</p>
      </div>
      <div className="rise px-5 py-8 md:col-start-1 md:px-6 lg:px-8">
        <ul className="divide-y divide-line border-y border-line">
          {EXAMPLES.map((example) => (
            <li key={example.title}>
              <button
                type="button"
                onClick={() => onPick(example.typed)}
                onPointerEnter={() => setShown(example)}
                onFocus={() => setShown(example)}
                className="group w-full py-5 text-left"
              >
                <span className="flex items-center justify-between font-medium">
                  {example.title}
                  <svg
                    viewBox="0 0 16 16"
                    className="size-4 fill-none stroke-current stroke-[1.5] text-cobalt transition-transform group-hover:translate-x-1 motion-reduce:transition-none"
                    aria-hidden
                  >
                    <path d="M2 8h11M9 4l4 4-4 4" />
                  </svg>
                </span>
                <span className="mt-1.5 block leading-7">
                  {example === shown ? (
                    <Marked pieces={splitValues(example.typed, pairUp(example.typed, example.masked))} />
                  ) : (
                    example.typed
                  )}
                </span>
              </button>
            </li>
          ))}
        </ul>
      </div>
      <div className="bg-cobalt p-5 text-panel max-md:mx-5 max-md:mb-6 max-md:rounded-2xl md:bg-transparent md:px-6 md:py-8 lg:px-8">
        <p className="font-medium md:border-t md:border-panel/25 md:pt-5">The AI would get</p>
        {/* The new key lets the labels arrive again for every example. */}
        <p key={shown.title} className="mt-1.5 text-2xl leading-relaxed xl:text-3xl xl:leading-relaxed">
          <Marked pieces={splitLabels(shown.masked)} arriving />
        </p>
      </div>
    </div>
  );
}
