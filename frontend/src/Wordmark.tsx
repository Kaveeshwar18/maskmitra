export function Wordmark({ onDark = false }: { onDark?: boolean }) {
  return (
    <h1 className="text-lg font-semibold">
      <span className="tape-now rounded-xs bg-tape-pan px-1 py-0.5 text-ink">Mask</span>
      <span className={onDark ? "text-paper" : ""}>Mitra</span>
    </h1>
  );
}
