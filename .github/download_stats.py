"""Write changed download counters of the release files into a CSV file.

    gh api "repos/<owner>/<repo>/releases?per_page=100" | python download_stats.py downloads.csv

GitHub only has a total per file. A row is added when it differs from the last one noted:
'new' is the number of downloads since then. It is empty in the very first run, because
nobody knows when those downloads happened.
"""
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HEADER = ["date", "release", "file", "new", "total"]


def new_rows(releases, old_rows, date, first_run):
    last = {(row["release"], row["file"]): int(row["total"]) for row in old_rows}
    rows = []
    for release in reversed(releases):            # oldest first
        for asset in release["assets"]:
            total = asset["download_count"]
            before = last.get((release["tag_name"], asset["name"]), 0)
            if total == before:
                continue
            # a smaller total: the file was replaced and GitHub counts from 0 again
            new = total - before if total > before else total
            rows.append([date, release["tag_name"], asset["name"], "" if first_run else new, total])
    return rows


def main():
    path = Path(sys.argv[1])
    releases = json.load(sys.stdin)
    first_run = not path.exists()
    old_rows = []
    if not first_run:
        with path.open(encoding="utf-8", newline="") as file:
            old_rows = list(csv.DictReader(file))
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows = new_rows(releases, old_rows, date, first_run)
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        if first_run:
            writer.writerow(HEADER)
        writer.writerows(rows)
    print(f"{len(rows)} changed")


if __name__ == "__main__":
    main()
