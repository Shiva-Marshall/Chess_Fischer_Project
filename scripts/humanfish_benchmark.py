#!/usr/bin/env python3
"""Run HumanFish test mode over a FEN/EPD file."""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def read_fens(path: Path) -> list[str]:
    fens: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ";" in line:
            line = line.split(";", 1)[0].strip()
        fields = line.split()
        if len(fields) >= 6:
            fens.append(" ".join(fields[:6]))
    return fens


def main() -> int:
    repo = Path(__file__).resolve().parents[1]

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", default=str(repo / "src" / "stockfish"))
    parser.add_argument("--fens", default=str(repo / "tests" / "humanfish_fens.epd"))
    parser.add_argument("--output", default=str(repo / "humanfish_results.csv"))
    parser.add_argument("--depth", type=int, default=8)
    parser.add_argument("--personality", default="Balanced",
                        choices=["Balanced", "Aggressive", "Positional", "Romantic",
                                 "Endgame Specialist", "Pragmatic",
                                 "GothamChess", "MagnusCarlsen", "WittyAlien"])
    args = parser.parse_args()

    engine = Path(args.engine).resolve()
    fen_file = Path(args.fens).resolve()
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    fens = read_fens(fen_file)
    if not fens:
        print(f"No FENs found in {fen_file}", file=sys.stderr)
        return 1

    if output.exists():
        output.unlink()

    env = os.environ.copy()
    proc = subprocess.Popen(
        [str(engine)],
        text=True,
        cwd=str(output.parent),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.PIPE,
    )

    assert proc.stdin is not None
    assert proc.stdout is not None

    def send(command: str) -> None:
        proc.stdin.write(command + "\n")
        proc.stdin.flush()

    def read_until(marker: str) -> None:
        while True:
            line = proc.stdout.readline()
            if line == "":
                raise RuntimeError(f"Engine exited before {marker}")
            if marker in line:
                return

    try:
        send("uci")
        read_until("uciok")
        send("setoption name Human Style value true")
        send("setoption name Human Test Mode value true")
        send(f"setoption name Human Personality value {args.personality}")
        send("isready")
        read_until("readyok")

        for fen in fens:
            send(f"position fen {fen}")
            send(f"go depth {args.depth}")
            read_until("bestmove")

        send("quit")
        proc.stdin.close()
        stderr = proc.stderr.read() if proc.stderr is not None else ""
        return_code = proc.wait()
    except Exception as exc:
        proc.kill()
        print(str(exc), file=sys.stderr)
        return 1

    if return_code != 0:
        sys.stderr.write(stderr)
        return return_code

    produced = output.parent / "humanfish_results.csv"
    if produced != output and produced.exists():
        produced.replace(output)

    if not output.exists():
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        print(f"Expected CSV was not produced: {output}", file=sys.stderr)
        return 1

    print(f"Wrote {output} from {len(fens)} positions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
