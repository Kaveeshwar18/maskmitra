import type { ReactNode } from "react";
import { Mascot } from "./Mascot";

const REPO = "https://github.com/Kaveeshwar18/maskmitra";

/** The start page. It is turned into plain HTML while building, so visitors download no React for it. */
export function Landing() {
  return (
    <>
      <Header />
      <main id="top">
        <Hero />
        <Journey />
        <DataTypes />
        <Results />
        <Questions />
      </main>
      <Closing />
    </>
  );
}

function Name() {
  return (
    <a className="nav__logo" href="#top">
      <span className="name">
        <span className="name__tape">Mask</span>Mitra
      </span>
    </a>
  );
}

function Header() {
  return (
    <header className="nav nav--centre">
      <div className="wrap nav__bar">
        <a className="skip-link" href="#top">
          Skip to content
        </a>
        <Name />
        <nav className="nav__links" aria-label="Main">
          {[
            ["#journey", "Steps"],
            ["#types", "Data"],
            ["#results", "Results"],
            ["#questions", "Questions"],
          ].map(([href, word]) => (
            <div key={href} className="nav__item">
              <a className="nav__link" href={href}>
                {word}
              </a>
            </div>
          ))}
        </nav>
        <div className="nav__actions">
          <a className="nav__link" href="/app/">
            Log in
          </a>
          <a className="btn btn--primary" href="/app/#demo">
            Try the demo
          </a>
        </div>
        <button className="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
          <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true">
            <path d="M2 5h14M2 13h14" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
          </svg>
        </button>
      </div>
    </header>
  );
}

function Hero() {
  return (
    <section className="hero hero--product" data-enter="" aria-labelledby="hero-h">
      <div className="wrap">
        <div className="hero-text hero__in">
          <div className="hero__head">
            <div>
              <h1 id="hero-h">Privacy gateway for AI chat in India</h1>
              <p className="hero__lead">
                Your message is checked for 10 types of private data, in English and Hinglish. The AI gets
                labels, and you get the real values back.
              </p>
            </div>
            <div className="btn-row">
              <a className="btn btn--primary" href="/app/#demo">
                Try the demo
              </a>
              <a className="btn btn--secondary" href="#results">
                See test results
              </a>
            </div>
          </div>
          <div className="hero__stage desk">
            <div className="letter">
              <Letter show="values" />
              <Letter show="labels" />
              <span className="letter__roll" aria-hidden="true" />
              <input
                id="tape-slider"
                type="range"
                min="0"
                max="100"
                defaultValue="46"
              />
              <label className="letter__hint" htmlFor="tape-slider">
                Pull the tape
              </label>
            </div>
            <Mascot className="desk__panda" />
          </div>
        </div>
      </div>
    </section>
  );
}

/** Both layers hold both texts, so that every line breaks at the same place in each of them. */
function Letter({ show }: { show: "values" | "labels" }) {
  return (
    <div className={`letter__sheet letter__sheet--${show}`} aria-hidden={show === "labels"}>
      <p className="letter__side">{show === "values" ? "What you type" : "What the AI gets"}</p>
      <p>
        Dear bank, my name is <Swap value="Priya Sharma" label="NAME_1" type="name" />. I lost my debit
        card. My PAN is <Swap value="ABCPE1234F" label="PAN_1" type="pan" /> and you can call me on{" "}
        <Swap value="98765 43210" label="PHONE_1" type="phone" /> or write to{" "}
        <Swap value="priya@example.com" label="EMAIL_1" type="email" />.
      </p>
    </div>
  );
}

function Swap({ value, label, type }: { value: string; label: string; type: string }) {
  return (
    <span className="swap">
      <span className="swap__value">{value}</span>
      <span className={`swap__label brackets tape-${type}`} aria-hidden="true">
        {label}
      </span>
    </span>
  );
}

/** The square brackets come from the CSS. The kit takes text in brackets for a forgotten placeholder. */
function Label({ type, children }: { type: string; children: string }) {
  return <span className={`tape brackets tape-${type}`}>{children}</span>;
}

const BUBBLE =
  "M24 12h112a14 14 0 0 1 14 14v56a14 14 0 0 1-14 14H66l-28 24V96H24a14 14 0 0 1-14-14V26a14 14 0 0 1 14-14z";
