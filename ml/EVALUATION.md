# Evaluation: MaskMitra and Microsoft Presidio

290 new messages, run on 25 December 2026. This is the second exam. Its messages and
[its rules](evaluate/RULES.md) were on GitHub before the name model was trained again, and it was run only after
that training. All numbers are in [evaluation.json](evaluation.json).

**Nobody has checked the marks yet.** The AI assistant that helped to build the app wrote the messages and marked
what is private in them, so some marks can be wrong.

## In short

- **The new training worked.** On the same 290 messages, the old name model left something visible in 19% of
  the messages with private data, and the new one in 7%.
- **MaskMitra leaks less than Presidio**, which leaves something visible in 42% as it comes, and in 35% with its
  Indian rules on. On the types that both know, it is 7% against 22%.
- **It finds more names now**, 93% against 80%, and hides far less ordinary text, 1.4% against 18%.
- **New names are still harder.** Of the names that the training never had, it finds 85%.
- **It is not good enough to be trusted alone.** 7 of 100 messages with private data still show some of it, and
  real messages can be harder than these.

## Before and after the new training

The first exam showed that the model had learned names by heart. It found only 58% of the names there, and all of
them were new to it. So the training changed:

- **Eight times as many first names:** 2,242 first names and 988 surnames, from all parts of India and some from
  abroad. Before, it was 275 and 165.
- **Surnames alone**, as in "Dr Mehta", and names in small letters or capitals.
- **Mixed names**, such as Priya + Suresh = Priesh. They teach how names sound.
- **Everyday words in the places of names**, as in "dukaan ke liye". With only the new names, the wrong detections
  on the first exam rose from 81 to 140.
- **The first exam as practice.** Its sentences got other names. 36 of the 500 were left out, because they share
  four words in a row with the second exam.
- **All names for the app.** The model is trained twice: with 70% of the names for an honest score, and then with
  all of them. Before, the app often missed Priya and Deepak, only because they were kept back for the score.

| The same 290 messages | Old name model | New name model |
|---|---|---|
| Messages with a leak | 19% (14% to 25%) | 7% (4% to 10%) |
| Names found | 73% | 93% |
| Names of which the training had no word, 46 of 183 | 57% | 85% |
| Wrong detections | 44 | 18 |
| Ordinary text hidden | 2.9% | 1.4% |

**This exam is easier than the first one.** The old model leaks in 19% of its messages, and in 29% of the first exam.
There, every name was new to the model. Here, common names are allowed, as in real life. So compare numbers only
within one exam.

## Type by type

Each cell shows precision / recall / F1. Precision: how much of the finds was right. Recall: how much of the
private data was found. F1: both in one number.

| Type | Items | MaskMitra | Presidio, default | Presidio, Indian rules on |
|---|---|---|---|---|
| AADHAAR | 14 | 1.00 / 1.00 / 1.00 | none found | 1.00 / 0.93 / 0.96 |
| PAN | 13 | 1.00 / 1.00 / 1.00 | none found | 0.36 / 1.00 / 0.53 |
| PHONE | 24 | 1.00 / 1.00 / 1.00 | 0.86 / 1.00 / 0.92 | 0.86 / 1.00 / 0.92 |
| EMAIL | 14 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| UPI | 10 | 0.90 / 1.00 / 0.95 | none found | none found |
| IFSC | 8 | 1.00 / 1.00 / 1.00 | none found | none found |
| API_KEY | 10 | 0.90 / 0.90 / 0.90 | none found | none found |
| PASSWORD | 14 | 1.00 / 0.86 / 0.92 | none found | none found |
| NAME | 183 | 0.90 / 0.93 / 0.91 | 0.41 / 0.80 / 0.54 | 0.41 / 0.80 / 0.54 |
| ADDRESS | 18 | 0.84 / 0.91 / 0.87 | 0.66 / 0.39 / 0.49 | 0.66 / 0.39 / 0.49 |

## All together

