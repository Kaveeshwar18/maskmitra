/** The name with its sign: three round dots, and a covered one. */
export function Logo() {
  return (
    <a href="/" title="Start page" className="flex w-fit items-center gap-2 rounded-md font-display text-[1.375rem] tracking-tight">
      <svg viewBox="0 0 24 24" className="-ml-0.5 size-5.5 fill-cobalt" aria-hidden>
        <circle cx="6.5" cy="6.5" r="4.5" />
        <circle cx="17.5" cy="6.5" r="4.5" />
        <circle cx="6.5" cy="17.5" r="4.5" />
        <rect x="13" y="13" width="9" height="9" rx="1.5" />
      </svg>
      MaskMitra
    </a>
  );
}
