import { useEffect, useState, type FormEvent } from "react";
import { ApiError, logIn, register, startDemo } from "./api";
import { Board } from "./Board";
import { Logo } from "./Logo";

const FIELD =
  "mt-2 h-12 w-full rounded-lg border border-line bg-panel px-4 text-base font-normal placeholder:text-quiet hover:border-quiet focus:border-cobalt";
const BUTTON =
  "h-12 w-full rounded-lg px-6 font-medium transition-transform enabled:hover:-translate-y-px enabled:active:translate-y-0 disabled:cursor-not-allowed disabled:opacity-60 motion-reduce:transition-none";

/** Log in, create an account, or look around with a demo account. */
export function Login({ onDone }: { onDone: () => void }) {
  const [isNew, setIsNew] = useState(false);
  const [visible, setVisible] = useState(false); // the typed password
  const [problem, setProblem] = useState("");
  const [busy, setBusy] = useState(false);

  // "Try the demo" on the start page leads here, and nobody should have to click it twice.
  useEffect(() => {
    if (window.location.hash !== "#demo") return;
    history.replaceState(null, "", window.location.pathname);
    open(startDemo);
  }, []);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const enter = isNew ? register : logIn;
    open(() => enter(String(form.get("email")), String(form.get("password"))));
  }

  async function open(enter: () => Promise<void>) {
    setBusy(true);
    setProblem("");
    try {
      await enter();
      onDone();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setProblem(error.status === 422 ? "Please check the email and the password." : error.message);
      setBusy(false);
    }
  }

  return (
    <div className="grid min-h-dvh lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)]">
      <main className="flex flex-col px-6 md:px-12">
        <header className="flex h-20 items-center text-cobalt">
          <Logo />
        </header>
        <form onSubmit={submit} className="rise my-auto w-full max-w-md self-center py-8">
          <h1 className="font-display text-5xl leading-none tracking-tight md:text-6xl">
            {isNew ? "New account" : "Log in"}
          </h1>
          <p className="mt-4 text-quiet">
            A student project that does not find everything.{" "}
            <strong className="font-medium text-ink">Please use made-up data only.</strong>
          </p>

          <label className="mt-8 block font-medium">
            Email
            <input
              name="email"
              type="email"
              required
              maxLength={254}
              pattern="[^@]+@[^@]+\.[A-Za-z]{2,}"
              title="An address such as amit@example.com"
              placeholder="amit@example.com"
              autoComplete="username"
              className={FIELD}
            />
          </label>
          <div className="relative mt-5">
            <label htmlFor="password" className="font-medium">
              Password
            </label>
            <button
              type="button"
              aria-label={visible ? "Hide password" : "Show password"}
              onClick={() => setVisible(!visible)}
              className="absolute top-0 right-0 rounded-md text-quiet hover:text-ink pointer-coarse:-top-2 pointer-coarse:h-11 pointer-coarse:px-2"
            >
              {visible ? "Hide" : "Show"}
            </button>
            <input
              id="password"
              name="password"
              type={visible ? "text" : "password"}
              required
              minLength={8}
              maxLength={128}
              autoComplete={isNew ? "new-password" : "current-password"}
              aria-describedby="login-note"
              className={FIELD}
            />
          </div>
          <p id="login-note" className="mt-2 text-sm text-quiet">
            {isNew
              ? "At least 8 characters. A made-up email works, no mail is ever sent."
              : "You stay logged in for 12 hours."}
          </p>
          {problem && (
            <p role="alert" className="mt-4 font-medium text-alarm">
              {problem}
            </p>
          )}

          <button type="submit" disabled={busy} className={`${BUTTON} mt-6 bg-cobalt text-panel`}>
            {busy ? "One moment" : isNew ? "Create account" : "Log in"}
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => open(startDemo)}
            className={`${BUTTON} mt-3 border border-ink bg-panel`}
          >
            Try the demo
          </button>
          <p className="mt-6 text-quiet">
            {isNew ? "Already registered?" : "No account yet?"}{" "}
            <button
              type="button"
              onClick={() => {
                setIsNew(!isNew);
                setProblem("");
              }}
              className="rounded-md py-2 font-medium text-cobalt underline-offset-4 hover:underline"
            >
              {isNew ? "Log in" : "Create an account"}
            </button>
          </p>
        </form>
      </main>

      <section className="on-cobalt m-3 hidden flex-col justify-between rounded-2xl bg-cobalt p-10 text-panel lg:flex xl:p-14">
        <h2 className="max-w-[14ch] font-display text-4xl leading-tight tracking-tight xl:text-5xl">
          What the AI never gets to see
        </h2>
        <Board />
      </section>
    </div>
  );
}
