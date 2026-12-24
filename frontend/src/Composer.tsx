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
      <div className="flex items-end gap-2 rounded-2xl border border-quiet bg-panel p-2 focus-within:border-cobalt focus-within:outline-2 focus-within:outline-cobalt">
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
          className="field-sizing-content max-h-48 min-h-11 min-w-0 flex-1 resize-none bg-transparent px-3 py-2 text-lg leading-7 outline-none placeholder:text-quiet"
        />
        <button
          type="submit"
          disabled={!canSend}
          className="h-11 shrink-0 rounded-xl bg-cobalt px-6 font-medium text-panel transition-transform enabled:hover:-translate-y-px enabled:active:translate-y-0 disabled:cursor-not-allowed disabled:bg-line disabled:text-quiet motion-reduce:transition-none pointer-coarse:h-12"
        >
          Send
        </button>
      </div>
      <p id="message-note" className="mt-2 text-sm text-quiet" aria-live="polite">
        {tooLong ? (
          <span className="font-medium text-alarm">
            Too long: {text.length.toLocaleString("en")} of {MAX_LENGTH.toLocaleString("en")} characters.
          </span>
        ) : (
          "No detector finds everything. Leave out what must never leak."
        )}
      </p>
    </form>
  );
}
