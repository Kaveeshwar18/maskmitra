import { MaskedText } from "./MaskedText";

const EXAMPLES = [
  "Write a short letter to my bank. My PAN is ABCPE1234F and my phone is 98765 43210.",
  "mera aadhar 9999 4105 7058 PAN se link nahi ho raha, kya karu?",
  "Is Rocky@123 a good password?",
];

/** What you see before the first message: the idea, and examples to click. */
export function EmptyChat({ onPick }: { onPick: (text: string) => void }) {
  return (
    <div className="py-10 md:py-14">
      <div className="grid gap-8 md:grid-cols-2 md:gap-12">
        <div>
          <h2 className="text-3xl font-semibold text-balance">See exactly what the AI gets</h2>
          <p className="mt-3 leading-7 text-quiet">
            Type a message with made-up private details. Your text stays on the left. The right side
            shows what was sent to the AI.
          </p>
        </div>
        <p className="self-center text-2xl leading-relaxed">
          <MaskedText text="My PAN is [PAN_1]. Call me on [PHONE_1] or write to [EMAIL_1]." />
        </p>
      </div>

      <h3 className="mt-12 text-sm text-quiet">Or try one of these</h3>
      <ul className="mt-2 divide-y divide-line border-y border-line">
        {EXAMPLES.map((example) => (
          <li key={example}>
            <button
              type="button"
              onClick={() => onPick(example)}
              className="w-full py-4 text-left leading-7 hover:bg-line/50 active:bg-line"
            >
              {example}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
