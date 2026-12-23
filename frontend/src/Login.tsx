import { useState, type FormEvent } from "react";
import { ApiError, logIn, register, startDemo } from "./api";
import { Stage } from "./Stage";

const FIELD = "mt-1 h-11 w-full rounded-md border border-quiet bg-panel px-3 pointer-coarse:h-12";

/** Log in, create an account, or look around with a demo account. */
export function Login({ onDone }: { onDone: () => void }) {
  const [isNew, setIsNew] = useState(false);
  const [problem, setProblem] = useState("");
  const [demoProblem, setDemoProblem] = useState("");
  const [busy, setBusy] = useState(false);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const enter = isNew ? register : logIn;
    open(() => enter(String(form.get("email")), String(form.get("password"))));
  }

  /** Each problem is shown beside the button that caused it. */
  async function open(enter: () => Promise<void>, show = setProblem) {
    setBusy(true);
    setProblem("");
    setDemoProblem("");
    try {
      await enter();
      onDone();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      show(error.status === 422 ? "Please check the email and the password." : error.message);
      setBusy(false);
    }
  }

  const action = isNew ? "Create account" : "Log in";
  return (
    <main className="grid min-h-dvh lg:grid-cols-[minmax(0,1.25fr)_minmax(0,1fr)]">
      <Stage>
        <button
          type="button"
          disabled={busy}
          onClick={() => open(startDemo, setDemoProblem)}
          className="lift mt-6 h-12 rounded-md bg-tape-pan px-7 text-lg font-semibold text-ink outline-paper hover:brightness-105 disabled:cursor-not-allowed disabled:opacity-55"
        >
          Try the demo
        </button>
        {demoProblem && (
          <p role="alert" className="mt-3 font-medium text-tape-name">
            {demoProblem}
          </p>
        )}
        <p className="mt-3 text-sm text-paper/75">
          No account needed. Only you see your demo, and it is deleted after a day.
        </p>
      </Stage>

      <div className="flex items-center px-5 py-10 md:px-10">
        <form onSubmit={submit} className="rise mx-auto w-full max-w-sm">
          <h2 className="mb-6 text-2xl font-semibold">{isNew ? "Create an account" : "Log in"}</h2>
          <label className="block font-medium">
            Email
            <input
              name="email"
              type="email"
              required
              maxLength={254}
              pattern="[^@]+@[^@]+\.[A-Za-z]{2,}"
              title="An address such as priya@example.com"
              autoComplete="username"
              className={FIELD}
            />
          </label>
          <label className="mt-4 block font-medium">
            Password
            <input
              name="password"
              type="password"
              required
              minLength={8}
              maxLength={128}
              autoComplete={isNew ? "new-password" : "current-password"}
              aria-describedby="login-note"
              className={FIELD}
            />
          </label>
          <p id="login-note" className="mt-2 text-sm text-quiet">
            {isNew
              ? "At least 8 characters. A made-up email works, no mail is ever sent."
              : "You stay logged in for 12 hours."}
          </p>
          {problem && (
            <p role="alert" className="mt-4 text-alarm">
              {problem}
            </p>
          )}
          <button
            type="submit"
            disabled={busy}
            className="mt-5 h-11 w-full rounded-md bg-ink px-5 font-medium text-paper hover:bg-ink/85 active:bg-ink/70 disabled:cursor-not-allowed disabled:opacity-55 pointer-coarse:h-12"
          >
            {busy ? "One moment" : action}
          </button>
          <button
            type="button"
            onClick={() => {
              setIsNew(!isNew);
              setProblem("");
            }}
            className="mt-3 h-11 w-full rounded-md font-medium hover:bg-line active:bg-line/60 pointer-coarse:h-12"
          >
            {isNew ? "I already have an account" : "Create an account"}
          </button>
          <p className="mt-6 border-t border-line pt-6 leading-7">
            This is a student project, and it does not find everything.{" "}
            <strong className="font-semibold">Please use made-up data only.</strong>
          </p>
        </form>
      </div>
    </main>
  );
}
