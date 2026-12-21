---
name: ktm-search
description: Add, change or remove KTMB Shuttle Tebrau searches in searches.json (Woodlands CIQ <-> JB Sentral) so the tracker sends Telegram alerts when seats open. Use when the user asks to watch, add, drop or change shuttle dates, times or time windows (e.g. "26/12 SG to JB after 5pm").
---

# KTM shuttle search changes

The tracker (`checker.py`, run every 15 min by GitHub Actions) reads `searches.json` from `main`.
Each search matches **exact departure times** only; there is no time-range field.
So a window like "4:30pm to before 9pm" must be turned into the real departures inside it.

## Steps

1. **Sync with main first.** The Telegram bot commits to `main` often.
   ```bash
   git fetch origin main && git checkout -B <working-branch> origin/main
   ```
   Then print the current searches (number, origin, date, pax, times) so you edit the right one.

2. **Get the live timetable** for each date and direction asked:
   ```bash
   pip install -q -r requirements.txt
   python3 .claude/skills/ktm-search/timetable.py <sg|jb> <DD/MM/YYYY> [FROM] [TO] [--pax N]
   ```
   - `sg` = Woodlands CIQ -> JB Sentral, `jb` = JB Sentral -> Woodlands CIQ.
   - FROM/TO are inclusive. "Before 9pm" = `20:59`. "After 3:30pm" = `15:31`.
   - It prints the trains in the window as a JSON list for `preferred_times`.
   - If `shuttleonline.ktmb.com.my` is blocked, the session must use the user's "ktmtracker"
     cloud environment (it allows that host). Do not guess times from memory.

3. **Edit `searches.json`** with a small Python script (json load, change, `json.dumps(indent=2)` + trailing newline).
   - New search shape: `{"origin": "WOODLANDS CIQ" | "JB SENTRAL", "date": "DD/MM/YYYY", "pax": N, "preferred_times": [...], "enabled": true}`
   - Leave all other searches as they are. Max 10 searches.
   - Pax: if not given, use the same as the existing searches (usually 2) and say so.
   - Check for overlap: if a new search repeats times another search for the same date/direction
     already watches, the user gets duplicate alerts. Point it out and ask: extend the existing one or add a separate search.
   - If a window edge falls between trains, say which train is the first/last one included.
   - Check it loads: `python3 -c "import checker; print(len(checker.load_searches()))"`

4. **Show the change before pushing.** Show `git diff`, a short list of what is added/removed/kept
   per search, and current seat status. Flag anything that will alert immediately (seats > 0 in a
   watched train; the checker alerts on any seat, even fewer than pax). Then ask:
   "Should I commit, push and merge this into main?"

5. **After the user says yes:** commit, push the working branch, open a PR to `main` with
   `gh api repos/quekwk87/ktmtracker/pulls`, squash-merge with
   `gh api -X PUT repos/quekwk87/ktmtracker/pulls/<n>/merge -f merge_method=squash`,
   then print the searches on `origin/main` as a table to confirm.

## Notes

- Telegram alternative (no merge needed): `/add jb 28/12/2026 2 16:30 17:45`, `/settimes <n> ...`, `/remove <n> <times>`.
- Past-dated searches are removed automatically by the bot.
- Times in the reply: keep it to short point form; the user prefers that.
