#!/usr/bin/env python3
"""Summarize HumanFish CSV output."""

import argparse
import csv
from collections import Counter
from pathlib import Path


HEURISTICS = [
    "Development",
    "Initiative",
    "Attack",
    "Positional",
    "Sacrifice",
    "KingSafety",
    "Space",
    "Tempo",
    "Risk",
]


def as_int(row: dict[str, str], key: str) -> int:
    return int(row.get(key, "0") or "0")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default="humanfish_results.csv")
    args = parser.parse_args()

    path = Path(args.csv)
    rows = list(csv.DictReader(path.open(newline="", encoding="utf-8")))
    if not rows:
        print("No rows found")
        return 1

    total = len(rows)
    score_loss = [as_int(row, "ScoreLoss") for row in rows]
    bonuses = [as_int(row, "HumanBonus") for row in rows]
    changed = sum(1 for row in rows if row["BestStockfishMove"] != row["HumanFishMove"])

    activity = Counter()
    for row in rows:
        for name in HEURISTICS:
            activity[name] += abs(as_int(row, name))

    personalities = Counter(row.get("Personality", "Unknown") for row in rows)

    print(f"Positions: {total}")
    print(f"Average score loss: {sum(score_loss) / total:.2f}")
    print(f"Move change percentage: {100.0 * changed / total:.2f}%")
    print(f"Most active heuristic: {activity.most_common(1)[0][0]}")
    print("Personality distribution:")
    for name, count in sorted(personalities.items()):
        print(f"  {name}: {count}")
    print(f"Average bonus: {sum(bonuses) / total:.2f}")
    print(f"Average rerank margin used: {sum(score_loss) / total:.2f}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
