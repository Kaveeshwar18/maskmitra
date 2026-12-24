# Rules of the comparison

Written on 22 December 2026, **before the first run**. The Git history shows the order: this file and
the messages came first, the results later. The app is not changed because of the results.

## The systems

1. **MaskMitra**, with the settings of `.env.example`.
2. **Presidio, default**: Microsoft Presidio exactly as it starts by itself.
3. **Presidio, Indian rules on**: the same, plus all of its detectors for India.

All three get the same 500 messages, one at a time, on the same computer.

## The messages

- They are in `data/test_messages.jsonl`. Private parts are marked, as in `[PHONE 98765 43210]`.
- An AI assistant, the same one that helped to build the app, wrote the first version. A person checks
  at least 100 of them by hand.
- No name, address part or sentence pattern of the training is used again. Well-known cities are the
  exception, because Indian addresses without them would be strange.
- All data is made up. The Aadhaar numbers start with 9999, which is used for test numbers.

## What counts as private

- The ten types that MaskMitra promises to find.
- A name without its title: in "Dr Mehta", only "Mehta".
- An address needs more than an area: "Flat 9, Kasba, Kolkata" is one, "Kasba, Kolkata" is not.

Two marks are neutral, so finding them is neither right nor wrong:

- `[PLACE Pune]`: a place alone. Presidio hides every place on purpose, and we do not. But taking a
  place for a **person** is a mistake.
- `[OTHER 4471]`: private in some way, but no type that MaskMitra promises, such as a bank account.

## How it is counted

Letters and digits count, spaces and signs do not.

- **Recall**: how much of each private item was hidden, with the right type. Half a phone number counts
  as half. The average over all items of a type.
- **Precision**: how much of each find was really private, with the right type. The average over all
  finds of a type.
- **F1**: both in one number. It is low if either one is low.
- **Leak**: a private item of which any letter or digit stays visible. Here the type does not matter, and
  everything a system finds counts, also dates or web addresses. "Completely visible" is counted, too.
- **Wrong detection**: a find that touches nothing private. Only types that MaskMitra also has are
  counted. Dates, web addresses and so on are not held against Presidio.
- **Ordinary text hidden**: the share of all ordinary letters and digits that disappeared, by any find.
- **Speed**: average time for one message, after a warm-up.

Presidio's types are matched like this: PERSON is NAME, LOCATION is ADDRESS, PHONE_NUMBER is PHONE,
EMAIL_ADDRESS is EMAIL, IN_PAN is PAN, IN_AADHAAR is AADHAAR. It has no detector for UPI IDs, IFSC codes,
passwords or most API keys.

## The ten worst mistakes

They are taken from MaskMitra's leaks in a fixed order: passwords and API keys, then Aadhaar and PAN, then
UPI, IFSC, phone and email, then addresses and names. Completely visible items come before partly visible
ones. Each different cause is listed once.

# The second exam

Written on 25 December 2026, **before the new training**. Again, the Git history shows the order.

The first exam showed that the name model knew too few names, so the training gets many more. After that,
the first exam is not fair any more: its mistakes are known. It may be used for practice from now on.

- The 290 new messages are in `data/exam_2.jsonl`. The marks and the counting stay the same.
- **Names are as people have them.** Common ones are allowed, even if the training has them, because real
  users have common names too. The recall for names of which the training had no word is reported by itself.
- The new names for the training are not chosen by looking at these messages.
- No sentence pattern of the training is used again, neither of the old training nor of the new one.
- Four systems take it: MaskMitra with the old name model, MaskMitra with the new one, and Presidio with
  and without its Indian rules.
- The training is finished before the exam is run. Whatever it shows, the model is not changed because of it.
- The same AI assistant as before wrote the messages, and no person has checked the marks.
