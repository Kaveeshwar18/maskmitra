# Progress

| Phase | What it adds | Status |
|---|---|---|
| 1 | Detector and masking | Done, 22 December 2026 |
| 2 | Web API | Done, 22 December 2026 |
| 3 | LLM connection | Done, 22 December 2026 |
| 4 | Chat page | Done, 22 December 2026 |
| 5 | Database and login | Next |
| 6 | Admin dashboard | |
| 7 | Name and address model | |
| 8 | Evaluation | |
| 9 | Finish and publish | |

## How to run it

The chat page needs both parts, each in its own terminal. Then open http://localhost:5173

- Backend, from the `backend` folder:
  `.venv/bin/uvicorn app.main:app --port 8010 --reload --reload-dir app`
- Page, from the `frontend` folder: `npm run dev`

More:

- Tests: `.venv/bin/pytest` in `backend` (225 pass) and `npm test` in `frontend` (20 pass)
- The web API by itself: http://127.0.0.1:8010/docs
- Terminal demo: `.venv/bin/python demo.py` in `backend`
- Real AI: in the project folder run `cp .env.example .env`, set `LLM_PROVIDER=groq`, add your key,
  and restart the web API
- On a new computer, first: `python3.12 -m venv .venv` and
  `.venv/bin/pip install -r requirements.txt` in `backend`, and `npm install` in `frontend`

## Phase 1: detector and masking

### Choices worth remembering

- **A typed label is swapped for a different one.** If you type `[PAN_1]` yourself, the AI sees
  `[TEXT_1]`, and you get `[PAN_1]` back. Left alone, it would turn into the stored PAN.
- **Unusual spacing needs the right word nearby.** `ABCDE 1234 F` counts only near "PAN", and
  `98 76 54 32 10` only near a word such as "call". Otherwise lists of marks would be hidden.
- **Leftovers stay hidden.** In `98765 43210@ybl` the UPI ID `43210@ybl` wins the overlap, but
  `98765` is hidden too, because it is half of a phone number.
- **Loose wording never beats a clear match.** In `wifi password 9876543210` the number is
  treated as a phone number. With "is" or ":" before it, it is a password and is removed for good.
- **A known value stays hidden** for the rest of the conversation, even where no rule spots it.
- **Confidence scores are picked by hand.** They only decide which match wins an overlap.
  Phase 8 measures how accurate the app really is.

### Known limits

- Names and addresses are visible until Phase 7.
- Not in the list of types, so never hidden: bank account numbers, card numbers, PINs, OTPs and
  dates of birth.
- Some passwords still get through: a plain word with loose wording (`she told me her password,
  butterfly`), letters with only one or two digits (`I set it to football99, is that password
  okay`), and anything with no word such as "password" nearby.
- A password made of several words is safe only in quotes. `My password is correct horse battery
  staple` is not hidden at all.
- A name with 3 digits near the word "password" is removed by mistake, as in `Room101 wifi
  password please`.
- Any 10-digit number starting 6 to 9 is hidden as a phone number, even an order number or a PNR.
- One value typed in two styles comes back in the first style, because both share a label.
- Not found: `98765.43210`, `priya (at) example (dot) com`, numbers in Hindi digits, and an
  Aadhaar number with a digit missing or extra.
- Up to 6% of random 16-character API keys look too ordinary to be caught, and under 1% of
  24-character ones. Known formats, such as AWS and GitHub, do not depend on this.

## Phase 2: web API

### Choices worth remembering

- **Errors never repeat the message.** By default FastAPI does so in three places: the reply to a
  bad request, the log when something breaks, and its monitoring feature. The first two now leave
  the message out, and the third is switched off.
- **A broken detector blocks the message.** The reply says so, and the log says only what broke
  and where, such as `ValueError in pan.py, line 18`.
- **`/api/mask` remembers nothing.** Every request starts with an empty vault.
- **Limits:** 5,000 characters per message, and 60 requests per minute from one network address.

## Phase 3: LLM connection

### Choices worth remembering

- **Groq, with the model `openai/gpt-oss-120b`.** It has a free plan, and its agreement says it may
  not train on your text. Groq's own examples still show `llama-3.3-70b-versatile`, which was shut
  down on 16 August 2026.
- **The proof looks at the real request.** The test builds the exact text that would be sent to
  Groq over a whole conversation, and checks that no private value is in it.
- **A failed call saves nothing**, so no question is left without an answer in the conversation.
- **One message at a time per conversation.** Two at once could give one label to two values.
- **Conversation IDs are random**, because until Phase 5 anyone who has the ID can use the chat.
- **Errors from Groq are replaced by our own words**, because its text could repeat the prompt.

### Known limits

- **Not tried with a real key yet.** The app reaches Groq, which correctly refuses a made-up key
  (error 401). The request follows the documentation, but no real answer has been seen.
- Groq blocks some networks. With a VPN on, it refused the connection at first (error 403) and
  accepted it later.
- Names, addresses and everything else on the Phase 1 list of limits reach the AI as typed.
- Conversations are kept in memory. Restarting the app forgets them, and only the latest 200 stay.
- The AI sees the latest 20 messages of a conversation, not older ones.

## Phase 4: chat page

### Choices worth remembering

- **The labels are the only strong colour.** Each type of data has its own, and removed passwords
  and keys are black strips. The label's text names the type too, so nobody depends on colour.
- **Replies are plain text.** React never treats them as HTML, and the AI is asked not to use
  Markdown.
- **The logic is separate from the page.** `labels.ts`, `api.ts` and `chat.ts` are tested without a
  browser.
- **Nothing is stored in the browser.** Reloading the page forgets the chat.
- **Port 8010 for the backend**, because port 8000 is used by many other projects.

### Known limits

- "New chat" and reloading the page cannot be undone. Saved chats come in Phase 5.
- After a restart of the backend, the next message starts a new conversation, so the label numbers
  begin at 1 again.
- The page has a light look only.

## To do later

- Phase 5: count requests per user instead of per network address, and limit login attempts.
- Phase 9: switch `/docs` off on the public site, because it loads scripts from another website.
- Phase 9: set a maximum request size on the web server. Today a huge request is read in full
  before its length is checked.
- Phase 9: check that Groq accepts the hosting service, because it blocks some networks.
- The tests show one warning: the test helper `httpx` is being replaced by `httpx2`.
