"""Print the live KTMB Shuttle Tebrau timetable for one direction and date.

Usage (from the repo root):
    python3 .claude/skills/ktm-search/timetable.py <sg|jb> <DD/MM/YYYY> [FROM] [TO] [--pax N]

    sg = Woodlands CIQ -> JB Sentral, jb = JB Sentral -> Woodlands CIQ
    FROM / TO = HH:MM, both inclusive (e.g. 16:30 20:59). Omit for the whole day.

Prints every departure with seats left, then the departures inside the window
as a JSON list ready for "preferred_times" in searches.json.
"""

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import checker  # noqa: E402

ORIGINS = {"sg": "WOODLANDS CIQ", "jb": "JB SENTRAL"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("direction", choices=ORIGINS)
    parser.add_argument("date", help="DD/MM/YYYY")
    parser.add_argument("start", nargs="?", default="00:00")
    parser.add_argument("end", nargs="?", default="23:59")
    parser.add_argument("--pax", type=int, default=2)
    args = parser.parse_args()

    search = {
        "origin": ORIGINS[args.direction],
        "date": args.date,
        "pax": args.pax,
        "preferred_times": [],
    }
    # The checker prints progress logs; keep the output to the timetable only.
    with contextlib.redirect_stdout(io.StringIO()):
        slots = checker.fetch_all_slots(search)

    if not slots:
        print(f"No trains returned for {search['origin']} on {args.date}.")
        print("Either the date is outside KTMB's booking window or the site could not be reached.")
        return 1

    print(f"{search['origin']} -> {checker.derive_destination(search['origin'])}, {args.date}, {args.pax} pax")
    window = []
    for slot in slots:
        inside = args.start <= slot["depart"] <= args.end
        if inside:
            window.append(slot["depart"])
        mark = "*" if inside else " "
        print(f" {mark} {slot['depart']}  seats={slot['seats']:<4} {slot['status']}")
    print(f"\nIn window {args.start}-{args.end} (*): {json.dumps(window)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
