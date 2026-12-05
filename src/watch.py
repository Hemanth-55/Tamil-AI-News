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


_GIN = "https://news.google.com/rss/search?hl=en-IN&gl=IN&ceid=IN:en&q="
# Extra watches (4 Dec 2026): Hemi wants to help Tamil Nadu's sports push, track AI in Indian sport, and join AI labs that open in India.
TOPICS = {
    "TAMIL NADU SPORTS": (_GIN + "(%22Tamil+Nadu%22+OR+SDAT+OR+%22Aadhav+Arjuna%22)+(sports+OR+stadium+OR+basketball+OR+cricket+OR+athletes)+when:2d",
                          ("sport", "stadium", "athlet", "basketball", "cricket", "academy", "hostel", "olympic", "sdat", "playground",
                           "curriculum", "kabaddi", "infrastructure")),
    "AI IN INDIAN SPORT · AI LABS": (_GIN + "(%22AI%22+(BCCI+OR+IPL+OR+cricket+OR+%22Khelo+India%22))+OR+(%22AI+lab%22+India+(OpenAI+OR+Google+OR+DeepMind+OR+Microsoft+OR+Meta+OR+Anthropic))+when:2d",
                                     ("ai", "artificial intelligence", "lab")),
}
TOPIC_TRUSTED = NEWS_TRUSTED | {"dt next", "dtnext", "the new indian express", "new indian express", "deccan chronicle",
                                "deccan herald", "sportstar", "the bridge", "espncricinfo", "cricbuzz", "press information bureau",
                                "pib", "the federal", "the news minute", "indian television", "exchange4media", "storyboard18",
                                "et education", "bw education", "the tribune", "tribune india", "outlook india", "lokmat times",
                                "livechennai", "free press journal", "news18", "india today", "firstpost", "the week"}


def _rows(url, seen, clean, trusted, must, prefix, n):
    out = []
    try:
        entries = feedparser.parse(requests.get(url, headers=UA, timeout=20).content).entries
    except Exception as ex:
        print("skip watch feed", prefix, type(ex).__name__)
        return out
    for e in entries:
        pub = clean((e.get("source") or {}).get("title", ""))
        title = clean(e.get("title"))
        if pub and title.endswith(" - " + pub):
            title = title[: -len(pub) - 3]
        key = f"{prefix}:{e.get('link')}"
        low = f" {title.lower()} "
        words = {w for w in re.findall(r"[a-z]{4,}", low)}
        if any(len(words & r["_w"]) >= 3 for r in out):      # same story from another newsroom
            continue
        if pub.lower() in trusted and key not in seen and any((f" {w} " if w == "ai" else w) in low for w in must):
            out.append(dict(key=key, line=f"{clean(title, 110)} · _{pub}_", link=e.get("link"), _w=words))
        if len(out) == n:
            break
    for r in out:
        r.pop("_w")
    return out


def topic_sections(seen, clean):
    """[(section title, rows)] for the extra watches, 2 verified headlines each."""
    return [(name, _rows(url, seen, clean, TOPIC_TRUSTED, must, "tw", 2)) for name, (url, must) in TOPICS.items()]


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
