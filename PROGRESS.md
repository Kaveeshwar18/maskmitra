# Progress

| Phase | What it adds | Status |
|---|---|---|
| 1 | Detector and masking | Done, 22 December 2026 |
| 2 | Web API | Done, 22 December 2026 |
| 3 | LLM connection | Done, 22 December 2026. With the real AI since 25 December |
| 4 | Chat page | Done, 22 December 2026 |
| 5 | Database and login | Done, 22 December 2026 |
| 6 | Admin dashboard | Done, 22 December 2026 |
| 7 | Name and address model | Done, 22 December 2026. Trained again with many more names on 25 December |
| 8 | Evaluation | Done, 23 December 2026, except for scoring the AI's answers. Second exam on 25 December |
| 9 | Finish and publish | Done, 23 December 2026. It was online for a day and now runs on localhost only |

## How to run it

**Everything with one command**, from the project folder. Start Docker Desktop first:

- `docker compose up --build`, then open http://localhost:8088. Ctrl+C stops it, and the chats stay.
- Create an admin: `docker compose exec app python create_admin.py`
- `docker compose down -v` deletes the database with all chats for good.

**While changing the code**, each in its own terminal, and open http://localhost:5173:

- Database, from the project folder: `docker compose up -d --wait db`
- Backend, from the `backend` folder:
  `.venv/bin/uvicorn app.main:app --port 8010 --reload --reload-dir app`
- Page, from the `frontend` folder: `npm run dev`

More:

- Tests: `.venv/bin/pytest` in `backend` (364 pass, needs the database) and `npm test` in
  `frontend` (42 pass).
- The web API by itself: http://127.0.0.1:8010/docs
- Terminal demo of the masking: `.venv/bin/python demo.py` in `backend`
- After getting a new version of the code: `.venv/bin/alembic upgrade head` in `backend`
- Look into the database: `docker compose exec db psql -U maskmitra`
- Train the name model again, about 8 minutes, from the `ml` folder. The first line only once:
  `../backend/.venv/bin/pip install -r requirements.txt`
  `../backend/.venv/bin/python train/train.py`
- Compare with Presidio, or score AI answers: see Phase 8 below
- Real AI: in `.env` set `LLM_PROVIDER=groq`, add your key, and start again

## Phase 1: detector and masking

### Choices worth remembering

- **A typed label is swapped for a different one.** If you type `[PAN_1]` yourself, the AI sees
  `[TEXT_1]`, and you get `[PAN_1]` back. Left alone, it would turn into the stored PAN.
- **Unusual spacing needs the right word nearby.** `ABCDE 1234 F` counts only near "PAN", and
  `98 76 54 32 10` only near a word such as "call". Otherwise lists of marks would be hidden.
- **Invisible characters are removed first.** Copied text can have them inside a number, where they
  fooled the detectors. Hindi words and emojis keep the two that they need.
- **Leftovers stay hidden.** In `98765 43210@ybl` the UPI ID `43210@ybl` wins the overlap, but
  `98765` is hidden too, because it is half of a phone number.
- **Loose wording never beats a clear match.** In `wifi password 9876543210` the number is
  treated as a phone number. With "is" or ":" before it, it is a password and is removed for good.
- **A known value stays hidden** for the rest of the conversation, even where no rule spots it.
- **Confidence scores are picked by hand.** They only decide which match wins an overlap.
  Phase 8 measures how accurate the app really is.

### Known limits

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
- **Limits:** 5,000 characters per message, and since Phase 5 120 requests per minute for each user.

## Phase 3: LLM connection

### Choices worth remembering

- **Groq, with the model `openai/gpt-oss-120b`.** It has a free plan, and its agreement says it may
  not train on your text. Groq's own examples still show `llama-3.3-70b-versatile`, which was shut
  down on 16 August 2026.
- **The proof looks at the real request.** The test builds the exact text that would be sent to
  Groq over a whole conversation, and checks that no private value is in it.
- **A failed call saves nothing**, so no question is left without an answer in the conversation.
- **One label never stands for two values**, even if two messages come at once. See Phase 5.
- **Errors from Groq are replaced by our own words**, because its text could repeat the prompt.
- **The rules for the AI come from real answers.** At first it made up labels such as `[BANK_NAME]`,
  wrote `**` around words, mixed Hindi letters into Hinglish, and took a hidden password for the
  mistake in some code. Clearer rules helped, and so did `reasoning_effort` "medium" instead of "low".
