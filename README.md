# Telegram Translator Bot

Reply to any message in a group with `/translate English` (or Russian, Arabic,
Turkish, Chinese) and the bot detects the source language automatically and
replies with a clean, formatted translation.

## What it looks like

```
🇸🇦 Arabic  →  🇬🇧 English
مرحبا كيف حالك اليوم
┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈
Hello, how are you today?
```

## 1. Create the bot on Telegram

1. Open Telegram, message **@BotFather**
2. Send `/newbot`, follow the prompts, pick a name and username
3. BotFather gives you a token like `123456:ABC-DEF...` — copy it

## 2. Install and configure

```bash
cd telegram-translator
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and paste in your token:

```
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
```

No other keys needed — translation runs on Google Translate (via
`deep-translator`), which is free and doesn't require an API key.

## 3. Run it

```bash
python bot.py
```

The bot will start polling Telegram for messages. Leave this running.

## 4. Add it to a group

1. Open your group in Telegram
2. Add your bot as a member (search its @username)
3. **Important:** message @BotFather → `/mybots` → pick your bot →
   **Bot Settings → Group Privacy → Turn off**
   (Otherwise the bot can't see other people's messages to translate them —
   it will only see commands.)

## 5. Use it

Reply to any message in the group with:

```
/translate English
/translate Russian
/translate Arabic
/translate Turkish
/translate Chinese
```

## Deploying on Railway

This project includes a `Dockerfile` and `railway.toml`, so Railway will
build and run it automatically.

1. Push this folder to a GitHub repo (Railway deploys from GitHub, or you
   can use the Railway CLI to deploy a local folder directly)
2. Go to https://railway.app → **New Project** → **Deploy from GitHub repo**
   (or `railway init` + `railway up` from inside this folder if using the CLI)
3. Once the project is created, open it → **Variables** tab → add:
   ```
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
   ```
4. Railway reads `railway.toml`, builds the `Dockerfile`, and runs
   `python bot.py` automatically. No port needs to be exposed — the bot
   uses polling, not a webhook.
5. Check the **Deployments → Logs** tab — you should see
   `Bot starting…` with no errors.

That's it — the bot now runs 24/7 without your computer needing to be on.

### CLI quickstart (alternative to GitHub)

```bash
npm install -g @railway/cli
railway login
cd telegram-translator
railway init
railway variables set TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
railway up
```

## Notes

- Group privacy must be OFF (step 4) or the bot literally cannot read the
  message you're replying to.
- Costs: $0. Translation uses Google Translate via `deep-translator`, no
  API key or billing needed. It scrapes the public Google Translate
  endpoint, so under very heavy volume it can occasionally rate-limit —
  fine for group-chat-scale use.
- Want more languages? Add them to `LANG_INFO` in `bot.py` (find the
  Google Translate language code for it).
- Language detection uses `langdetect`, which is good but not perfect on
  very short messages (a couple words) — it may occasionally misidentify
  the source language. The translation itself is unaffected either way
  since Google Translate auto-detects independently.
