#!/usr/bin/env python3
"""Download tens of thousands of public games for GothamChess and Magnus Carlsen."""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import requests

HEADERS = {
    "User-Agent": "HumanFish/1.0 (https://github.com/Shiva-Marshall/Chess_Fischer_Project)",
}


def count_moves_in_pgn(pgn_text: str) -> int:
    body = pgn_text.split("\n\n", 1)[-1]
    return len(re.findall(r"\b\d+\.", body))


def fetch_chesscom_games(username: str, target: int, out_file: Path, append: bool = False) -> int:
    url = f"https://api.chess.com/pub/player/{username.lower()}/games/archives"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    archives = list(reversed(resp.json().get("archives", [])))

    mode = "a" if append else "w"
    saved = 0
    with out_file.open(mode, encoding="utf-8") as fh:
        for arc_url in archives:
            if saved >= target:
                break
            try:
                r = requests.get(arc_url, headers=HEADERS, timeout=45)
                if r.status_code == 429:
                    time.sleep(2.0)
                    r = requests.get(arc_url, headers=HEADERS, timeout=45)
                r.raise_for_status()
                games = r.json().get("games", [])
            except Exception as exc:
                print(f"[chess.com:{username}] warn {arc_url}: {exc}", file=sys.stderr)
                continue

            for g in reversed(games):
                if g.get("rules") != "chess":
                    continue
                pgn = g.get("pgn")
                if not pgn or count_moves_in_pgn(pgn) < 8:
                    continue
                fh.write(pgn.strip() + "\n\n")
                saved += 1
                if saved >= target:
                    break
            print(f"[chess.com:{username}] {arc_url.rsplit('/', 2)[-2]}/{arc_url.rsplit('/', 1)[-1]} -> total {saved}", flush=True)
            time.sleep(0.15)
    return saved


def fetch_lichess_games(username: str, max_games: int, out_file: Path, append: bool = True) -> int:
    url = (
        f"https://lichess.org/api/games/user/{username}"
        f"?max={max_games}&perfType=bullet,blitz,rapid,classical"
        f"&clocks=false&evals=false&opening=true&pgnInJson=false"
    )
    headers = {**HEADERS, "Accept": "application/x-chess-pgn"}
    mode = "a" if append else "w"
    saved = 0
    current: list[str] = []

    with requests.get(url, headers=headers, stream=True, timeout=60) as r:
        if r.status_code == 404:
            print(f"[lichess:{username}] user not found", file=sys.stderr)
            return 0
        r.raise_for_status()
        with out_file.open(mode, encoding="utf-8") as fh:
            for raw_line in r.iter_lines(decode_unicode=True):
                if raw_line is None:
                    continue
                if raw_line == "" and current:
                    block = "\n".join(current)
                    if '[Variant "' not in block and count_moves_in_pgn(block) >= 8:
                        fh.write(block + "\n\n")
                        saved += 1
                        if saved % 2000 == 0:
                            print(f"[lichess:{username}] streamed {saved} games...", flush=True)
                    elif '[Event "' in block and not current[-1].startswith("["):
                        pass
                    current.clear()
                else:
                    current.append(raw_line)
            if current:
                block = "\n".join(current)
                if '[Variant "' not in block and count_moves_in_pgn(block) >= 8:
                    fh.write(block + "\n\n")
                    saved += 1
    print(f"[lichess:{username}] total streamed {saved}", flush=True)
    return saved


def extract_masters_carlsen(masters_pgn: Path, out_file: Path) -> int:
    if not masters_pgn.exists():
        return 0
    saved = 0
    buf: list[str] = []
    has_carlsen = False
    with masters_pgn.open(encoding="utf-8", errors="replace") as src, out_file.open("a", encoding="utf-8") as dst:
        for line in src:
            if line.startswith("[Event ") and buf:
                if has_carlsen:
                    dst.write("".join(buf).strip() + "\n\n")
                    saved += 1
                buf.clear()
                has_carlsen = False
            buf.append(line)
            if "Carlsen" in line and (line.startswith("[White ") or line.startswith("[Black ")):
                has_carlsen = True
        if buf and has_carlsen:
            dst.write("".join(buf).strip() + "\n\n")
            saved += 1
    print(f"[masters.pgn] extracted {saved} Carlsen games", flush=True)
    return saved


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    out_dir = repo / "data" / "players"
    out_dir.mkdir(parents=True, exist_ok=True)

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gotham-target", type=int, default=15000)
    parser.add_argument("--magnus-target", type=int, default=15000)
    parser.add_argument("--witty-target", type=int, default=25000)
    parser.add_argument("--skip-gotham", action="store_true")
    parser.add_argument("--skip-magnus", action="store_true")
    parser.add_argument("--skip-witty", action="store_true")
    args = parser.parse_args()

    gotham_pgn = out_dir / "gothamchess.pgn"
    magnus_pgn = out_dir / "magnus_carlsen.pgn"
    witty_pgn = out_dir / "witty_alien.pgn"

    if not args.skip_gotham:
        print("=== Fetching GothamChess games ===")
        g_count = fetch_chesscom_games("GothamChess", args.gotham_target, gotham_pgn, append=False)
        print(f"GothamChess saved: {g_count} games -> {gotham_pgn}")

    if not args.skip_magnus:
        print("=== Fetching Magnus Carlsen games ===")
        m_count = 0
        m_count += fetch_chesscom_games("MagnusCarlsen", args.magnus_target, magnus_pgn, append=False)
        if m_count < args.magnus_target:
            rem = args.magnus_target - m_count
            m_count += fetch_lichess_games("DrNykterstein", rem, magnus_pgn, append=True)
        if m_count < args.magnus_target:
            rem = args.magnus_target - m_count
            m_count += fetch_lichess_games("DrDrunkenstein", rem, magnus_pgn, append=True)
        m_count += extract_masters_carlsen(repo / "data" / "masters.pgn", magnus_pgn)
        print(f"Magnus Carlsen saved: {m_count} games -> {magnus_pgn}")

    if not args.skip_witty:
        print("=== Fetching Witty_Alien games (Chess.com + Lichess) ===")
        w_count = fetch_chesscom_games("Witty_Alien", args.witty_target, witty_pgn, append=False)
        if w_count < args.witty_target:
            rem = args.witty_target - w_count
            w_count += fetch_lichess_games("Witty_Alien", rem, witty_pgn, append=True)
        print(f"Witty_Alien saved: {w_count} games -> {witty_pgn}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
