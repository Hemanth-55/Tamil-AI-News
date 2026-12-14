"""The office news wall: a public JSON feed of the week's verified AI x sports x data headlines.

Read by the big news screen in the Cric Secrets HQ on hemi5.vercel.app and by Cric Secrets' weekly
learning loop. It reuses what The Tamil Journal already verified (digests/*-daily.md), so it adds no
new sources and no language model. Personal sections (job watch, the morning note, prompts) stay out.

    python src/wall.py            -> wall/news-wall.json (last 7 days, newest first, max 40 items)

Public URL: https://raw.githubusercontent.com/Hemanth-55/Tamil-AI-News/main/wall/news-wall.json
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIGESTS = ROOT / "digests"
OUT = ROOT / "wall" / "news-wall.json"

# Digest section -> wall lane; anything not listed is skipped. FALLBACK: lane for a row with no sport in it.
SECTIONS = {
    "WHAT'S NEWS": "AI",
    "SPORTS BUSINESS · US · INDIA · EUROPE": "Sports business",
    "AI IN INDIAN SPORT · AI LABS": "AI in sport",
    "TAMIL NADU SPORTS": "Sports business",
    "CAREER EDGE": "AI in sport",
    "TOOLS TO TRY": "Tools",
}
FALLBACK = {"AI IN INDIAN SPORT · AI LABS": "AI", "CAREER EDGE": "Learn"}
URL = re.compile(r"^https?://\S+$")
NAMES = {"OPENAI": "OpenAI", "ANTHROPIC": "Anthropic", "GOOGLE": "Google", "NVIDIA": "NVIDIA", "META": "Meta",
         "MICROSOFT": "Microsoft", "XAI": "xAI", "DEEPSEEK": "DeepSeek", "MISTRAL": "Mistral", "APPLE": "Apple",
         "AMAZON": "Amazon", "AI": "AI", "US": "US", "INDIA": "India", "EUROPE": "Europe"}
SPORT = re.compile(r"\b(sport|sports|cricket|nba|nfl|mlb|nhl|ipl|football|soccer|basketball|baseball|hockey|tennis|"
                   r"golf|athlete|stadium|league|olympic|fifa|bcci|coach)\b", re.I)
MAX_ITEMS, DAYS = 40, 7


def _plain(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("*", "").replace("_", "")).strip()


def parse(text: str, day: str) -> list[dict]:
    """Turn one daily digest (WhatsApp markdown) into wall items."""
    items, lane, section, lines = [], None, "", text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i].strip()
        head = _plain(raw)
        if raw.startswith("*") and raw.endswith("*") and head.upper() == head and len(head) > 3 and not head[0].isdigit():
            lane, section = SECTIONS.get(head), head      # a section title, e.g. *WHAT'S NEWS*
            i += 1
            continue
        if lane is None:
            i += 1
            continue
        m = re.match(r"^\*(\d+) · (.+)\*$", raw)          # *1 · OPENAI* then *Title* ... url
        if lane == "AI" and m:
            tag = NAMES.get(m.group(2), m.group(2).title())
            title, summary, url, j = "", "", "", i + 1
            while j < len(lines) and not URL.match(lines[j].strip()):
                t = lines[j].strip()
                if not title and t.startswith("*"):
                    title = _plain(t)
                elif t and not t.startswith("✓") and not summary and title:
                    summary = _plain(t)
                j += 1
            if j < len(lines):
                url = lines[j].strip()
            if title and url:
                items.append({"title": title, "summary": summary, "url": url, "lane": lane, "tag": tag,
                              "source": "", "date": day})
            i = j + 1
            continue
        if raw.startswith("▸"):                           # ▸ *US* · Headline · _Publisher_  then url
            line = raw[1:].strip()
            tag, pub = "", ""
            mt = re.match(r"^\*([A-Z]+)\* · (.+)$", line)
            if mt:
                tag, line = NAMES.get(mt.group(1), mt.group(1).title()), mt.group(2)
            mp = re.match(r"^(.*) · _(.+)_$", line)
            if mp:
                line, pub = mp.group(1), mp.group(2)
            url = lines[i + 1].strip() if i + 1 < len(lines) and URL.match(lines[i + 1].strip()) else ""
            title = _plain(line)
            row_lane = lane
            if section in FALLBACK and not SPORT.search(title):
                row_lane = FALLBACK[section]                # e.g. Career Edge also carries a general AI tutorial
            if title and url:
                items.append({"title": title, "summary": "", "url": url, "lane": row_lane, "tag": tag or row_lane,
                              "source": _plain(pub), "date": day})
            i += 2 if url else 1
            continue
        i += 1
    return items


def build(today: date | None = None) -> dict:
    today = today or datetime.now(timezone(timedelta(hours=-5))).date()
    seen, out = set(), []
    for k in range(DAYS):
        day = (today - timedelta(days=k)).isoformat()
        f = DIGESTS / f"{day}-daily.md"
        if not f.exists():
            continue
        for it in parse(f.read_text(encoding="utf-8"), day):
            key = re.sub(r"[^a-z0-9]", "", it["title"].lower())[:60]
            if key in seen:
                continue
            seen.add(key)
            out.append(it)
    return {
        "updated": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "about": "Verified AI, sports-business and AI-in-sport headlines from The Tamil Journal (Tamil AI News). "
                 "Each story was confirmed by the company itself or by trusted newsrooms.",
        "lanes": ["AI", "AI in sport", "Sports business", "Learn", "Tools"],
        "items": out[:MAX_ITEMS],
    }


def main() -> int:
    wall = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(wall, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"news wall: {len(wall['items'])} items -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
