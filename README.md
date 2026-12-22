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

**Status:** phases 1 to 4 of 9 are done. You can chat in the browser and see, side by side, what you
typed and what the AI saw. A fake AI is built in, so you can try it without a key. The connection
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
    C -. real values .-> V[(Vault)]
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
| Name, address | `[NAME_1]`, `[ADDRESS_1]` | Planned for phase 7, with a trained model |

Passwords and API keys are removed for good. They are never stored and never put back.

## Project outline

| Phase | What it adds | Status |
|---|---|---|
| 1. Detector and masking | Finds private data, swaps it for labels, and swaps it back | Done |
| 2. Web API | `/health` and `/api/mask`, with errors that never repeat a message | Done |
| 3. LLM connection | `/api/chat`, with a fake AI for testing and Groq as the real one | Done |
| 4. Chat page | "What you typed" beside "What the AI saw" | Done |
| 5. Database and login | User accounts, and real values stored encrypted | Next |
| 6. Admin dashboard | Counts by type and by day, never messages | Planned |
| 7. Name and address model | A spaCy model trained on made-up sentences | Planned |
| 8. Evaluation | 500 labelled test messages, compared with Microsoft Presidio | Planned |
| 9. Finish and publish | Docker, a deployment guide and a demo | Planned |

## Folders

```text
backend/
  app/
    detection/   one small file per data type
    masking/     labels, masking, restoring, and the vault
    llm/         one socket for any AI, the fake AI, and Groq
    api/         web addresses such as /api/chat
    core/        settings, limits and safe logging
    db/          conversations, in memory until phase 5
  tests/
  demo.py        try the masking in the terminal
frontend/
  src/           the chat page, in React
ml/              phases 7 and 8
PROGRESS.md      status, choices made, and all known limits
```

## Try it

Tested with Python 3.12 and Node.js 24 on macOS. First the backend:

```bash
git clone https://github.com/Kaveeshwar18/maskmitra.git
cd maskmitra/backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/pytest                     # run the tests
.venv/bin/python demo.py             # try it in the terminal
.venv/bin/uvicorn app.main:app --port 8010    # start the web API
```

Then the chat page, in a second terminal:

```bash
cd maskmitra/frontend
npm install
npm test                             # run the tests
npm run dev                          # start the page
```

Open http://localhost:5173 to chat, or http://127.0.0.1:8010/docs to try the web API directly.

To use a real AI, run `cp .env.example .env` in the project folder, set `LLM_PROVIDER=groq`, add a
key from https://console.groq.com/keys, and restart the web API. If Groq answers with error 403,
switch off your VPN.

## Safety rules in the code

- The AI only receives masked text, earlier messages included. A test checks the exact text that
  would be sent.
- If a detector breaks, the message is blocked. The original text is never sent on.
- Error replies and logs never contain the message.
- The page shows AI replies as plain text, so a reply can never run code in it.
- If you type a label such as `[PAN_1]` yourself, it is treated as plain text and never reveals a
  stored value.
- Code, tests and examples use fake data only.

## Known limits

- No detector finds everything. For example, a password in loose wording can get through, as in
  "she told me her password, butterfly".
- Names and addresses reach the AI as typed until phase 7, so use fake data only.
- Accuracy on realistic messages has not been measured yet. That is phase 8.
- Masking lowers the risk, but it does not by itself make a company legally compliant.

The full list is in [PROGRESS.md](PROGRESS.md).