const TYPING = (
  <>
    <path d={BUBBLE} />
    <circle className="full" cx="52" cy="54" r="8" />
    <circle className="full" cx="80" cy="54" r="8" />
    <circle className="full" cx="108" cy="54" r="8" />
  </>
);
const TAPE = (
  <>
    <circle cx="64" cy="64" r="52" />
    <circle className="full" cx="64" cy="64" r="22" />
    <path d="M64 116h88v-20h-46" />
  </>
);
const CHIP = (
  <>
    <rect x="38" y="24" width="84" height="84" rx="14" />
    <rect className="full" x="62" y="48" width="36" height="36" rx="5" />
    <path d="M60 24V8M80 24V8M100 24V8M60 124v-16M80 124v-16M100 124v-16M38 46H20M38 66H20M38 86H20M140 46h-18M140 66h-18M140 86h-18" />
  </>
);
const READ = (
  <>
    <path d={BUBBLE} />
    <path className="full" d="M50 52l10-10 14 14 30-30 10 10-40 40z" />
  </>
);

function Journey() {
  return (
    <section className="section" id="journey" aria-labelledby="journey-h">
      <div className="wrap">
        <div className="section-head">
          <h2 id="journey-h">The path of one message</h2>
          <p>The AI company never receives the phone number. MaskMitra stores it encrypted, and only for you.</p>
        </div>
        <ol className="path fill">
          <Stop name="You type" who="you" icon={TYPING}>
            Remind Amit to call me on <b>98765 43210</b>.
          </Stop>
          <Stop name="MaskMitra swaps" who="us" icon={TAPE}>
            <span className="path__pair">
              <Label type="name">NAME_1</Label> Amit
            </span>
            <span className="path__pair">
              <Label type="phone">PHONE_1</Label> 98765 43210
            </span>
          </Stop>
          <Stop name="The AI answers" who="ai" icon={CHIP}>
            Hi <span className="nowrap"><Label type="name">NAME_1</Label>,</span> please call <Label type="phone">PHONE_1</Label> today.
          </Stop>
          <Stop name="You read" who="you" icon={READ}>
            Hi <b>Amit</b>, please call <b>98765 43210</b> today.
          </Stop>
        </ol>
      </div>
    </section>
  );
}

type StopProps = { name: string; who: string; icon: ReactNode; children: ReactNode };

function Stop({ name, who, icon, children }: StopProps) {
  return (
    <li className={`path__stop path__stop--${who}`}>
      <h3>{name}</h3>
      <p>{children}</p>
      <svg className="path__icon" viewBox="0 0 160 130" aria-hidden="true">
        {icon}
      </svg>
    </li>
  );
}

const TYPES: [name: string, value: string, label: string, type: string][] = [
  ["Aadhaar", "9999 4105 7058", "AADHAAR_1", "aadhaar"],
  ["PAN", "ABCPE1234F", "PAN_1", "pan"],
  ["Phone", "98765 43210", "PHONE_1", "phone"],
  ["Email", "priya@example.com", "EMAIL_1", "email"],
  ["UPI ID", "priya@upi", "UPI_1", "upi"],
  ["IFSC", "SBIN0001234", "IFSC_1", "ifsc"],
  ["Name", "Priya Sharma", "NAME_1", "name"],
  ["Address", "Lake Road, Pune", "ADDRESS_1", "address"],
  ["Password", "Tiger@123", "REMOVED", "removed"],
  ["API key", "sk-made-up-key", "REMOVED", "removed"],
];

