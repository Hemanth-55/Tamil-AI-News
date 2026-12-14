# Tamil · AI News: session context

Hemi's free daily briefing, "The Tamil Journal": verified AI news plus the business of sport (US, India, European football), sent to WhatsApp at 7:15 AM Boston by GitHub Actions. No language model; costs nothing.
Claude: read this file, then `notes/`, at the start of every session.

## The project
- `src/digest.py daily|breaking` collects free RSS feeds (`src/sources.py`), keeps verified stories (official source, or 2+ trusted newsrooms for AI; trusted sports/business newsrooms for the sports section), formats the WhatsApp message and front page (`src/frontpage.py`), and sends it (`src/send.py`).
- **Anthropic India watch** (`src/watch.py`, since 3 Dec 2026): every 30-minute run checks Anthropic's public job board (Greenhouse API) for new India or sports roles and sends a WhatsApp alert at once; the daily briefing carries an ANTHROPIC INDIA WATCH section (new roles + verified Anthropic-India news). Known roles live in `state/anthropic_jobs.json`.
- **Extra watches** (since 4 Dec 2026, `TOPICS` in `src/watch.py`): TAMIL NADU SPORTS (SDAT, the sports minister, stadiums, academies, basketball, cricket; Hemi wants to help the state's sports push) and AI IN INDIAN SPORT · AI LABS (AI with BCCI/IPL/Khelo India, and AI labs opening in India). Two verified headlines each in the daily briefing.
- Sections: What's News (AI) · Anthropic India Watch · Tamil Nadu Sports · AI in Indian Sport · AI Labs · **Sports Business · US · India · Europe** · From the Source · Career Edge · Tools to Try · **Advisor's Lens** (a daily consultant question) · Prompt of the Day.
- Tune the sports section in `src/sources.py`: `SPORTS_BIZ` (searches), `BIZ_WORDS` (what counts as business), `SPORTS_TRUSTED` (publishers).
- **Office news wall** (since 14 Dec 2026, `src/wall.py`): after every run, `wall/news-wall.json` holds the last 7 days of verified headlines from the daily digests (AI, AI in sport, sports business, learn, tools; no personal sections). The Cric Secrets HQ news screen and Cric Secrets' weekly learning loop read it at https://raw.githubusercontent.com/Hemanth-55/Tamil-AI-News/main/wall/news-wall.json. Public: never put job-watch or personal lines in it.
- **Missed-morning catch-up** (14 Dec 2026): GitHub sometimes drops the 7:15 AM run, so a 30-minute run after 7 AM Boston with no briefing yet sends the daily one.
- Timing: `.github/workflows/news.yml` (UTC). Resend today: edit `send-now` and push. Briefings are saved in `digests/`.

## Rules
- **North star:** Hemi is becoming a consultant / advisor to the sports industry. News should build that knowledge: AI, sports business, deals, media rights, ownership, betting, European football finance, Indian cricket business. See https://github.com/Hemanth-55/Tamil-/blob/main/notes/north-star.md
- Verified stories only. Free only: no paid APIs, no LLM calls, no paid WhatsApp tiers.

## Session routine
- Start: `/session-start` · End: `/session-end` (log, commit, `git pull --rebase`, push)

## Related
- Hub: https://github.com/Hemanth-55/Tamil- (agent instructions in `agents/tamil-ai-news`)
