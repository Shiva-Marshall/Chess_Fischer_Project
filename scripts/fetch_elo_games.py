#!/usr/bin/env python3
"""Collect thousands of rated standard Blitz/Rapid Chess.com games per Elo band
(1200, 1300, 1500, 1800, 2000, 2100 ±55 Elo) using club seeds + opponent BFS.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import re
import sys
import threading
import time
from collections import deque
from pathlib import Path

import requests

HEADERS = {
    "User-Agent": "HumanFish/1.0 (https://github.com/Shiva-Marshall/Chess_Fischer_Project)",
}

BANDS = [1200, 1300, 1500, 1800, 2000, 2100]
BAND_HALF_WIDTH = 55


def bucket_for_elo(elo: int) -> int | None:
    for b in BANDS:
        if (b - BAND_HALF_WIDTH) <= elo <= (b + BAND_HALF_WIDTH):
            return b
    return None


def count_moves_in_pgn(pgn_text: str) -> int:
    body = pgn_text.split("\n\n", 1)[-1]
    clean = re.sub(r"\{[^}]*\}", "", body)
    return len(re.findall(r"\b\d+\.", clean))


def get_json(session: requests.Session, url: str, timeout: int = 20) -> dict | None:
    for attempt in range(3):
        try:
            r = session.get(url, headers=HEADERS, timeout=timeout)
            if r.status_code == 429:
                time.sleep(1.5 + attempt * 1.5)
                continue
            if r.status_code == 404 or r.status_code == 410:
                return None
            if r.ok:
                return r.json()
            return None
        except Exception:
            time.sleep(0.5)
    return None


def seed_usernames(repo: Path, session: requests.Session) -> list[tuple[int | None, str]]:
    seeds: list[tuple[int | None, str]] = []
    seen: set[str] = set()

    # 1) Seed 1800-2100 directly from already-fetched local PGNs (opponents with exact ratings!)
    for fname in ("gothamchess.pgn", "witty_alien.pgn"):
        pgn_path = repo / "data" / "players" / fname
        if not pgn_path.exists():
            continue
        with pgn_path.open(encoding="utf-8", errors="replace") as fh:
            w_user = b_user = None
            w_elo = b_elo = None
            for line in fh:
                if line.startswith('[White "'):
                    w_user = line.split('"')[1].lower()
                elif line.startswith('[Black "'):
                    b_user = line.split('"')[1].lower()
                elif line.startswith('[WhiteElo "'):
                    try:
                        w_elo = int(line.split('"')[1])
                    except ValueError:
                        w_elo = None
                elif line.startswith('[BlackElo "'):
                    try:
                        b_elo = int(line.split('"')[1])
                    except ValueError:
                        b_elo = None
                elif line.startswith("[Event "):
                    for u, elo in ((w_user, w_elo), (b_user, b_elo)):
                        if u and elo and u not in seen:
                            b = bucket_for_elo(elo)
                            if b is not None:
                                seen.add(u)
                                seeds.append((b, u))
                    w_user = b_user = None
                    w_elo = b_elo = None
                if len(seeds) >= 4000:
                    break

    # 2) Seed broad Elo mix (especially 1200/1300/1500) from public Chess.com club member lists
    clubs = ["team-usa", "chess-com-developer-community", "team-england", "team-germany", "team-canada"]
    for slug in clubs:
        data = get_json(session, f"https://api.chess.com/pub/club/{slug}/members")
        if not data:
            continue
        for grp in ("weekly", "monthly", "all_time"):
            for entry in data.get(grp, []):
                uname = (entry.get("username") or "").lower()
                if uname and uname not in seen:
                    seen.add(uname)
                    seeds.append((None, uname))
                if len(seeds) >= 12000:
                    break

    return seeds


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    out_dir = repo / "data" / "elo_bands"
    out_dir.mkdir(parents=True, exist_ok=True)

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-per-band", type=int, default=3000)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    target = args.target_per_band
    session = requests.Session()
    seeds = seed_usernames(repo, session)
    print(f"Discovered {len(seeds)} initial candidate usernames across clubs & PGNs", flush=True)

    lock = threading.Lock()
    band_counts: dict[int, int] = {b: 0 for b in BANDS}
    band_files = {
        b: (out_dir / f"elo_{b}.pgn").open("w", encoding="utf-8") for b in BANDS
    }
    seen_games: set[str] = set()
    visited_users: set[str] = set()
    queues: dict[int, deque[str]] = {b: deque() for b in BANDS}
    unknown_q: deque[str] = deque()

    for hint_band, u in seeds:
        if hint_band is not None:
            queues[hint_band].append(u)
        else:
            unknown_q.append(u)

    def all_done() -> bool:
        return all(band_counts[b] >= target for b in BANDS)

    def next_candidate() -> tuple[int | None, str] | None:
        with lock:
            # Prioritize least-filled bands first
            for b in sorted(BANDS, key=lambda x: band_counts[x]):
                if band_counts[b] >= target:
                    continue
                while queues[b]:
                    u = queues[b].popleft()
                    if u not in visited_users:
                        visited_users.add(u)
                        return b, u
            while unknown_q:
                u = unknown_q.popleft()
                if u not in visited_users:
                    visited_users.add(u)
                    return None, u
        return None

    def worker() -> None:
        local_sess = requests.Session()
        while True:
            with lock:
                if all_done():
                    return
            item = next_candidate()
            if item is None:
                time.sleep(0.25)
                # Exit if queues genuinely exhausted across workers
                with lock:
                    has_work = bool(unknown_q) or any(bool(queues[b]) for b in BANDS if band_counts[b] < target)
                    if not has_work:
                        return
                continue

            hint_band, uname = item
            stats = get_json(local_sess, f"https://api.chess.com/pub/player/{uname}/stats")
            if not stats:
                continue

            matched_bands: set[int] = set()
            for tc_key in ("chess_blitz", "chess_rapid"):
                rating = stats.get(tc_key, {}).get("last", {}).get("rating")
                if isinstance(rating, int):
                    b = bucket_for_elo(rating)
                    if b is not None:
                        with lock:
                            if band_counts[b] < target:
                                matched_bands.add(b)

            if not matched_bands:
                continue

            arc_data = get_json(local_sess, f"https://api.chess.com/pub/player/{uname}/games/archives")
            if not arc_data:
                continue
            archives = list(reversed(arc_data.get("archives", [])))[:4]

            for arc_url in archives:
                with lock:
                    if all(band_counts[b] >= target for b in matched_bands):
                        break
                gdata = get_json(local_sess, arc_url, timeout=30)
                if not gdata:
                    continue
                for g in reversed(gdata.get("games", [])):
                    if g.get("rules") != "chess" or g.get("time_class") not in ("blitz", "rapid"):
                        continue
                    g_url = g.get("url") or ""
                    w_obj = g.get("white") or {}
                    b_obj = g.get("black") or {}
                    w_elo = w_obj.get("rating")
                    b_elo = b_obj.get("rating")
                    if not isinstance(w_elo, int) or not isinstance(b_elo, int):
                        continue

                    bw = bucket_for_elo(w_elo)
                    bb = bucket_for_elo(b_elo)
                    # Queue opponents for any unfilled buckets discovered!
                    with lock:
                        for opp_obj, opp_b in ((w_obj, bw), (b_obj, bb)):
                            opp_name = (opp_obj.get("username") or "").lower()
                            if (
                                opp_name
                                and opp_b is not None
                                and band_counts[opp_b] < target
                                and opp_name not in visited_users
                                and len(queues[opp_b]) < 3000
                            ):
                                queues[opp_b].append(opp_name)

                    if bw is None or bw != bb:
                        continue

                    pgn = g.get("pgn")
                    if not pgn or count_moves_in_pgn(pgn) < 15:
                        continue

                    with lock:
                        if band_counts[bw] >= target or (g_url and g_url in seen_games):
                            continue
                        if g_url:
                            seen_games.add(g_url)
                        band_files[bw].write(pgn.strip() + "\n\n")
                        band_counts[bw] += 1
                        if sum(band_counts.values()) % 500 == 0 or band_counts[bw] == target:
                            summary = " | ".join(f"{k}:{band_counts[k]}" for k in BANDS)
                            print(f"[progress] {summary}", flush=True)

            time.sleep(0.08)

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(worker) for _ in range(args.workers)]
            for f in futs:
                f.result()
    finally:
        for fh in band_files.values():
            fh.close()

    print("=== Elo Band Collection Complete ===", flush=True)
    for b in BANDS:
        print(f"  elo_{b}.pgn: {band_counts[b]} games", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