function DataTypes() {
  return (
    <section className="section" id="types" aria-labelledby="types-h">
      <div className="wrap">
        <div className="section-head">
          <h2 id="types-h">Ten types of private data</h2>
          <p>Eight get a label and come back in the reply. Passwords and API keys are deleted for good.</p>
        </div>
        <ul className="wall fill">
          {TYPES.map(([name, value, label, type]) => (
            <li key={name} className={`wall__tile tape-${type}`}>
              <h3>{name}</h3>
              <p className="wall__swap">
                <span className="wall__value">{value}</span>
                <span className="wall__label brackets">{label}</span>
              </p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

function Results() {
  return (
    <section
      className="section ground-inverse"
      id="results"
      aria-labelledby="results-h"
      data-moment="iris-opens"
      data-moment-opts='{"from": "base"}'
    >
      <div className="wrap">
        <div className="section-head">
          <h2 id="results-h">Test results next to Microsoft Presidio</h2>
          <p>
            500 made-up messages, with the rules written down before the first run. The bars show how many
            still had something private in them afterwards. Shorter is better.
          </p>
        </div>
        <dl className="bars">
          <Bar name="MaskMitra" percent={29} ours />
          <Bar name="Presidio, Indian rules on" percent={52} />
          <Bar name="Presidio, as installed" percent={61} />
        </dl>
        <div className="grid verdicts">
          <p className="span-6">
            <strong>Ordinary words hidden by mistake:</strong> 2.5% with MaskMitra, 15.0% with Presidio as
            installed.
          </p>
          <p className="span-6 start-7">
            <strong>Names are our weak spot:</strong> MaskMitra finds 58% of them, Presidio 74%.{" "}
            <a className="link" href={`${REPO}/blob/main/ml/EVALUATION.md`}>
              Read the full test report
            </a>
          </p>
        </div>
      </div>
    </section>
  );
}

function Bar({ name, percent, ours }: { name: string; percent: number; ours?: boolean }) {
  return (
    <div className={`bars__row${ours ? " bars__row--ours" : ""}`}>
      <dt>{name}</dt>
      <dd>
        <span className={`bars__bar bars__bar--${percent}`} />
        {percent}%
      </dd>
    </div>
  );
}

const QUESTIONS: [question: string, answer: string][] = [
  ["Can I type my real details?", "Please use made-up ones. This is a student project, and it misses some private data."],
  ["What happens to my values?", "They are encrypted and kept apart from the chat. Delete the chat, and they are deleted with it."],
  ["Which AI answers?", "On this site a built-in fake one, which repeats your message. The code can also use Groq."],
  ["Who can read my chats?", "You, after logging in. The admin page shows counts and no messages."],
  ["Does it make a company compliant?", "No. It lowers the risk, and the law asks for more than hidden numbers."],
  ["Can I see the code?", "Yes, all of it is on GitHub, with the tests, the test messages and the known limits."],
];

function Questions() {
  return (
    <section className="section" id="questions" aria-labelledby="questions-h">
      <div className="wrap">
        <div className="grid">
          <div className="span-5 asks">
            <h2 id="questions-h">Questions</h2>
            <Mascot className="asks__panda" />
          </div>
          <div className="faq span-6 start-7">
            {QUESTIONS.map(([question, answer]) => (
              <div key={question} className="faq__item">
                <h3>{question}</h3>
                <p>{answer}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function Closing() {
  return (
    <footer className="footer closing footer--statement" id="contact" aria-labelledby="close-h">
      <div className="wrap">
        <div className="closing__cta close--type">
          <div className="section-head">
            <h2 id="close-h">Send a made-up message and watch the labels</h2>
            <p>No account needed. Your demo is deleted after a day.</p>
          </div>
          <a className="btn btn--primary btn--xl btn--wide" href="/app/#demo">
            Try the demo
          </a>
        </div>
        <div className="closing__links">
          <div className="grid">
            <div className="span-6 stack-4">
              <Name />
              <p className="footer__lede">A privacy gateway for AI chat, built as a student project.</p>
            </div>
            <div className="span-3 footer__col">
              <h3>Page</h3>
              <ul>
                <li><a href="#journey">Steps</a></li>
                <li><a href="#types">Data</a></li>
                <li><a href="#questions">Questions</a></li>
              </ul>
            </div>
            <div className="span-3 footer__col">
              <h3>Project</h3>
              <ul>
                <li><a href={REPO}>Code on GitHub</a></li>
                <li><a href={`${REPO}/blob/main/PROGRESS.md`}>Known limits</a></li>
                <li><a href="/app/">Log in</a></li>
              </ul>
            </div>
          </div>
          <div className="footer__legal">
            <span>&copy; 2026 MaskMitra. Product names belong to their owners.</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