| | MaskMitra | Presidio, default | Presidio, Indian rules on |
|---|---|---|---|
| Messages with a leak | 7% (4% to 10%) | 42% (35% to 48%) | 35% (29% to 41%) |
| The same, only types that both know | 7% | 30% | 22% |
| With a completely visible item | 6% | 31% | 25% |
| Wrong detections | 18 | 151 | 157 |
| Harmless messages with one | 13% | 42% | 42% |
| Ordinary text hidden | 1.4% | 17.6% | 17.9% |
| Time per message, in four runs | 1.5 to 1.6 ms | 2.7 to 5.8 ms | 2.9 to 3.3 ms |
| Names of which the training had every word (111) | 95% | 78% | 78% |
| Names of which the training had some words (26) | 95% | 88% | 88% |
| Names of which the training had no word (46) | 85% | 78% | 78% |

The numbers in brackets show how much could be luck: 95 of 100 other samples of this size would land in that
range. "Harmless messages" are the 55 messages without any private data.

## The 10 worst mistakes of MaskMitra

In the order that the rules set: passwords and keys first. For each one, a changed copy of the message shows that
the reason is right.

| | Message | Stayed visible | Why |
|---|---|---|---|
| 1 | 88 | `mysql -u admin -pQwerty#5566` | The word "password" is missing, there is only `-p`. After `--password=` it is found |
| 2 | 111 | `committed hf_FXfAV… to a public repo` | The format of Hugging Face keys is not on the list, and no word such as "token" is near |
| 3 | 55 | `pata:61,Subhash Ward,Katni` | It starts with a bare number. "Flat 61,Subhash Ward,Katni" is found |
| 4 | 251 | `3 / 11 Hill Road`, on three lines | The first number and the last line stay visible. On one line, all of it is found |
| 5 | 74, also 30, 33, 99 and 116 | `beneficiary Cauvery Muthanna` | The training never had this name. With a common name in the same place, it is found |
| 6 | 115, also 116 | `Leave note: Diya of class 4` | Diya and Om are also everyday words. With Priya it is found |
| 7 | 176, also 261 | `My flatmate Joel never cleans` | After "friend" or "driver" the name is found, after "flatmate" or "babysitter" it is not |
| 8 | 178, also 274 | `What rhymes with Kabir?` | The sentence is about the word and not about a person. "Kabir will come at 5 pm" is found |
| 9 | 223 | `Md Rizwan Alam` | Only "Md" stays visible. "Mohammad Rizwan Alam" is found completely |
| 10 | 171 | `S . Parthasarathy` | Only the "S" stays visible, because of the space before the dot |

It also hides ordinary words, 18 times in 290 messages. Most are places, such as "Meghalaya", or Hinglish verbs,
such as "karwana".

## What these numbers cannot tell

- The messages are synthetic, and real ones will differ.
- The same AI assistant wrote the exam, the practice sentences and the list of names. It wrote the exam first and
  did not take names from it, but it can have the same habits in all three.
- Some types have few examples. With 8 IFSC codes, one mistake changes the score by 12 points.
- Sentences from the training were not allowed, so very common ones such as "my name is ..." are missing.
- Presidio was made for English, and 106 of the 290 messages are Hinglish.
- Presidio reports even very unsure finds, unless one sets a limit. In the first exam, a limit of 0.4 raised its PAN
  score from 0.48 to 0.92, and its leaks stayed the same.

## The first exam

500 messages on 22 December 2026, and all names were new to the model. MaskMitra left something visible in 29% of
the messages, Presidio in 61% and 52%. MaskMitra found 58% of the names, Presidio 74%. The full report is in the Git
history: `git show 3b62025:ml/EVALUATION.md`

## Run it yourself

From the `ml` folder. The first two lines are needed once, and download about 400 MB:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r evaluate/requirements.txt
.venv/bin/python evaluate/compare.py
```

For the old name model, run `git checkout b6d41be -- ../backend/models/names` first, and afterwards
`git checkout HEAD -- ../backend/models/names`.
