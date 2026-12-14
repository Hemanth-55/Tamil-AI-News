## 2026-12-14 · Office news wall + missed-morning catch-up
- Hemi wants the news agent's AI x sports x data news on a huge screen in the Cric Secrets HQ office, and every agent kept current every week.
- Added `src/wall.py`: parses the last 7 daily digests into `wall/news-wall.json` (40 items max, deduped; lanes AI, AI in sport, Sports business, Learn, Tools; job watch, morning note and prompts left out). Runs after every workflow run. Tested on the 6-12 Dec digests: 40 items.
- Found: no Dec 13 briefing; GitHub ran the schedule only 3 times that day and skipped 7:15 AM. Fix: a breaking-mode run after 7 AM Boston with no briefing yet sends the daily briefing.
- Consumers: Cric Secrets HQ news screen (hemi5) and Cric Secrets `company/learning/` weekly loop.

# Session log (newest first)

## 2026-12-04 · Tamil Nadu sports + AI-in-Indian-sport watches
- Hemi wants to help Tamil Nadu's sports push (new government since May 2026; Sports Minister Aadhav Arjuna, a former basketball player), track AI in Indian sport (Gemini/ChatGPT deals with BCCI) and join AI labs opening in India.
- Added `TOPICS` to `src/watch.py`: two Google News (India edition) watches, trusted-publisher filter, same-story dedupe; 2 headlines each as new daily sections.
- Tested live: TN section returned the school-curriculum (chess, kabaddi) story; AI section returned the Anthropic lab story.

## 2026-12-03 · Anthropic India watch
- Hemi asked to track Anthropic's planned applied AI lab in India (announced 3 Dec 2026, early 2027) and be first to know about India or sports roles.
- Added `src/watch.py`: Greenhouse job-board diff (India cities or sports titles) → instant WhatsApp alert on the 30-min run; daily ANTHROPIC INDIA WATCH section with verified news (Reuters, The Hindu, Business Standard…).
- Seeded with the 7 India roles open on 3 Dec (5 Applied AI Architect, 1 BFSI AE, 1 Regional Research Economist). Tested: a removed role is re-detected once, then not again.
- Report: Claude Doc "Anthropic in India: the Applied AI Lab and how to get in early".
- Next: open question for Hemi: willing to relocate to India, or remote/US only?

## 2026-11-25: Sports business added
- Done: new Sports Business section (US, India, European football; trusted newsrooms, business headlines only) and a daily Advisor's Lens question; edition renamed AI & Sports Business. Memory kit installed.
- Next: watch a few mornings and tune BIZ_WORDS / SPORTS_TRUSTED.
