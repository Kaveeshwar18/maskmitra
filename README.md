# MaskMitra: an AI privacy gateway

MaskMitra sits between you and an AI chatbot. It finds private data in your message, swaps it for
labels, and lets the AI see only the labels. When the reply comes back, it puts the real values in
again.

| Step | Text |
|---|---|
| You type | `Write to priya@example.com about PAN ABCDE1234F` |
| The AI sees | `Write to [EMAIL_1] about PAN [PAN_1]` |
| The AI replies | `Dear [EMAIL_1], we received your PAN [PAN_1].` |
| You see | `Dear priya@example.com, we received your PAN ABCDE1234F.` |

**Status:** phases 1 to 7 of 9 are done. You can log in, chat in the browser, and see side by side
what you typed and what the AI saw. Chats are saved, with the real values encrypted.
Admins see a dashboard with counts only. A fake AI is built in, so you can try it without a key. The connection
to a real AI, Groq, follows its documentation but has not been tried with a real key yet.

## Why

People paste private details into chatbots all the time: a phone number in a complaint letter, a
PAN in a tax question. Once it is sent, that text is on someone else's computer. MaskMitra lets
the question through and holds the private part back. It is made for Indian data, in English and
Hinglish.

## How it works

```mermaid
flowchart TD
    A[You type a message] --> B[Detectors find private data]
    B --> C[Masking swaps it for labels]
    C --> D[The AI sees only labels]
    D --> E[Restoring puts the real values back]
    E --> F[You read the reply]
    C -. real values, encrypted .-> V[(Vault in PostgreSQL)]
    V -. real values .-> E
    B -- a detector breaks --> X[Message blocked]
```

## What it finds

| Type | Label | How |
|---|---|---|
| Aadhaar | `[AADHAAR_1]` | 12 digits with a valid checksum, or any 12 digits near the word "Aadhaar" |
| PAN | `[PAN_1]` | 5 letters, 4 digits, 1 letter |
| Phone | `[PHONE_1]` | Indian mobile numbers, with or without +91 |
| Email | `[EMAIL_1]` | Email addresses |
| UPI ID | `[UPI_1]` | `name@bank`, told apart from email |
| IFSC | `[IFSC_1]` | Bank branch codes |
| API key | `[REMOVED_API_KEY]` | Known formats, and random text near words like "key" or "token" |
| Password | `[REMOVED_PASSWORD]` | By the words around it, such as "password is" or "password hai" |
| Name, address | `[NAME_1]`, `[ADDRESS_1]` | Our own small spaCy model, trained on made-up sentences |

Passwords and API keys are removed for good. They are never stored and never put back.

## Project outline

| Phase | What it adds | Status |
|---|---|---|
| 1. Detector and masking | Finds private data, swaps it for labels, and swaps it back | Done |
| 2. Web API | `/health` and `/api/mask`, with errors that never repeat a message | Done |
| 3. LLM connection | `/api/chat`, with a fake AI for testing and Groq as the real one | Done |
| 4. Chat page | "What you typed" beside "What the AI saw" | Done |
| 5. Database and login | User accounts, and real values stored encrypted | Done |
| 6. Admin dashboard | Counts by type and by day, never messages | Done |
| 7. Name and address model | A spaCy model trained on made-up sentences | Done |
| 8. Evaluation | 500 labelled test messages, compared with Microsoft Presidio | Next |
| 9. Finish and publish | Docker, a deployment guide and a demo | Planned |

## How good is it?

500 new, made-up messages in English and Hinglish, compared with Microsoft Presidio. The rules were
written before the first run, and the app was not changed afterwards.

| | MaskMitra | Presidio, default | Presidio, Indian rules on |
|---|---|---|---|
| Messages in which something private stays visible | 29% | 61% | 52% |
| The same, only for types that both tools know | 33% | 50% | 37% |
| Ordinary text hidden by mistake | 2.5% | 15.0% | 15.6% |
| Time per message, in four runs | 2.3 to 2.5 ms | 2.9 to 3.4 ms | 3.0 to 4.0 ms |

It is strong on Aadhaar, PAN, UPI and IFSC, and weak on names: it finds 58% of them, Presidio 74%. The
[full report](ml/EVALUATION.md) has every type, the 10 worst mistakes, and what the numbers cannot tell.

## Folders

```text
backend/
  app/
    detection/   one small file per data type
    masking/     labels, masking, restoring, and the vault
    llm/         one socket for any AI, the fake AI, and Groq
    api/         web addresses such as /api/chat
    core/        settings, limits, safe logging, encryption and logins
    db/          the tables, accounts and saved conversations
  migrations/    the steps that create the tables
  tests/
  demo.py        try the masking in the terminal
  create_admin.py
frontend/
  src/           the chat page, in React
  models/names/  the trained name and address model
ml/
  train/         word lists, sentence maker and training
  evaluate/      the comparison with Microsoft Presidio, and its rules
  data/          500 test messages, and the check sentences of the training
  results.json   scores of the last training
docker-compose.yml   the PostgreSQL database
PROGRESS.md      status, choices made, and all known limits
```

## Try it

Tested with Python 3.12, Node.js 24 and Docker on macOS. First the settings and the database:

```bash
git clone https://github.com/Kaveeshwar18/maskmitra.git
cd maskmitra
cp .env.example .env                 # then fill in the two secrets, as the file explains
docker compose up -d --wait          # start the database
```

Then the backend:

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic upgrade head       # create the tables

.venv/bin/pytest                     # run the tests
.venv/bin/python demo.py             # try it in the terminal
.venv/bin/uvicorn app.main:app --port 8010    # start the web API
```

And the chat page, in a second terminal:

```bash
cd maskmitra/frontend
npm install
npm test                             # run the tests
npm run dev                          # start the page
```

Open http://localhost:5173 and create an account. A made-up email works. The web API by itself is at
http://127.0.0.1:8010/docs. An admin account can only be made with
`.venv/bin/python create_admin.py` in the `backend` folder.

To use a real AI, set `LLM_PROVIDER=groq` in `.env`, add a key from https://console.groq.com/keys, and restart the web API. If Groq answers with error 403,
switch off your VPN.

## Safety rules in the code

- The AI only receives masked text, earlier messages included. A test checks the exact text that
  would be sent.
- If a detector breaks, the message is blocked. The original text is never sent on.
- The database holds masked messages only. Real values are in a separate table, encrypted. A test
  reads every column of every table and looks for private values.
- You can reach only your own chats. The server checks it on every request, and somebody else's chat
  looks like one that does not exist.
- Admins see counts only. A normal user who asks for them gets error 403.
- Passwords are stored as Argon2 hashes, and the login cookie cannot be read by scripts.
- Error replies and logs never contain the message.
- The page shows AI replies as plain text, so a reply can never run code in it.
- If you type a label such as `[PAN_1]` yourself, it is treated as plain text and never reveals a
  stored value.
- Code, tests and examples use fake data only.

## Known limits

- No detector finds everything. For example, a password in loose wording can get through, as in
  "she told me her password, butterfly".
- Names and addresses are found by a small model, which misses some and sometimes hides an ordinary
  word. A missed name reaches the AI and the database as typed, so use fake data only.
- In 3 of 10 test messages with private data, some of it stayed visible. See "How good is it?"
- Masking lowers the risk, but it does not by itself make a company legally compliant.

The full list is in [PROGRESS.md](PROGRESS.md).
