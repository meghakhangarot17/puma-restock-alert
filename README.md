# PUMA restock alert → phone notification

Every 10 minutes, GitHub Actions opens the product pages in `products.json` in a headless browser.
When a size you want comes in stock, it sends a push notification to your phone through [ntfy](https://ntfy.sh). Tap the notification to open the product page.
You get one alert per restock. If the size sells out and comes back, you get another alert.

## One-time setup

1. Install the **ntfy** app (App Store / Google Play), tap **+**, and subscribe to your topic name.
   Use a long random name: anyone who knows the name can read the topic.
2. In the repo, go to **Settings → Secrets and variables → Actions** and add the secret `NTFY_TOPIC` with the same topic name.
3. Go to **Actions → Check stock → Run workflow**, tick *Only send a test notification*, and run it.

Optional: you can also get alerts on WhatsApp through CallMeBot. Add the `CALLMEBOT_PHONE` and `CALLMEBOT_APIKEY` secrets, and alerts go to both.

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