- **A misspelled Aadhaar label is repaired.** In 2 of 7 answers the AI wrote `[AADHAR_1]` or
  `[AADHAHRA_1]`, and the number did not come back. No other label uses only the letters A, D, H and R.
- **Groq is reached over IPv4 only.** On a network with broken IPv6, a request took 30 seconds
  instead of 0.3.

### Known limits

- **The AI does not always follow the rules.** It can still leave a gap such as `[Bank Name]` or make up
  a label. It never learns a real value that way, so this costs usefulness and not privacy.
- **Groq's free plan allows 10 messages a minute and 100 a day** (December 2026). It also refuses a
  chat with several very long messages (error 413). Then a new chat helps.
- Groq blocks some networks. With a VPN on, it refused the connection at first (error 403) and
  accepted it later.
- Everything on the lists of limits of Phase 1 and Phase 7 reaches the AI as typed.
- The AI sees the latest 20 messages of a conversation, not older ones.

## Phase 4: chat page

### Choices worth remembering

- **The labels are the only strong colour.** Each type of data has its own, and removed passwords
  and keys are black strips. The label's text names the type too, so nobody depends on colour.
- **Replies are plain text.** React never treats them as HTML, and the AI is asked not to use
  Markdown.
- **The logic is separate from the page.** `labels.ts`, `api.ts` and `chat.ts` are tested without a
  browser.
- **Nothing is stored in the browser** except the login cookie, which scripts cannot read.
- **Port 8010 for the backend**, because port 8000 is used by many other projects.

### Known limits

- The page has a light look only.

## Phase 5: database and login

### Choices worth remembering

- **A chat is always looked up by its ID and its owner together.** Every request goes through one
  function, and somebody else's chat gives the same answer as one that does not exist.
- **Encryption and hash have different jobs.** `encrypted_value` can be turned back into the real
  value. `value_hash` cannot, but it lets the database refuse a second label for the same value.
- **The hash needs a key (HMAC).** A plain hash of a phone number can be undone by trying every
  number. The chat's ID is part of it, so the same number in two chats cannot be linked.
- **One secret, separate keys.** `ENCRYPTION_KEY` gives different keys for values, hashes and logins.
- **The original message is never stored.** An old chat is rebuilt from the masked text and the vault.
- **Everything is saved together, after the AI answered.** A failed call saves nothing, and no
  database connection is in use while waiting.
- **The login token is an encrypted user ID with a time.** It ends after 12 hours. The account is
  looked up on every request, so a deleted account is out at once.
- **Password guessing is limited** to 10 tries per account and 60 per network address in 15 minutes.
- **Tests use the real PostgreSQL**, in a separate database that is removed afterwards.

### Known limits

- Whatever the detectors miss, such as names, is stored readable in the masked message. The account's
  email is readable too, because the login needs it.
- Anyone who has both the database and `ENCRYPTION_KEY` can read the values. If the key is lost,
  nobody can.
- Logging out removes the cookie from the browser. A copy stolen earlier would work until its 12
  hours are over. Stopping that needs a table of logins.
- Creating an account shows whether an email already has one. Hiding that needs confirmation mails.
- Somebody can block the login of an account for 15 minutes by guessing wrong 10 times.
- There is no way yet to change or reset a password, or to delete an account.
- In an old chat, a value typed in two styles shows in its first style, and removed passwords stay
  removed.

## Phase 6: admin dashboard

### Choices worth remembering

- **The server decides who is an admin**, on every request. The page only hides the button.
- **The answer has no room for text.** It holds numbers, days and the names of the types.
- **Checked messages have their own small table**, with a user and a time but no text. Counting the
  saved messages instead would make the totals shrink when somebody deletes a chat.
- **A day starts at midnight in India**, not in UTC.
- **Each bar has the colour of its type**, the same as the labels in the chat. The length shows the number.
- **The chart library is loaded only for the dashboard**, so the chat stays light.

### Known limits

- Counts say something too. With a single user, the numbers are the numbers of that person.
- A message counts once the AI has answered. Blocked and failed messages are not in the totals.
- A wrong detection counts as hidden like a right one. Phase 8 measures how often that happens.
- The type filter does not change "Messages checked", because a message has no type.
- One view can cover at most 366 days.

