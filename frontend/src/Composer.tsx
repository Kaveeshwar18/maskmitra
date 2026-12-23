import { useState, type KeyboardEvent } from "react";

const MAX_LENGTH = 5000; // the same limit as in the backend, see core/limits.py

/** The box for writing a message. */
export function Composer({ busy, onSend }: { busy: boolean; onSend: (text: string) => void }) {
  const [text, setText] = useState("");
  const tooLong = text.length > MAX_LENGTH;
  const canSend = !busy && !tooLong && text.trim() !== "";

  function send() {
    if (!canSend) return;
    onSend(text);
    setText("");
  }

  function sendOnEnter(event: KeyboardEvent) {
    // While a Hindi keyboard is still composing a word, Enter only accepts the word.
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) return;
    event.preventDefault();
    send();
  }

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        send();
      }}
    >
      <div className="flex items-end gap-2 rounded-lg border border-quiet bg-panel p-2 focus-within:border-ink focus-within:outline-2 focus-within:outline-ink">
        <label htmlFor="message" className="sr-only">
          Your message
        </label>
        <textarea
          id="message"
          name="message"
          rows={1}
          value={text}
          onChange={(event) => setText(event.target.value)}
          onKeyDown={sendOnEnter}
          placeholder="Type a message"
          enterKeyHint="send"
          aria-describedby="message-note"
          aria-invalid={tooLong}
          className="field-sizing-content max-h-48 min-h-11 min-w-0 flex-1 resize-none rounded-md bg-panel px-3 py-2 leading-7 outline-none placeholder:text-quiet"
        />
        <button
          type="submit"
          disabled={!canSend}
          className="lift h-11 shrink-0 rounded-md bg-ink px-5 font-medium text-paper hover:bg-ink/85 active:bg-ink/70 disabled:cursor-not-allowed disabled:opacity-55 pointer-coarse:h-12"
        >
          Send
        </button>
      </div>
      <p id="message-note" className="mt-2 text-sm text-quiet" aria-live="polite">
        {tooLong ? (
          <span className="text-alarm">
            Too long: {text.length.toLocaleString("en")} of {MAX_LENGTH.toLocaleString("en")} characters.
          </span>
        ) : (
          "No detector finds everything. Use made-up data only."
        )}
      </p>
    </form>
  );
}
