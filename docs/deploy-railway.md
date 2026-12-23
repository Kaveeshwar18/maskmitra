# Put MaskMitra on the internet with Railway

[Railway](https://railway.com) runs the app and its database, and gives you an address with HTTPS.

**Good to know first**

- These steps follow Railway's documentation of 23 December 2026. **Nobody has tried them with this
  project yet**, so a button can have another name. The image itself was tested with the limits of the
  free plan: 0.5 GB of memory and 1 processor.
- **Costs:** a new account starts with a 30-day trial and $5. After that, the free plan includes $5 of
  usage every month, without a credit card. When it is used up, the app stops until the next month.
- **Do not let people enter real private data.** This is a student project. See "Known limits" in the
  [README](../README.md).

## 1. Make a key

This key encrypts the stored values. Run this on your computer, and keep the result in a password
manager. If it is lost, nobody can read the stored values again.

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Use a new key, not the one from the `.env` on your computer.

## 2. Create the project

1. Log in at https://railway.com with your GitHub account.
2. Click **New Project**, then **GitHub repo**, and choose `maskmitra`. Railway may ask GitHub for
   permission first.
3. Click **Add variables**, not **Deploy Now**. The app cannot start without its settings.
4. Add the database: click **+ New** on the canvas and choose PostgreSQL. It appears as "Postgres".

## 3. Enter the settings

Click the `maskmitra` service, then **Variables**, then **RAW Editor**. Paste this, with your own key:

```text
DATABASE_URL=${{Postgres.DATABASE_URL}}
ENCRYPTION_KEY=put-your-new-key-here
LLM_PROVIDER=mock
CLIENT_ADDRESS_HEADER=X-Real-IP
```

- `DATABASE_URL` stays exactly like this. Railway fills in the address of the database.
- `CLIENT_ADDRESS_HEADER` names the header in which Railway writes the visitor's real address. The limit
  for logins needs it. Without it, all visitors would count as one.
- **Never add `LOCAL_DEVELOPMENT` here.** Without it, the login cookie is sent over HTTPS only.

Then open the menu with the three dots beside `ENCRYPTION_KEY` and choose **Seal**. After that, nobody
can read it on Railway's page, not even you.

## 4. Choose how it runs

In **Settings** of the same service:

- **Serverless**, under Deploy: switch it on. The app then sleeps after some minutes without visitors,
  and uses no memory you pay for. The first visitor afterwards waits a little, or has to load again.
  Railway lets an app sleep when it sends nothing for 5 minutes. Measured on a laptop, this app sent
  nothing in 6 quiet minutes.
- **Healthcheck path**: `/health`
- **Wait for CI**: switch it on. A new version then goes online only if all tests on GitHub pass.

## 5. Start it

1. Click **Deploy** at the top of the canvas, and wait until the service is marked as running.
2. In **Settings**, under **Networking** and **Public Networking**, click **Generate Domain**.
3. Open the address and click **Try the demo**.

From now on, every push to `main` on GitHub goes online by itself.

## 6. Check that it is safe

- [ ] The address starts with `https://`, and `http://` leads there, too.
- [ ] `/docs` behind your address shows "Not Found".
- [ ] In the browser's developer tools, under Cookies, `maskmitra_login` has the marks HttpOnly, Secure and
      SameSite Strict.
- [ ] Eleven logins with a wrong password for one account end in "Please wait 15 minutes".
- [ ] The logs of the service show addresses such as `POST /api/chat`, but never a message.

## 7. Create an admin (optional)

Install [Railway's command line tool](https://docs.railway.com/cli), choose the project, and run the
command inside the app:

```bash
brew install railway
```

```bash
railway login
```

```bash
railway link
```

```bash
railway ssh -- python create_admin.py
```

## 8. Use a real AI (optional)

In **Variables**, set `LLM_PROVIDER` to `groq`, add `LLM_API_KEY` with a key from
https://console.groq.com/keys, seal it, and deploy. Then send a message with made-up data.

If the page says that the AI did not answer, look into the logs. "error 403" means that Groq blocks the
network of the host. Everybody who uses your page shares the limits of your key.

## If something does not work

| What you see | Why, and what to do |
|---|---|
| The service stops right after the start | The last line of its log says what is missing, such as "ENCRYPTION_KEY is empty" |
| "502 Bad Gateway" once, then it works | The app was asleep and is waking up |
| Everybody is logged out | `ENCRYPTION_KEY` was changed. Old chats cannot be read with a new key |
| It never sleeps | Check that Serverless is on. An open page does not keep it awake, a monitoring service does |

## Remove it again

In the project's settings, under **Danger**, delete the whole project. That deletes the database and all
chats, too.