## Phase 7: name and address model

Scores from `ml/results.json`, counted word by word. F1 joins two questions in one number: how much
of the private text was hidden, and how much of the hidden text was really private.

| | Names, F1 | Addresses, F1 | Messages with a false alarm |
|---|---|---|---|
| **800 generated test sentences** | | | |
| Our model | 0.76 | 0.96 | 16% |
| Ready-made spaCy model | 0.31 | 0.11 | 46% |
| **70 sentences written by hand** | | | |
| Our model | 0.83 | 0.82 | 23% |
| Ready-made spaCy model | 0.33 | 0.28 | 70% |

"False alarm" counts only messages without any private data.

These are the scores of the second training, on 25 December. They are of a model that saw only 70% of the words.
Its test sentences are harder than those of the first training (names 0.80, addresses 0.98), because sentences of
the first exam are among them. On the handwritten sentences it finds 98% of the name words instead of 80%, but it has
more false alarms and misses more addresses there. Phase 8 is the real test.

### Choices worth remembering

- **Transfer learning.** Training starts from spaCy's ready-made English model (MIT licence). From
  zero, names reached 0.70 on the handwritten sentences. From the ready-made model, 0.81.
- **New practice sentences in every round**, so the model cannot learn them by heart.
- **Many names, not a few.** With 275 first names, the model learned the names and not the sentences around them. Now
  there are 2,242 first names and 988 surnames, and mixed ones such as Priya + Suresh = Priesh.
- **Everyday words stand where names stand**, as in "dukaan ke liye". The new names alone found more, but nearly
  doubled the false alarms. These sentences brought them down again.
- **Train twice.** The first model leaves out 30% of the words, for an honest score. The model for the app then learns
  from all of them. Before, common names such as Priya were missing in the app, only because of the score.
- **An everyday word in small letters is never a name by itself.** More is a surname, so "shorter and
  more polite" lost its "more", and the AI signed a letter with it. All scores stayed the same.
- **Names, places and patterns are divided before any sentence is made.** A test checks that the
  groups share nothing, because a shared name would be data leakage.
- **Training stops when validation stops improving** for 3 rounds, and the best round is kept.
- **Ordinary words matter as much as names.** With too few of them, the model decided that every
  unknown word is a name.
- **The fixed rules always win over the model.** Otherwise a password could be stored as a name.
- **A known name stays hidden** in the rest of the chat, even where the model sees only half of it.
- **`NAME_CONFIDENCE` in `.env`** sets how sure the model must be. The default is 0.5. On the
  validation sentences, 0.1 hides 92% of the name words with 22% false alarms, and 0.9 hides 79%
  with 5%.
- **The trained model is in Git** (6 MB), so the app works without training first. The word list that
  spaCy's model brings along was removed, because real email addresses from the web were in it.

### Known limits

- About one in seven new name words is missed, more often in small letters and without words such as
  "naam" around them.
- Some ordinary words are hidden by mistake, mostly unknown ones with a capital letter.
- Names and addresses in Hindi letters are not found. The model never saw any.
- A part of a known name is not linked to it: "Priya Sharma" and "Priya" get two labels.
- Two people with the same name share a label.
- A city alone counts as not private.
- Luck plays a role. Two trainings that differ only in their starting point scored 0.80 and 0.83 for
  names on the handwritten sentences. The one that passed all tests was kept.

## Phase 8: evaluation

The results and the 10 worst mistakes are in [ml/EVALUATION.md](ml/EVALUATION.md).

### What is still open

All commands run from the `ml` folder.

1. **Do the AI's answers stay useful after masking?** Put a Groq key into `.env`, let the AI answer 15
   questions, and score its answers: `../backend/.venv/bin/python evaluate/answers.py ask`, then the
   same with `score`.
2. **A check of the marks.** No person has looked at the 290 messages of the second exam yet. To do it, run
   `../backend/.venv/bin/python evaluate/check_messages.py`, open http://localhost:8020 and use the button
   Change. Then compare again: `.venv/bin/python evaluate/compare.py`

### Choices worth remembering

- **Rules first, results later.** The messages and the rules are one commit, the results another.
- **An exam counts only once.** The first exam showed that names were the weak spot. The training changed because of
  that, so the first exam became practice, and a new exam was written before the training. After its result, nothing
  was changed.
