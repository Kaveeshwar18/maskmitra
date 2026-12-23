import { useEffect, useState, type ReactNode } from "react";
import { COLOURS } from "./MaskedText";
import { TapedText, type Part } from "./TapedText";
import { Wordmark } from "./Wordmark";

const SECONDS_PER_MESSAGE = 5;

const MESSAGES: Part[][] = [
  [
    "mera naam ",
    { value: "amit", type: "NAME", label: "[NAME_1]" },
    " hai, call me on ",
    { value: "98765 43210", type: "PHONE", label: "[PHONE_1]" },
  ],
  [
    "My PAN is ",
    { value: "ABCDE1234F", type: "PAN", label: "[PAN_1]" },
    ", write to ",
    { value: "priya@example.com", type: "EMAIL", label: "[EMAIL_1]" },
  ],
  [
    "The wifi password is ",
    { value: "Tiger@123", type: "PASSWORD", label: "[REMOVED_PASSWORD]" },
  ],
];

const ROLL = ["PAN", "PHONE", "EMAIL", "NAME", "AADHAAR", "UPI", "ADDRESS", "IFSC"];

/** The dark half of the first page. It shows the idea instead of explaining it. */
export function Stage({ children }: { children: ReactNode }) {
  const [current, setCurrent] = useState(0);
  const [moving, setMoving] = useState(true);

  useEffect(() => {
    if (!moving || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = setInterval(
      () => setCurrent((current) => (current + 1) % MESSAGES.length),
      SECONDS_PER_MESSAGE * 1000,
    );
    return () => clearInterval(timer);
  }, [moving]);

  return (
    <section
      data-paused={!moving}
      className="relative flex flex-col overflow-clip bg-ink px-5 pb-44 text-paper md:px-10 lg:min-h-dvh lg:pb-52"
    >
      <header className="flex h-16 items-center text-ink">
        <Wordmark onDark />
      </header>

      <div className="rise my-auto max-w-xl py-8">
        <h2 className="text-4xl leading-[1.05] font-bold tracking-tight text-balance sm:text-5xl xl:text-6xl">
          Ask an AI without giving yourself away
        </h2>
        <p className="mt-4 text-lg leading-7 text-paper/75">
          Private details are covered before your message leaves.
        </p>

        <div className="mt-8 rounded-lg bg-panel p-5 text-ink">
          <p className="text-sm text-quiet">This is what the AI gets</p>
          {/* The new key starts the animation again for every message. */}
          <p key={current} className="mt-2 min-h-24 text-xl leading-9 sm:min-h-20 sm:text-2xl sm:leading-10">
            <TapedText parts={MESSAGES[current]} when="now" />
          </p>
        </div>
        {children}
      </div>

      <TapeStrip className="bottom-20 -rotate-3" />
      <TapeStrip className="bottom-16 rotate-2" backwards />

      <button
        type="button"
        onClick={() => setMoving(!moving)}
        className="absolute right-4 bottom-2 h-10 rounded-md px-3 text-sm text-paper/80 outline-paper hover:bg-paper/10 motion-reduce:hidden pointer-coarse:h-12"
      >
        {moving ? "Pause animation" : "Play animation"}
      </button>
    </section>
  );
}

/** A strip of tape that rolls by. Two equal halves, so that the loop has no visible seam. */
function TapeStrip({ className, backwards }: { className: string; backwards?: boolean }) {
  const half = [...ROLL, ...ROLL];
  return (
    <div aria-hidden className={`absolute -inset-x-6 ${className}`}>
      <div className={`flex w-max ${backwards ? "roll-back" : "roll"}`}>
        {[...half, ...half].map((type, index) => (
          <span key={index} className={`px-6 py-2 font-semibold text-ink ${COLOURS[type]}`}>
            [{type}_1]
          </span>
        ))}
      </div>
    </div>
  );
}

