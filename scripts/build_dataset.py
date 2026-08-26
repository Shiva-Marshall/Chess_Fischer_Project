#!/usr/bin/env python3
"""Build a HumanFish training CSV from human PGN games.

The script uses python-chess for PGN parsing and legal move replay, while the
compiled engine performs HumanFish feature extraction through the custom
`humandataset` command.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import chess.pgn


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    default_engine = root / "src" / "stockfish"
    default_output = root / "humanfish_training.csv"

    parser = argparse.ArgumentParser(description="Generate HumanFish training data from PGN.")
    parser.add_argument("pgn", type=Path, help="Input PGN file")
    parser.add_argument("--engine", type=Path, default=default_engine, help="Path to engine binary")
    parser.add_argument("--max-games", type=int, default=None, help="Maximum games to process")
    parser.add_argument("--min-elo", type=int, default=None, help="Minimum White/Black Elo")
    parser.add_argument("--max-elo", type=int, default=None, help="Maximum White/Black Elo")
    parser.add_argument("--output", type=Path, default=default_output, help="Output CSV path")
    parser.add_argument("--personality", default="Balanced", help="HumanFish personality label")
    return parser.parse_args()


def read_elo(game: chess.pgn.Game, color: str) -> int | None:
    value = game.headers.get(f"{color}Elo", "")
    try:
        return int(value)
    except ValueError:
        return None


def game_allowed(game: chess.pgn.Game, min_elo: int | None, max_elo: int | None) -> bool:
    elos = [read_elo(game, "White"), read_elo(game, "Black")]

    if min_elo is not None and any(elo is not None and elo < min_elo for elo in elos):
        return False

    if max_elo is not None and any(elo is not None and elo > max_elo for elo in elos):
        return False

    return True


def uci_position_command(board: chess.Board) -> str:
    return f"position fen {board.fen()}"


def send(engine: subprocess.Popen[str], command: str) -> None:
    assert engine.stdin is not None
    engine.stdin.write(command + "\n")
    engine.stdin.flush()


def drain_ready(engine: subprocess.Popen[str]) -> None:
    send(engine, "isready")
    assert engine.stdout is not None
    for line in engine.stdout:
        if line.strip() == "readyok":
            return


def wait_export(engine: subprocess.Popen[str]) -> int:
    assert engine.stdout is not None
    for line in engine.stdout:
        stripped = line.strip()
        if stripped.startswith("info string HumanDataset exported "):
            parts = stripped.split()
            return int(parts[-2])
        if stripped.startswith("info string HumanDataset illegal human move"):
            raise RuntimeError(stripped)

    raise RuntimeError("engine exited before confirming dataset export")


def main() -> int:
    args = parse_args()

    if not args.pgn.exists():
        print(f"PGN not found: {args.pgn}", file=sys.stderr)
        return 1

    if not args.engine.exists():
        print(f"Engine not found: {args.engine}", file=sys.stderr)
        return 1

    args.engine = args.engine.resolve()
    args.output = args.output.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)

    engine = subprocess.Popen(
        [str(args.engine)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        cwd=str(args.engine.parent),
    )

    games_seen = 0
    games_used = 0
    positions = 0
    seen_fens: set[str] = set()

    try:
        send(engine, "uci")
        drain_ready(engine)

        with args.pgn.open(encoding="utf-8", errors="replace") as pgn:
            while args.max_games is None or games_used < args.max_games:
                game = chess.pgn.read_game(pgn)
                if game is None:
                    break

                games_seen += 1
                if not game_allowed(game, args.min_elo, args.max_elo):
                    continue

                board = game.board()
                for move in game.mainline_moves():
                    if move not in board.legal_moves:
                        break

                    fen = board.fen()
                    if fen not in seen_fens:
                        seen_fens.add(fen)
                        send(engine, uci_position_command(board))
                        send(
                            engine,
                            "humandataset "
                            f"move {move.uci()} "
                            f"personality {args.personality} "
                            f"output {args.output}",
                        )
                        wait_export(engine)
                        positions += 1

                    board.push(move)

                games_used += 1

        drain_ready(engine)
        send(engine, "quit")
        engine.wait(timeout=10)

    finally:
        if engine.poll() is None:
            send(engine, "quit")
            engine.wait(timeout=10)

    print(
        f"Processed {games_used} games ({games_seen} scanned), "
        f"exported {positions} positions to {args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
