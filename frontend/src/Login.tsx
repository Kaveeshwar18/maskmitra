import { useEffect, useState, type FormEvent } from "react";
import { ApiError, logIn, register, startDemo } from "./api";
import { Drifting } from "./Drifting";
import { Mascot } from "./Mascot";
import { Wordmark } from "./Wordmark";

const FIELD = "mt-1 h-11 w-full rounded-md border border-transparent bg-panel px-3 text-base font-normal placeholder:text-quiet hover:border-ember/50 pointer-coarse:h-12";

/** Log in, create an account, or look around with a demo account. */
export function Login({ onDone }: { onDone: () => void }) {
  const [isNew, setIsNew] = useState(false);
  const [problem, setProblem] = useState("");
  const [visible, setVisible] = useState(false); // the typed password
  const [moving, setMoving] = useState(true);
  const [busy, setBusy] = useState(false);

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

  // "Try the demo" on the start page leads here, and nobody should have to click it twice.
  useEffect(() => {
    if (window.location.hash !== "#demo") return;
    history.replaceState(null, "", window.location.pathname);
    open(startDemo);
  }, []);

  const action = isNew ? "Create account" : "Log in";
  return (
    <main
      data-paused={!moving}
      className="relative isolate grid min-h-dvh place-items-center overflow-clip bg-peach p-4 md:p-6"
    >
      {/* The same mascot again, big and out of focus, as in a photo. */}
      <Mascot className="absolute top-[8%] -left-[22rem] -z-10 h-[115dvh] max-w-none opacity-45 blur-md max-lg:hidden" />

      <div className="rise grid w-full max-w-6xl items-center gap-6 rounded-3xl bg-panel/35 p-4 md:p-8 lg:grid-cols-[24rem_minmax(0,1fr)] lg:gap-14">
        <form
          onSubmit={submit}
          className="mx-auto w-full max-w-sm rounded-2xl bg-panel/55 p-6 text-base shadow-xl shadow-ember/15 backdrop-blur-xl sm:p-7"
        >
          <Wordmark />
          <h2 className="mt-2 text-4xl font-semibold tracking-tight">{isNew ? "Register" : "Login"}</h2>
          <p className="mt-2 text-sm">Ask an AI without giving yourself away.</p>

          <label className="mt-6 block text-sm font-medium">
            Email
            <input
              name="email"
              type="email"
              required
              maxLength={254}
              pattern="[^@]+@[^@]+\.[A-Za-z]{2,}"
              title="An address such as priya@example.com"
              placeholder="priya@example.com"
              autoComplete="username"
              className={FIELD}
            />
          </label>
          <div className="mt-4">
            <label htmlFor="password" className="text-sm font-medium">
              Password
            </label>
            <div className="relative">
              <input
                id="password"
                name="password"
                type={visible ? "text" : "password"}
                required
                minLength={8}
                maxLength={128}
                placeholder="Password"
                autoComplete={isNew ? "new-password" : "current-password"}
                aria-describedby="login-note"
                className={`${FIELD} pr-16`}
              />
              <button
                type="button"
                aria-label={visible ? "Hide password" : "Show password"}
                onClick={() => setVisible(!visible)}
                className="absolute right-0 bottom-0 h-11 rounded-md px-3 text-sm text-quiet hover:text-ink pointer-coarse:h-12"
              >
                {visible ? "Hide" : "Show"}
              </button>
            </div>
          </div>
          <p id="login-note" className="mt-2 text-sm">
            {isNew
              ? "At least 8 characters. A made-up email works, no mail is ever sent."
              : "You stay logged in for 12 hours."}
          </p>
          {problem && (
            <p role="alert" className="mt-3 font-medium text-alarm">
              {problem}
            </p>
          )}
          <button
            type="submit"
            disabled={busy}
            className="lift mt-5 h-11 w-full rounded-md bg-ember px-5 font-semibold text-panel hover:bg-ember/90 disabled:cursor-not-allowed disabled:opacity-60 pointer-coarse:h-12"
          >
            {busy ? "One moment" : action}
          </button>

          <p className="mt-5 text-center text-sm">Or continue without an account</p>
          <button
            type="button"
            disabled={busy}
            onClick={() => open(startDemo)}
            className="lift mt-3 h-11 w-full rounded-full bg-panel font-semibold hover:text-ember disabled:cursor-not-allowed disabled:opacity-60 pointer-coarse:h-12"
          >
            Try the demo
          </button>

          <p className="mt-5 text-center text-sm">
            {isNew ? "Already registered?" : "No account yet?"}{" "}
            <button
              type="button"
              onClick={() => {
                setIsNew(!isNew);
                setProblem("");
              }}
              className="h-10 rounded-md px-1 font-semibold text-ember underline-offset-4 hover:underline"
            >
              {isNew ? "Log in" : "Create an account"}
            </button>
          </p>
        </form>

        <div className="max-lg:order-first">
          <div aria-hidden className="relative mx-auto w-52 sm:w-72 lg:w-full lg:max-w-lg">
            <Drifting />
            <Mascot className="relative w-full p-[8%]" />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-x-6 text-sm lg:col-span-2">
          <p>
            A student project that does not find everything.{" "}
            <strong className="font-semibold">Please use made-up data only.</strong>
          </p>
          <button
            type="button"
            onClick={() => setMoving(!moving)}
            className="h-10 rounded-md px-2 hover:bg-panel/50 motion-reduce:hidden pointer-coarse:h-12"
          >
            {moving ? "Pause animation" : "Play animation"}
          </button>
        </div>
      </div>
    </main>
  );
}
