# Demo in 2 minutes

For an interview or a short video. The left side is what you do, the right side is what you say.

**Before you start:** run `docker compose up` and open http://localhost:8088. With Groq it needs the
internet, and the answers differ a little each time. The demo reply works without. Make the window wide,
and log out if you are logged in. For the dashboard, log in as an admin in a **private window**. In a
normal one, the two logins would replace each other. Send a few messages first, so that it has numbers to show.

| Time | Do | Say |
|---|---|---|
| 0:00 | Show the start page and drag the line slowly to the left, until every value is a label | "People paste phone numbers, PAN and even passwords into AI chatbots. Once it is sent, it is on someone else's computer. MaskMitra sits in between." |
| 0:15 | Click **Try the demo**, open the letter to the bank | "White is my side, blue is the AI's side: it saw labels, no real values. I point at a name, and its label lights up. And the reply has my real values again, because the app put them back." |
| 0:40 | Type in the same chat: `Is 9876543210 my number?` | "The same phone number gets the same label, even when I write it without the space. So the AI can follow the conversation." |
| 0:50 | Open the chat with the password | "Passwords and API keys are different. They are removed for good, never stored, and never put back." |
| 1:00 | New chat, type: `mera naam amit hai, call me on 98765 43210` | "It also works in Hinglish. Fixed rules find numbers and codes. For names and addresses, I trained a small spaCy model on generated sentences." |
| 1:20 | Show the dashboard | "An admin sees only counts, never a message. In the database, messages are masked and real values are encrypted. A test reads every column to prove it." |
| 1:35 | Show the results table in the README | "I compared it with Microsoft Presidio on 290 synthetic messages, with rules that I wrote down before the run. Something private stayed visible in 7% of the messages, with Presidio in 35 to 42%." |
| 1:50 | Stay on the table | "It is not perfect. My first test showed that the model had learned names by heart. So I wrote a new test first, and then trained it with eight times as many names. Now it finds 93% of the names, and 85% of those it has never seen." |

**If something goes wrong:** the picture at the top of the README shows the same chat.

## Questions that often follow

- **What if a detector breaks?** The message is blocked. The original text is never sent on.
- **What if somebody steals the database?** They see labels and encrypted values. They also need the
  key, which is not in the database.
- **Why not simply use Presidio?** It does not know UPI IDs, IFSC codes or passwords, and it hid six
  times as much ordinary text in my test. For English names it is the better choice.
- **Is it ready for a company?** No. It lowers the risk, but it misses things, and masking alone does
  not make a company legally compliant.
