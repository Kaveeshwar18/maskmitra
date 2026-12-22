# Progress

| Phase | What it adds | Status |
|---|---|---|
| 1 | Detector and masking | Done, 22 December 2026 |
| 2 | Web API | Done, 22 December 2026 |
| 3 | LLM connection | Next |
| 4 | Chat page | |
| 5 | Database and login | |
| 6 | Admin dashboard | |
| 7 | Name and address model | |
| 8 | Evaluation | |
| 9 | Finish and publish | |

## How to run it

Run these from the `backend` folder:

- Tests: `.venv/bin/pytest` (197 pass)
- Web API: `.venv/bin/uvicorn app.main:app --reload --reload-dir app`, then open
  http://127.0.0.1:8000/docs
- Terminal demo: `.venv/bin/python demo.py`
- On a new computer, first: `python3.12 -m venv .venv` and then
  `.venv/bin/pip install -r requirements.txt`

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

### To do later

- Phase 5: count requests per user instead of per network address, and limit login attempts.
- Phase 9: switch `/docs` off on the public site, because it loads scripts from another website.
  Also set a maximum request size on the web server. Today a huge request is read in full before
  its length is checked.
- The tests show one warning: the test helper `httpx` is being replaced by `httpx2`.