- **Close sentences are left out of the practice.** One author wrote both exams, and some sentences were nearly the
  same. The training skips every old sentence that shares four words in a row with the new exam.
- **Every item counts the same**, and half a phone number counts as half.
- **What is unfair to Presidio is left out or named.** Places alone are neutral, and dates and web addresses
  are not called mistakes.
- **Fake API keys are cut in two in the file** (`~~`), so secret scanners do not raise an alarm.

## Phase 9: finish and publish

### Choices worth remembering

- **One image for the page and the app.** The app hands out the page, too. So there is one address, no
  permissions between websites, and only one thing to put on a host.
- **Every visitor of the demo gets an own account.** With one shared account and a public password,
  visitors would see what others typed.
- **The demo's answers are written by hand**, with labels, and go through the same masking and restoring
  as real ones. They do not count in the dashboard.
- **Queues for what needs much memory.** Under stress, 40 long messages at once crashed the app with
  512 MB. Now one thread runs the name model for everybody, and at most two passwords are checked at
  once. The same stress plus 50 logins needs 306 MB.
- **Two sides on one screen.** White is your side, blue is the AI's. A value and its label have the same colour,
  and pointing at one lights up the other. The browser finds the pairs by laying the two texts side by side
  (`labels.ts`). If they could fit in more than one way, it marks nothing, because a wrong mark would mislead.
- **The start page is plain HTML**, so visitors load no React for it. It is one page, one stylesheet
  (`start.css`) and about 60 lines of script. The app itself lives at `/app/`, and `/app/#demo` opens the demo
  with one click.
- **One frame for every page:** a left edge, a right edge and a line in the middle. On the start page this line can
  be dragged: left of it a message has its real values, right of it the labels. The message stands there twice in
  the same place, and the blue copy is cut at the line (`clip-path`).
- **The line never rests on a letter.** The text stands in two columns with the line between them. While you drag, it
  follows you. When you let go, it moves to the nearest of three places: the left end, the middle or the right end.
- **Text decides how high a part is.** An earlier version used a design kit that made every part exactly one screen
  high. In a lower window the text no longer fitted and lay on top of other text. The kit is gone.
- **The examples on the start page cannot lie.** A test reads them from the page and runs them through the real
  detectors.
- **The pictures of the app on the start page are real screenshots** of the demo.
- **Nothing moves for ever.** The line comes in once, and people who asked their device for less motion see the
  finished state at once.
- **The fonts lie on our own server**, so visitors never contact Google.
- **No page is ever out of date.** A browser may keep our pages, but asks each time if they are the newest. An old
  page looked for files that a new version no longer had, and stayed white. Answers of the API can hold real
  values, so no browser may keep them at all.
- **Safety headers.** The browser runs only scripts from our own address, and other websites cannot show
  the page inside theirs. `/docs` exists only while developing, because it loads scripts from elsewhere.
- **Requests over 100,000 bytes are refused** before they are read. The longest allowed message needs at
  most 60,000.
- **Railway as the host**, chosen on 23 December 2026: free without a credit card, with the database in
  the same place. Render deletes its free database after 30 days, and Hugging Face needs a paid plan.

### Known limits

- **The app is not on the internet.** It was taken offline on 24 December 2026, see docs/deploy-railway.md for
  the way back. Railway's trial ends about 22 January 2027. After that, it needs the Free plan first.
- All limits, such as 20 messages a minute, are counted in the memory of one running app. A restart
  resets them, and a second copy of the app would count for itself.
- One name model for everybody means that long messages wait for each other. 40 at once took 4 seconds
  on one processor.
- When a demo account is deleted after a day, its messages also leave the totals in the dashboard.
- Messages to a real AI from all visitors share the limits of one Groq key.

## To do later

- Score the AI's answers after masking (Phase 8).
- Names: 85% of the names that the model has never seen are found. More kinds of sentences would help next, and then
  a third exam.
- Rules for the causes in the list of the 10 worst mistakes.
- Changing and resetting a password, and deleting an account.
- After publishing: check that Groq accepts the network of the host, because it blocks some.
- The test helper `httpx` is being replaced by `httpx2`.
- Ideas for more: PDFs and pictures, a browser extension, and indirect clues such as "the only dentist in
  my village".
