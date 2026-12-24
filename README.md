# MaskMitra: an AI privacy gateway

**Try it on your own computer:** see [Run it yourself](#run-it-yourself).

Ask an AI chatbot without giving yourself away. MaskMitra finds private data in your message, swaps
it for labels, and lets the AI see only the labels. When the reply comes back, it puts your real
values in again. It is made for Indian data, in English and Hinglish.

![The start page: one message with a line in the middle. Left of it stand the real values, right of it the labels that the AI gets](docs/start.jpg)

![The chat: what you typed on the left, what the AI saw on the right, and the reply with your real values](docs/chat.jpg)

## The problem

People paste private details into chatbots all the time: a phone number in a complaint letter, a PAN
in a tax question, a password in a line of code. Once it is sent, that text is on someone else's
computer. Microsoft Presidio, a well-known tool against this, does not know UPI IDs or IFSC codes, and
it takes many Hinglish words for names.

## Run it yourself

You need [Docker](https://www.docker.com/products/docker-desktop/) and Python 3.

```bash
git clone https://github.com/Kaveeshwar18/maskmitra.git
cd maskmitra
python3 make_env.py          # once: creates the settings with two random secrets
docker compose up --build    # starts the database, the app and the page
```

Open http://localhost:8088 and click **Try the demo**. The first start takes some minutes, because it
downloads everything. Ctrl+C stops it, and your chats stay.

- **An admin account**, for the dashboard: `docker compose exec app python create_admin.py`
- **A real AI**: the built-in demo reply needs no key. For real answers, set
  `LLM_PROVIDER=groq` and your key from https://console.groq.com/keys in `.env`, then start again.
- **On the internet**: see the [guide for Railway](docs/deploy-railway.md).

## How it works

```mermaid
flowchart TD
    You(["You, in the browser"]) -->|message| App["Web app: login and limits"]
    App --> Detect["Detectors: 8 rules and a spaCy model"]
    Detect --> Mask["Masking: values become labels"]
    Mask -->|labels only| AI(["AI: Groq, or the demo reply"])
    AI -->|reply with labels| Restore["Restoring: labels become values"]
    Restore -->|reply with your values| You
    Mask -->|masked messages, encrypted values| DB[("PostgreSQL")]
    DB --> Restore
    Detect -.->|if a detector breaks| Stop["Message blocked"]
```

| Step | Text |
|---|---|
| You type | `Write to priya@example.com about PAN ABCDE1234F` |
| The AI sees | `Write to [EMAIL_1] about PAN [PAN_1]` |
| The AI replies | `Dear [EMAIL_1], we received your PAN [PAN_1].` |
| You see | `Dear priya@example.com, we received your PAN ABCDE1234F.` |

**Built with** Python, FastAPI, PostgreSQL, SQLAlchemy, spaCy, React, TypeScript, Tailwind CSS and Docker.

## What it finds

| Type | Label | How |
|---|---|---|
| Aadhaar | `[AADHAAR_1]` | 12 digits with a valid checksum, or any 12 digits near the word "Aadhaar" |
| PAN | `[PAN_1]` | 5 letters, 4 digits, 1 letter |
| Phone | `[PHONE_1]` | Indian mobile numbers, with or without +91 |
| Email | `[EMAIL_1]` | Email addresses |
| UPI ID | `[UPI_1]` | `name@bank`, told apart from email |
| IFSC | `[IFSC_1]` | Bank branch codes |
| Name, address | `[NAME_1]`, `[ADDRESS_1]` | Our own small spaCy model, trained on generated sentences |
| API key | `[REMOVED_API_KEY]` | Known formats, and random text near words like "key" or "token" |
| Password | `[REMOVED_PASSWORD]` | By the words around it, such as "password is" or "password hai" |

Passwords and API keys are removed for good. They are never stored and never put back.

## How good is it?

290 new, synthetic messages in English and Hinglish, compared with Microsoft Presidio. The messages and the
rules were fixed before the last training, and nothing was changed after the run.

| | MaskMitra | Presidio, default | Presidio, Indian rules on |
|---|---|---|---|
| Messages in which something private stays visible | 7% | 42% | 35% |
| The same, only for types that both tools know | 7% | 30% | 22% |
| Names found | 93% | 80% | 80% |
| Ordinary text hidden by mistake | 1.4% | 17.6% | 17.9% |
| Time per message, in four runs | 1.5 to 1.6 ms | 2.7 to 5.8 ms | 2.9 to 3.3 ms |

This is the second exam. The first one showed that the name model had learned names by heart. After a better
training, 7% of the messages leak instead of 19%, both measured on the new messages. A name that it has never seen
is still harder: it finds 85% of those. The [full report](ml/EVALUATION.md) has every type, the 10 worst mistakes,
and what the numbers cannot tell.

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
- Code, tests, demo and pictures use synthetic data only.

![The dashboard for admins, with counts by type and by day](docs/dashboard.jpg)

The numbers in this picture are sample data.

## Known limits

- **No detector finds everything.** In 7 of 100 test messages with private data, some of it stayed
  visible. A value that is missed reaches the AI and the database as typed, so leave out what must never leak.
- **The test messages are synthetic.** Real messages can give other results.
- **Masking lowers the risk, but it does not by itself make a company legally compliant.**
- Not in the list of types, so never hidden: bank accounts, card numbers, PINs and dates of birth.
- Names and addresses in Hindi letters are not found.
- The AI does not always follow its rules. It can make up a label or leave a gap such as `[Bank Name]`.
- Groq's free plan allows 10 messages a minute and 100 a day, and refuses very long chats.

All limits and the reasons behind every choice are in [PROGRESS.md](PROGRESS.md).

## For developers

Three parts, each in its own terminal, so that every change shows at once. Tested with Python 3.12 and
Node.js 24 on macOS.

```bash
docker compose up -d --wait db       # only the database
```

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic upgrade head       # create the tables
.venv/bin/uvicorn app.main:app --port 8010 --reload --reload-dir app
```

```bash
cd frontend
npm install
npm run dev                          # http://localhost:5173
```

Tests: `.venv/bin/pytest` in `backend` and `npm test` in `frontend`. The web API is described at
http://127.0.0.1:8010/docs while you develop.

```text
backend/
  app/
    detection/     one small file per data type, and the name model
    masking/       labels, masking, restoring, and the vault
    llm/           one socket for any AI, the demo reply, and Groq
    api/           web addresses such as /api/chat
    core/          settings, limits, safe logging, encryption and logins
    db/            the tables, accounts, saved chats and the demo
  migrations/      the steps that create the tables
  models/names/    the trained name and address model
  tests/
frontend/
  index.html       the start page, in plain HTML (its styles are in public/start.css)
  app/index.html   the app with login, chat and dashboard, in React (src/)
  public/          styles, fonts, pictures of the app, and logos of the tools
ml/
  train/           word lists, sentence maker and training
  evaluate/        the comparison with Presidio, and its rules
  data/            the messages of both exams, and the check sentences of the training
docs/              pictures, the Railway guide and a 2-minute demo script
Dockerfile         builds the page and the app into one image
```

The name model starts from [spaCy's](https://spacy.io) `en_core_web_sm`, which is
[MIT licensed](backend/models/names/LICENSE). The fonts Funnel Display, Funnel Sans
and DM Mono are under the [Open Font License](frontend/public/fonts). The logos of the tools come from
[SVG Logos and Simple Icons](frontend/public/icons/icons-credits.json) (CC0) and belong to their owners.
