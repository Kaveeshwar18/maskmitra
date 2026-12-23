import { useId } from "react";

/** Our own mascot: a red panda, because it comes from the Himalayas and is born with a mask. */
export function Mascot({ className = "" }: { className?: string }) {
  // Each mascot on the page needs its own names. If they shared them, hiding one would take the colours
  // from the other.
  const id = useId();
  const name = (part: string) => `${id}-${part}`;
  const paint = (part: string) => `url(#${name(part)})`;
  return (
    <svg viewBox="0 0 440 420" className={className} aria-hidden>
      <defs>
        <radialGradient id={name("fur")} cx="0.38" cy="0.25" r="0.85">
          <stop offset="0" stopColor="#ffa25e" />
          <stop offset="0.5" stopColor="#f2641f" />
          <stop offset="1" stopColor="#b93a0b" />
        </radialGradient>
        <radialGradient id={name("dark")} cx="0.4" cy="0.25" r="0.9">
          <stop offset="0" stopColor="#7a4a37" />
          <stop offset="1" stopColor="#351b13" />
        </radialGradient>
        <radialGradient id={name("cream")} cx="0.4" cy="0.2" r="0.95">
          <stop offset="0" stopColor="#fffaf2" />
          <stop offset="1" stopColor="#f6d3b3" />
        </radialGradient>
        <linearGradient id={name("tape")} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ffe071" />
          <stop offset="1" stopColor="#eebd2e" />
        </linearGradient>
        <filter id={name("soft")} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="9" />
        </filter>
      </defs>

      <ellipse cx="220" cy="402" rx="140" ry="11" fill="#b4501f" opacity="0.35" filter={paint("soft")} />

      <g className="mascot-bob">
        <g className="mascot-tail" fill="none" strokeWidth="60">
          <path d="M290 345C385 362 428 290 388 215" stroke="#f07a35" strokeLinecap="round" />
          <path d="M290 345C385 362 428 290 388 215" stroke="#a8380e" strokeDasharray="22 28" />
        </g>

        <ellipse cx="166" cy="385" rx="38" ry="20" fill={paint("dark")} />
        <ellipse cx="274" cy="385" rx="38" ry="20" fill={paint("dark")} />
        <ellipse cx="220" cy="300" rx="118" ry="94" fill={paint("fur")} />
        <ellipse cx="220" cy="322" rx="78" ry="66" fill={paint("dark")} />
        <path d="M322 268C348 292 338 326 306 334" fill="none" stroke="#4a281c" strokeWidth="38" strokeLinecap="round" />
        <path className="mascot-wave" d="M122 280C92 270 72 246 66 214" fill="none" stroke="#4a281c" strokeWidth="38" strokeLinecap="round" />

        <g transform="rotate(-7 220 318)">
          <rect x="134" y="298" width="172" height="42" rx="3" fill={paint("tape")} />
          <text x="220" y="327" textAnchor="middle" fontSize="25" fontWeight="700" fill="#2b2f3a" fontFamily="ui-sans-serif, system-ui, sans-serif">
            [<tspan>NAME_1</tspan>]
          </text>
        </g>

        <g className="mascot-head">
          <circle cx="116" cy="88" r="42" fill={paint("cream")} />
          <circle cx="324" cy="88" r="42" fill={paint("cream")} />
          <circle cx="122" cy="94" r="23" fill={paint("dark")} />
          <circle cx="318" cy="94" r="23" fill={paint("dark")} />
          <ellipse cx="220" cy="162" rx="134" ry="104" fill={paint("fur")} />
          <ellipse cx="172" cy="98" rx="50" ry="17" fill="#fff" opacity="0.3" filter={paint("soft")} />
          <ellipse cx="164" cy="122" rx="25" ry="12" fill={paint("cream")} transform="rotate(-14 164 122)" />
          <ellipse cx="276" cy="122" rx="25" ry="12" fill={paint("cream")} transform="rotate(14 276 122)" />
          <ellipse cx="120" cy="194" rx="27" ry="34" fill={paint("cream")} transform="rotate(-24 120 194)" />
          <ellipse cx="320" cy="194" rx="27" ry="34" fill={paint("cream")} transform="rotate(24 320 194)" />
          <path d="M160 166C142 192 142 220 158 240" fill="none" stroke="#a8380e" strokeWidth="19" strokeLinecap="round" />
          <path d="M280 166C298 192 298 220 282 240" fill="none" stroke="#a8380e" strokeWidth="19" strokeLinecap="round" />
          <ellipse cx="220" cy="212" rx="58" ry="42" fill={paint("cream")} />
          <g className="mascot-eyes">
            <circle cx="170" cy="163" r="16" fill="#26130d" />
            <circle cx="270" cy="163" r="16" fill="#26130d" />
            <circle cx="176" cy="157" r="5.5" fill="#fff" />
            <circle cx="276" cy="157" r="5.5" fill="#fff" />
          </g>
          <ellipse cx="220" cy="193" rx="16" ry="11" fill="#26130d" />
          <ellipse cx="215" cy="189" rx="5" ry="2.5" fill="#fff" opacity="0.5" />
          <path d="M220 204v9M200 214c4 13 17 13 20 0c3 13 16 13 20 0" fill="none" stroke="#26130d" strokeWidth="4.5" strokeLinecap="round" />
        </g>
      </g>
    </svg>
  );
}
