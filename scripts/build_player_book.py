#!/usr/bin/env python3
"""Build a player-specific Polyglot (.bin) opening book from PGN games."""

from __future__ import annotations

import argparse
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import chess
import chess.pgn
import chess.polyglot


def encode_polyglot_move(board: chess.Board, move: chess.Move) -> int:
    from_sq = move.from_square
    to_sq = move.to_square

    # Polyglot encodes castling as king-to-rook-square
    if board.is_castling(move):
        if to_sq == chess.G1:
            to_sq = chess.H1
        elif to_sq == chess.C1:
            to_sq = chess.A1
        elif to_sq == chess.G8:
            to_sq = chess.H8
        elif to_sq == chess.C8:
            to_sq = chess.A8

    from_file = chess.square_file(from_sq)
    from_row = chess.square_rank(from_sq)
    to_file = chess.square_file(to_sq)
    to_row = chess.square_rank(to_sq)

    promo = 0
    if move.promotion:
        promo_map = {
            chess.KNIGHT: 1,
            chess.BISHOP: 2,
            chess.ROOK: 3,
            chess.QUEEN: 4,
        }
        promo = promo_map.get(move.promotion, 0)

    return to_file | (to_row << 3) | (from_file << 6) | (from_row << 9) | (promo << 12)


def player_matches(name: str, patterns: list[str]) -> bool:
    low = name.lower()
    return any(p in low for p in patterns)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--player", required=True, help="Comma-separated name substrings")
    parser.add_argument("--max-ply", type=int, default=16)
    parser.add_argument("--min-count", type=int, default=2)
    args = parser.parse_args()

    patterns = [p.strip().lower() for p in args.player.split(",") if p.strip()]
    counts: dict[int, Counter[int]] = defaultdict(Counter)
    games_used = 0

    with args.pgn.open(encoding="utf-8", errors="replace") as fh:
        while True:
            game = chess.pgn.read_game(fh)
            if game is None:
                break

            w_match = player_matches(game.headers.get("White", ""), patterns)
            b_match = player_matches(game.headers.get("Black", ""), patterns)
            if not (w_match or b_match):
                continue

            games_used += 1
            board = game.board()
            for ply, move in enumerate(game.mainline_moves()):
                if ply >= args.max_ply:
                    break
                if move not in board.legal_moves:
                    break

                is_target_turn = (board.turn == chess.WHITE and w_match) or (
                    board.turn == chess.BLACK and b_match
                )
                if is_target_turn:
                    key = chess.polyglot.zobrist_hash(board)
                    encoded = encode_polyglot_move(board, move)
                    counts[key][encoded] += 1

                board.push(move)

            if games_used % 2000 == 0:
                print(f"Processed {games_used} games ({len(counts)} positions)...", flush=True)

    entries: list[tuple[int, int, int, int]] = []
    for key, move_counts in counts.items():
        max_c = max(move_counts.values())
        for encoded, cnt in move_counts.items():
            if cnt < args.min_count and len(move_counts) > 1:
                continue
            weight = max(1, min(65535, int(round(65535 * cnt / max_c))))
            entries.append((key, encoded, weight, 0))

    entries.sort(key=lambda e: (e[0], -e[2], e[1]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as out:
        for key, encoded, weight, learn in entries:
            out.write(struct.pack(">QHHI", key, encoded, weight, learn))

    print(
        f"Built {args.output} from {games_used} games: "
        f"{len(counts)} positions, {len(entries)} entries",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
