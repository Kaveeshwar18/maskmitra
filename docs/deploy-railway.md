# Put MaskMitra on the internet with Railway

[Railway](https://railway.com) runs the app and its database, and gives you an address with HTTPS. These
steps put https://maskmitra-production.up.railway.app online on 23 December 2026. It has been offline
since 24 December. What nobody has tried yet is marked.

**Good to know first**

- **Costs:** a new account gets $5 for 30 days, without a credit card. **Then the app stops.** To go on,
  choose the Free plan on Railway's Plans page and deploy again. It includes $5 of usage every month.
  Railway deletes the database 30 days after the trial ends, unless you have changed the plan.
- **Do not invite people to enter real private data.** No detector finds everything, see "Known limits" in the
  [README](../README.md).

## 1. Install the tool and sign in

```bash
brew install railway
```

```bash
railway login
```

## 2. Create the project, the database and the settings

Run these in the project folder:

```bash
railway init --name maskmitra
railway add --database postgres
railway add --service maskmitra \
  --variables 'DATABASE_URL=${{Postgres.DATABASE_URL}}' \
  --variables LLM_PROVIDER=mock \
  --variables CLIENT_ADDRESS_HEADER=X-Real-IP
railway variable set 'ENCRYPTION_KEY=${{secret(43)}}' --skip-deploys --service maskmitra
```

- `DATABASE_URL` is filled in by Railway and stays inside its private network.
- `CLIENT_ADDRESS_HEADER` names the header in which Railway writes the visitor's real address. The limit
  for logins needs it. Without it, all visitors would count as one.
- `ENCRYPTION_KEY` encrypts the stored values. Railway makes a random one, so nobody has to type it.
  Railway describes `secret()` only for templates, but here the key stayed the same after a new start.
  **Copy it from the Variables tab into a password manager.** If it is lost, old chats cannot be read.
- **Never add `LOCAL_DEVELOPMENT` here.** Without it, the login cookie is sent over HTTPS only.

## 3. Start it

On railway.com, open the `maskmitra` service and its **Settings**. Set the **Healthcheck path** to
`/health`, and switch on **Serverless**, so that the app may sleep without visitors. (Here, both were set
through Railway's API. The names of the buttons come from the documentation.)

During the trial, Serverless is switched off here, so that nobody has to wait. That uses roughly $3 to $4 of
the $5. The Free plan always lets the app sleep. Then:

```bash
railway service source connect --repo Kaveeshwar18/maskmitra --branch main --service maskmitra
railway domain --service maskmitra
```

The first command builds and starts the app, in about a minute. The second one prints its address.

**A push to GitHub does not change the site by itself.** This command puts the newest version online:

```bash
railway redeploy --from-source --service maskmitra
```

To make it automatic, Railway needs permission for the repository on GitHub. That was not tried here.

## 4. Check that it is safe

All of this was checked on the public site on 23 December 2026:

| Check | Result |
|---|---|
| `http://` leads to `https://` | Yes |
| `/docs` shows "Not Found" | Yes |
| The login cookie is HttpOnly, Secure and SameSite Strict | Yes |
| A stranger cannot open or delete somebody's chat | Error 404 |
| A normal user cannot see the admin's numbers | Error 403 |
| 11 wrong logins for one account | Stopped at the 11th |
| Many wrong logins with a faked address in the headers | Stopped, too |
| Private values in the logs | None |
| Public access to the database | None |

After testing the login limit, your own address has to wait 15 minutes. A new start clears it, too.

## 5. Create an admin (optional)

Railway needs an SSH key from your computer, only once:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519
railway ssh keys add --key ~/.ssh/id_ed25519.pub --name my-computer
```

Then create the account. The password stays invisible while you type:

```bash
railway ssh --service maskmitra -- python create_admin.py
```

Every email can have only one account, so do not use one that already has a normal account.

## 6. Use a real AI (optional)

In **Variables**, set `LLM_PROVIDER` to `groq`, add `LLM_API_KEY` with a key from
https://console.groq.com/keys, seal it, and deploy. Then send a message with example data.

If the page says that the AI did not answer, look into the logs. "error 403" means that Groq blocks the
network of the host. Everybody who uses your page shares the limits of your key.

## If something does not work

| What you see | Why, and what to do |
|---|---|
| The service stops right after the start | The last line of its log says what is missing, such as "ENCRYPTION_KEY is empty" |
| The first page takes about 20 seconds | The app was asleep and is waking up. Railway says that it can also answer "502" once |
| Everybody is logged out | `ENCRYPTION_KEY` was changed. Old chats cannot be read with a new key |
| It never sleeps | Check that Serverless is on. An open page does not keep it awake, a monitoring service does |

## Take it offline for a while

This stops only the app. The database, the settings and the address stay:

```bash
railway down --service maskmitra
```

`railway redeploy --from-source` from step 3 should put it online again. Nobody has tried that from the offline
state yet.

## Remove it again

In the project's settings, under **Danger**, delete the whole project. That deletes the database and all
chats, too.
