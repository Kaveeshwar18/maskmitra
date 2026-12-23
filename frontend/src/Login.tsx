import { useState, type FormEvent } from "react";
import { ApiError, logIn, register, startDemo } from "./api";
import { MaskedText } from "./MaskedText";
import { Wordmark } from "./Wordmark";

const FIELD = "mt-1 h-11 w-full rounded-md border border-quiet bg-panel px-3 pointer-coarse:h-12";

/** Log in, create an account, or look around with a demo account. */
export function Login({ onDone }: { onDone: () => void }) {
  const [isNew, setIsNew] = useState(false);
  const [problem, setProblem] = useState("");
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

  const action = isNew ? "Create account" : "Log in";
  return (
    <div className="mx-auto min-h-dvh max-w-5xl px-4 md:px-6">
      <header className="flex h-16 items-center">
        <Wordmark />
      </header>
      <main className="grid gap-10 py-8 md:grid-cols-2 md:gap-16 md:py-20">
        <div>
          <h2 className="text-3xl font-semibold text-balance">Ask an AI without giving yourself away</h2>
          <p className="mt-3 leading-7 text-quiet">
            Private details are swapped for labels before your message leaves. This is what the AI
            gets:
          </p>
          <p className="mt-6 text-xl leading-relaxed">
            <MaskedText text="My PAN is [PAN_1]. Call me on [PHONE_1]." />
          </p>
          <p className="mt-8 border-l-4 border-tape-pan pl-4 leading-7">
            This is a student project, and it does not find everything.{" "}
            <strong className="font-semibold">Please use made-up data only.</strong>
          </p>
        </div>

        <form onSubmit={submit} className="max-w-sm md:w-full md:justify-self-end">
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
          <div className="mt-6 border-t border-line pt-6">
            <button
              type="button"
              disabled={busy}
              onClick={() => open(startDemo)}
              className="h-11 w-full rounded-md border border-ink px-5 font-medium hover:bg-line active:bg-line/60 disabled:cursor-not-allowed disabled:opacity-55 pointer-coarse:h-12"
            >
              Try the demo
            </button>
            <p className="mt-2 text-sm text-quiet">
              No account needed. It has made-up chats, only you see it, and it is deleted after a day.
            </p>
          </div>
        </form>
      </main>
    </div>
  );
}
