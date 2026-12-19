#!/usr/bin/env python3
"""Extract real Chess.com Blitz/Rapid opening frequencies per Elo band into JSON."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "elo_bands"
BANDS = [1200, 1300, 1500, 1800, 2000, 2100]


def main() -> None:
    out: dict[str, dict[str, list[list]]] = {}
    for band in BANDS:
        pgn_path = DATA_DIR / f"elo_{band}.pgn"
        pos_counts: dict[str, Counter[str]] = defaultdict(Counter)
        with pgn_path.open("r", encoding="utf-8", errors="ignore") as f:
            while True:
                game = chess.pgn.read_game(f)
                if game is None:
                    break
                board = game.board()
                for ply, move in enumerate(game.mainline_moves()):
                    if ply >= 10:
                        break
                    key = board.epd()
                    pos_counts[key][move.uci()] += 1
                    board.push(move)

        band_book: dict[str, list[list]] = {}
        for fen, cnt in pos_counts.items():
            total = sum(cnt.values())
            if total < 3:
                continue
            top = [[uci, c] for uci, c in cnt.most_common(6) if c >= 2]
            if top:
                band_book[fen] = top
        out[str(band)] = band_book
        print(f"Band {band}: {len(band_book)} opening positions indexed")

    dest = DATA_DIR / "human_blitz_openings.json"
    dest.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"Saved {dest} ({dest.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
