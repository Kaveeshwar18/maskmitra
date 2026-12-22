import type { SavedChat } from "./api";

type Props = {
  chats: SavedChat[];
  current: string | null;
  onOpen: (id: string) => void;
  onDelete: (id: string) => void;
};

/** The list of saved chats. The titles are masked, just like the messages in the database. */
export function SavedChats({ chats, current, onOpen, onDelete }: Props) {
  return (
    <>
      <h2 className="py-3 font-semibold">Saved chats</h2>
      {chats.length === 0 && <p className="text-sm text-quiet">Nothing saved yet.</p>}
      <ul>
        {chats.map(({ id, title }) => (
          <li
            key={id}
            className={`flex items-center rounded-md hover:bg-line/50 ${id === current ? "bg-line" : ""}`}
          >
            <button
              type="button"
              aria-current={id === current}
              title={title}
              onClick={() => onOpen(id)}
              className="h-10 min-w-0 flex-1 truncate rounded-md px-3 text-left -outline-offset-2 pointer-coarse:h-12"
            >
              {title}
            </button>
            <button
              type="button"
              aria-label={`Delete chat: ${title}`}
              onClick={() => onDelete(id)}
              className="grid size-10 shrink-0 place-items-center rounded-md text-quiet -outline-offset-2 hover:text-alarm pointer-coarse:size-12"
            >
              <svg viewBox="0 0 16 16" className="size-4 fill-none stroke-current" aria-hidden>
                <path d="M2.5 4h11M6 4V2.5h4V4M4 4l.6 9.5h6.8L12 4M6.7 6.5v4.5M9.3 6.5v4.5" />
              </svg>
            </button>
          </li>
        ))}
      </ul>
    </>
  );
}
