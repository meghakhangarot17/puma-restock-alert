"""Check product pages for wanted sizes and send a WhatsApp alert when one comes in stock.

Loads each page in a headless browser (like a normal visitor) and reads the size picker.
PUMA India only shows sizes that can be ordered, so a size in the picker = in stock.

Env vars:
  CALLMEBOT_PHONE   your WhatsApp number with country code, e.g. +919876543210
  CALLMEBOT_APIKEY  the key CallMeBot sends you
  DRY_RUN=1         print the message instead of sending it
"""

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
PRODUCTS_FILE = ROOT / "products.json"
STATE_FILE = ROOT / "state.json"

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def normalize(size: str) -> str:
    """'SizeUK 8' / 'uk8' / 'UK 8 ' -> 'UK 8'."""
    s = re.sub(r"^\s*size\s*", "", size, flags=re.I).strip().upper()
    s = re.sub(r"^(UK|US|EU)\s*", r"\1 ", s)
    return re.sub(r"\s+", " ", s)


def available_sizes(page, url: str) -> set:
    page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    try:
        page.wait_for_selector('[data-test-id="size-picker"] label', timeout=30_000)
    except PWTimeout:
        # No picker: either everything is sold out or the page didn't load properly.
        if page.locator("h1").count() == 0:
            raise RuntimeError(f"Page did not load (blocked?): {page.title()!r}")
        print("  no size picker on page - treating as fully sold out")
        return set()

    sizes = set()
    for label in page.locator('[data-test-id="size-picker"] label').all():
        disabled = label.locator("input").first.is_disabled() if label.locator("input").count() else False
        if not disabled:
            sizes.add(normalize(label.inner_text()))
    return sizes


def send_whatsapp(message: str) -> None:
    if os.environ.get("DRY_RUN") == "1":
        print("[DRY_RUN] would send:\n" + message)
        return
    phone = os.environ["CALLMEBOT_PHONE"]
    key = os.environ["CALLMEBOT_APIKEY"]
    qs = urllib.parse.urlencode({"phone": phone, "text": message, "apikey": key})
    with urllib.request.urlopen(f"https://api.callmebot.com/whatsapp.php?{qs}", timeout=30) as r:
        body = r.read().decode(errors="ignore")
        if r.status != 200 or "error" in body.lower():
            raise RuntimeError(f"CallMeBot failed ({r.status}): {body[:300]}")
    print("  WhatsApp alert sent")


def main() -> int:
    products = json.loads(PRODUCTS_FILE.read_text())
    state = json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}
    failures = 0

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(user_agent=USER_AGENT, locale="en-IN")
        for prod in products:
            print(f"Checking {prod['name']}")
            try:
                in_stock = available_sizes(page, prod["url"])
            except Exception as e:  # keep checking the other products
                print(f"  ERROR: {e}")
                failures += 1
                continue
            print(f"  sizes on sale: {sorted(in_stock) or 'none'}")

            for size in prod["sizes"]:
                key = f"{prod['url']}|{normalize(size)}"
                now = normalize(size) in in_stock
                was = state.get(key, False)
                if now and not was:
                    send_whatsapp(
                        f"👟 IN STOCK: {prod['name']} - {normalize(size)}\n{prod['url']}"
                    )
                elif was and not now:
                    print(f"  {size} sold out again")
                state[key] = now
        browser.close()

    STATE_FILE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
    # Fail the run only if every product failed, so GitHub emails you about real breakage.
    return 1 if failures and failures == len(products) else 0


if __name__ == "__main__":
    if "--test-alert" in sys.argv:
        send_whatsapp("✅ Restock alert is set up. You'll get a message here when your size is in stock.")
        sys.exit(0)
    sys.exit(main())
