"""Tamil Nadu desk: today's Tamil Nadu headlines from trusted newsrooms, for Tamil in the Cric Secrets HQ.

Tamil (the voice assistant on hemi5.vercel.app) reads this when a visitor asks what's happening in Tamil Nadu,
in Tamil Nadu politics or among Tamils worldwide. Headlines only, each with its newsroom; no summaries, no opinions,
no language model. Refreshed at most every 3 hours.

    python src/tamil_wall.py      -> wall/tamil-nadu.json

Public URL: https://raw.githubusercontent.com/Hemanth-55/Tamil-AI-News/main/wall/tamil-nadu.json
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import feedparser
import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "wall" / "tamil-nadu.json"
UA = {"User-Agent": "Mozilla/5.0 (TamilAINews; personal digest)"}
G = "https://news.google.com/rss/search?hl=en-IN&gl=IN&ceid=IN:en&q="
FEEDS = {
    "Tamil Nadu": G + "%22Tamil+Nadu%22+when:1d",
    "Politics": G + "%22Tamil+Nadu%22+(politics+OR+assembly+OR+minister+OR+election+OR+DMK+OR+AIADMK+OR+TVK+OR+BJP)+when:1d",
    "Chennai": G + "Chennai+when:1d",
    "Tamils worldwide": G + "(%22Tamil+diaspora%22+OR+%22Sri+Lankan+Tamils%22+OR+%22Tamil+community%22)+when:3d",
}
TRUSTED = ("The Hindu", "The New Indian Express", "Times of India", "The Times of India", "The Indian Express",
           "Indian Express", "NDTV", "DT Next", "Deccan Herald", "India Today", "Hindustan Times", "Reuters",
           "PTI", "Press Trust of India", "Scroll", "The News Minute", "Frontline", "Deccan Chronicle",
           "The Economic Times", "Economic Times", "BBC", "Mint", "Business Standard", "The Print", "ThePrint",
           "The Straits Times", "CNA", "Daily Mirror", "The Federal")
MAX_PER, MAX_ALL, EVERY = 6, 18, timedelta(hours=3)


def items(lane: str, url: str) -> list[dict]:
    try:
        r = requests.get(url, headers=UA, timeout=20)
        r.raise_for_status()
        entries = feedparser.parse(r.content).entries
    except Exception as ex:  # one broken feed never stops the rest
        print("skip", lane, type(ex).__name__)
        return []
    out = []
    for e in entries:
        title = html.unescape(e.get("title", "")).strip()
        src = (e.get("source") or {}).get("title") or (title.rsplit(" - ", 1)[-1] if " - " in title else "")
        if " - " in title and title.rsplit(" - ", 1)[-1] == src:
            title = title.rsplit(" - ", 1)[0].strip()
        if not title or not any(src.startswith(t) for t in TRUSTED):
            continue
        try:
            when = parsedate_to_datetime(e.get("published", "")).astimezone(timezone.utc)
        except Exception:
            when = None
        out.append({"lane": lane, "title": re.sub(r"\s+", " ", title)[:200], "source": src,
                    "published": when.replace(microsecond=0).isoformat() if when else ""})
        if len(out) >= MAX_PER:
            break
    return out


def build() -> dict:
    seen, all_items = set(), []
    for lane, url in FEEDS.items():
        for it in items(lane, url):
            key = re.sub(r"[^a-z0-9]", "", it["title"].lower())[:50]
            if key not in seen:
                seen.add(key)
                all_items.append(it)
    return {
        "updated": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "about": "Today's Tamil Nadu, Chennai and Tamil-world headlines from trusted newsrooms (via Google News). "
                 "Headlines only, each credited to its newsroom.",
        "items": all_items[:MAX_ALL],
    }


def main() -> int:
    force = "--force" in sys.argv
    if OUT.exists() and not force:
        try:
            last = datetime.fromisoformat(json.loads(OUT.read_text())["updated"])
            if datetime.now(timezone.utc) - last < EVERY:
                print("tamil nadu desk: fresh, skipped")
                return 0
        except Exception:
            pass
    wall = build()
    if not wall["items"]:
        print("tamil nadu desk: no items, kept the last file")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(wall, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"tamil nadu desk: {len(wall['items'])} headlines -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
