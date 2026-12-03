"""Anthropic India watch: new India (or sports) roles on Anthropic's public job board, and verified
news about Anthropic in India (the Bengaluru office, the applied AI lab planned for early 2027).

Free and public: the Greenhouse job-board API and Google News RSS. No language model.
Why: Hemi wants to be the first to know if Anthropic hires in India or touches sport (3 Dec 2026).
"""
import json, re
from pathlib import Path

import feedparser
import requests

ROOT = Path(__file__).resolve().parents[1]
JOBS_STATE = ROOT / "state" / "anthropic_jobs.json"
JOBS_API = "https://boards-api.greenhouse.io/v1/boards/anthropic/jobs"
UA = {"User-Agent": "Mozilla/5.0 (TamilAINews; personal digest)"}

INDIA = re.compile(r"\b(india|bengaluru|bangalore|mumbai|delhi|new delhi|hyderabad|chennai|pune)\b")
SPORT = re.compile(r"\b(sports?|athletes?|athletics|cricket|football|soccer|basketball)\b")
NEWS = ("https://news.google.com/rss/search?hl=en-IN&gl=IN&ceid=IN:en&q="
        "Anthropic+(India+OR+Bengaluru+OR+%22AI+lab%22)+when:2d")
NEWS_TRUSTED = {"reuters", "bloomberg", "cnbc", "techcrunch", "the economic times", "economic times", "mint",
                "livemint", "business standard", "the hindu", "the hindu businessline", "hindustan times",
                "times of india", "the times of india", "moneycontrol", "yourstory", "inc42", "indian express",
                "the indian express", "ndtv", "anthropic", "analytics india magazine", "business today"}


def _matches(job):
    loc = job["location"]["name"].lower()
    title = job["title"].lower()
    return bool(INDIA.search(loc)) or bool(SPORT.search(title))


def new_jobs():
    """(new roles, save) — roles that match and were not on the board last time; call save() once they are delivered."""
    try:
        jobs = requests.get(JOBS_API, headers=UA, timeout=20).json()["jobs"]
    except Exception as ex:
        print("skip jobs", type(ex).__name__)
        return [], lambda: None
    found = {str(j["id"]): dict(title=j["title"], loc=j["location"]["name"], link=j["absolute_url"])
             for j in jobs if _matches(j)}
    first_run = not JOBS_STATE.exists()
    known = {} if first_run else json.loads(JOBS_STATE.read_text())
    fresh = [v for k, v in found.items() if k not in known]

    def save():
        JOBS_STATE.parent.mkdir(exist_ok=True)
        JOBS_STATE.write_text(json.dumps(found, indent=1))
    if first_run:          # the first run only records what is already open
        save()
        return [], lambda: None
    return fresh, save


def jobs_rows(jobs):
    return [dict(key=f"aj:{j['link']}", line=f"*New role* · {j['title']} · _{j['loc']}_", link=j["link"]) for j in jobs]


def news_rows(seen, clean):
    out = []
    try:
        entries = feedparser.parse(requests.get(NEWS, headers=UA, timeout=20).content).entries
    except Exception as ex:
        print("skip watch news", type(ex).__name__)
        return out
    for e in entries:
        pub = clean((e.get("source") or {}).get("title", ""))
        title = clean(e.get("title"))
        if pub and title.endswith(" - " + pub):
            title = title[: -len(pub) - 3]
        key = f"aw:{e.get('link')}"
        if pub.lower() in NEWS_TRUSTED and key not in seen and "anthropic" in title.lower():
            out.append(dict(key=key, line=f"{clean(title, 110)} · _{pub}_", link=e.get("link")))
    return out[:2]


def jobs_alert(jobs):
    lines = ["*ANTHROPIC INDIA WATCH · NEW ROLE*", "━━━━━━━━━━━━━━━━━━━━"]
    for j in jobs[:5]:
        lines += [f"*{j['title']}* · {j['loc']}", j["link"], ""]
    lines.append("_Apply within 24 hours with the Cric Secrets case study._")
    return "\n".join(lines)
