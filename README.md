# PUMA restock alert → WhatsApp

Every 10 minutes, GitHub Actions opens the product pages in `products.json` in a headless browser.
When a size you want comes in stock, it sends you a WhatsApp message through [CallMeBot](https://www.callmebot.com/blog/free-api-whatsapp-messages/).
You get one alert per restock. If the size sells out and comes back, you get another alert.

## One-time setup

1. **Get a CallMeBot key.** Save **+34 644 71 81 99** in your contacts. Then send it this WhatsApp message:
   `I allow callmebot to send me messages`
   It replies with your API key. (If that number has changed, check the CallMeBot page linked above.)
2. **Add two secrets.** Go to the repo → **Settings → Secrets and variables → Actions → New repository secret**:
   - `CALLMEBOT_PHONE`: your number with country code, e.g. `+91XXXXXXXXXX`
   - `CALLMEBOT_APIKEY`: the key from step 1
3. **Send a test message.** Go to **Actions → Check stock → Run workflow** and tick *Only send a test WhatsApp message*.

## Watch more shoes / sizes

Edit `products.json`. Use the product URL with `?swatch=<colour>`, and give sizes exactly as the site shows them (`UK 8`, `UK 8.5`, …):

```json
[
  {
    "name": "PUMA Palermo - Ruby Shimmer-Alpine Snow",
    "url": "https://in.puma.com/in/en/pd/palermo-sneakers/396463?swatch=65",
    "sizes": ["UK 8"]
  }
]
```

Only in.puma.com product pages are supported right now. Other sites need their own reader.

## Run locally

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/playwright install chromium
DRY_RUN=1 .venv/bin/python check_stock.py   # prints instead of sending
```

## Notes
- GitHub turns off scheduled workflows after 60 days with no activity in the repo. Any commit, including the bot's state updates, resets that timer. If runs stop, re-enable the workflow under **Actions**.
- If a run fails, for example because PUMA blocks GitHub's servers or changes its page, GitHub emails you.
