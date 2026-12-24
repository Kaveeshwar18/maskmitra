# Evaluation: MaskMitra and Microsoft Presidio

500 new messages, run on 22 December 2026. The rules are in [evaluate/RULES.md](evaluate/RULES.md), and
they were written before the first run. All numbers are in [evaluation.json](evaluation.json).

**Seen by a person:** 100 of the 500 messages, chosen at random. No mistake in the marks was reported.
This was a quick look and not a careful check, so some marks can still be wrong.

## In short

- **MaskMitra leaks less.** In 29% of the messages with private data, some of it stays visible. With Presidio
  as it comes it is 61%, and 52% with its Indian rules on.
- **Most of that lead comes from types that Presidio does not know**: UPI IDs, IFSC codes, passwords and
  API keys. On the types that both know, it is 33% against 37%, which is too close to call.
- **Presidio finds more names**, 74% against 58%. But it also hides far more ordinary text, 15% against
  2.5%, often Hinglish words that it takes for people.
- **Neither is good enough to be trusted alone.** With MaskMitra, about 3 of 10 messages with private data
  still show some of it.

## Type by type

Each cell shows precision / recall / F1. Precision: how much of the finds was right. Recall: how much of the
private data was found. F1: both in one number.

| Type | Items | MaskMitra | Presidio, default | Presidio, Indian rules on |
|---|---|---|---|---|
| AADHAAR | 31 | 1.00 / 1.00 / 1.00 | none found | 1.00 / 0.84 / 0.91 |
| PAN | 31 | 1.00 / 0.97 / 0.98 | none found | 0.33 / 0.90 / 0.48 |
| PHONE | 62 | 0.98 / 0.90 / 0.94 | 0.91 / 0.97 / 0.94 | 0.91 / 0.97 / 0.94 |
| EMAIL | 42 | 0.98 / 0.95 / 0.96 | 0.98 / 0.95 / 0.96 | 0.98 / 0.95 / 0.96 |
| UPI | 22 | 0.91 / 0.95 / 0.93 | none found | none found |
| IFSC | 27 | 1.00 / 0.93 / 0.96 | none found | none found |
| API_KEY | 29 | 1.00 / 0.89 / 0.94 | none found | none found |
| PASSWORD | 37 | 0.96 / 0.68 / 0.79 | none found | none found |
| NAME | 238 | 0.62 / 0.58 / 0.60 | 0.31 / 0.74 / 0.44 | 0.31 / 0.74 / 0.44 |
| ADDRESS | 65 | 0.84 / 0.71 / 0.77 | 0.64 / 0.26 / 0.37 | 0.64 / 0.26 / 0.37 |

## All together

| | MaskMitra | Presidio, default | Presidio, Indian rules on |
|---|---|---|---|
| Messages with a leak | 29% (25% to 34%) | 61% (56% to 66%) | 52% (47% to 57%) |
| The same, only types that both know | 33% | 50% | 37% |
| With a completely visible item | 26% | 40% | 32% |
| Wrong detections | 81 | 310 | 326 |
| Harmless messages with one | 17% | 33% | 35% |
| Ordinary text hidden | 2.5% | 15.0% | 15.6% |
| Time per message, in four runs | 2.3 to 2.5 ms | 2.9 to 3.4 ms | 3.0 to 4.0 ms |

The numbers in brackets show how much could be luck: 95 of 100 other samples of this size would land in that
range. The speed changes a little with every run, so the table shows the range. "Harmless messages" are the 118 messages without any private data.

## The 10 worst mistakes of MaskMitra

In the order that the rules set: passwords and keys first. For each one, a changed copy of the message shows
that the reason is right. Number 2 is found only with "is" before it and quotes around it.

| | Message | Stayed visible | Why |
|---|---|---|---|
| 1 | 64, also 113, 230 and 453 | `the login is ops@example.com / Falcon!Nest3` | The word "password" is not right next to it. A password has no fixed shape, so the rule depends on that word |
| 2 | 134, also 181 | `gmail app password qkzt vbma wyhd rjxu` | The password has spaces. Without quotes, the rule cannot know where it ends |
| 3 | 149, also 273 | `set the tablet password to dinosaur` | An ordinary word after loose wording. The rule leaves such words alone, or it would hide "password to continue" |
| 4 | 384 | `finance share Ledger_2025! and payroll share PayDay_2025!` | Two passwords, but the word "passwords" stands only once, far before. It even hid the word "finance" by mistake |
| 5 | 12 | `&appid=bb3a8d27…` | The rule looks for words such as "key" or "token". It does not know "appid" |
| 6 | 28, also 444 | `My teammate pasted gsk_MEpN…` | The formats of Groq and SendGrid keys are not on the list, and no word such as "key" is near |
| 7 | 496, also 414 for IFSC | `panITHPI4623Maur aadhaar` | It is glued to other words. The rule wants a PAN to stand alone |
| 8 | 69, also 49 and 398 | `chandni.fashions @ ybl` | Spaces inside, here around the @ |
| 9 | 100, also 49 and 416 | `(71374) 70459` | Brackets, dots and line breaks inside a phone number are not on the list of separators |
| 10 | 278, also 303 | `mera number 7 8 3 6 4 4 7 6 8 9` | Such unusual groups only count near a word like "call" or "phone". "Number" is not one of them |

## The most common mistakes: names and addresses

91 of the 138 leaked items are names, and 23 are addresses. 86 of the names were missed completely.

**The reason is a form of overfitting.** When each of these 86 names is replaced by a name from the training,
in the same sentence, 76 of them are found. So the model learned the names more than the sentences around
them. The same happens with the 14 addresses it missed completely: with an address in the style of the
training, all 14 are found.

It also hides ordinary words, 81 times in 500 messages. 75 of these were taken for names, such as "Newton",
"Jhansi" or "shayari".

In Phase 7, names reached 0.80 and addresses 0.98. Here it is 0.60 and 0.77. The counting is a little
different, but the main reason is that the sentences of Phase 7 were too similar to the training.

## What these numbers cannot tell

- The messages are synthetic: the AI assistant that also helped to build the app wrote them. Real messages will differ.
- Some types have few examples. With 22 UPI IDs, one more mistake changes the score by almost 5 points.
- Sentences from the training were not allowed, so very common ones such as "my name is ..." are missing.
- Presidio was made for English, and 189 of the 500 messages are Hinglish.
- Presidio reports even very unsure finds, unless one sets a limit. With a limit of 0.4 its PAN score rises
  from 0.48 to 0.92, and its leaks stay at 52%. This was checked once, outside the exam.

## Run it yourself

From the `ml` folder. The first two lines are needed once, and download about 400 MB:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r evaluate/requirements.txt
.venv/bin/python evaluate/compare.py
```
