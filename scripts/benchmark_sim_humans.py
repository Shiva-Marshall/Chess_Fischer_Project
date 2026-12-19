#!/usr/bin/env python3
"""Audit Simulated Chess.com Blitz Human (`sim_human_uci.py`) ACPL & strength,
then play HumanFish vs Simulated Chess.com Blitz Humans across 1300..2100.
"""

from __future__ import annotations

import argparse
import math
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUTECHESS = Path("/home/shiva/chessfun/cutechess/build/cutechess-cli")
PY = ROOT / ".venv" / "bin" / "python"
SIM_SCRIPT = ROOT / "scripts" / "sim_human_uci.py"
SF_BIN = ROOT / "src" / "stockfish"
MATCH_DIR = ROOT / "matches"


def elo_diff(frac: float) -> str:
    if frac <= 0.0:
        return "-inf"
    if frac >= 1.0:
        return "+inf"
    return f"{-400.0 * math.log10(1.0 / frac - 1.0):+.1f}"


def run_cutechess(cmd: list[str], name_a: str, name_b: str, pgn_out: Path | None = None) -> tuple[int, int, int, float, str]:
    if pgn_out is not None and pgn_out.exists():
        pgn_out.unlink()
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    txt = res.stdout + "\n" + res.stderr
    m = re.findall(rf"Score of {re.escape(name_a)} vs {re.escape(name_b)}: (\d+) - (\d+) - (\d+)", txt)
    w, l, d = map(int, m[-1]) if m else (0, 0, 0)
    tot = max(1, w + l + d)
    frac = (w + 0.5 * d) / tot
    return w, l, d, frac, elo_diff(frac)


def run_audit(bands: list[int], games: int, concurrency: int) -> None:
    print(f"=== Auditing SimHumanBlitz vs Stockfish UCI_LimitStrength ({games} games/band) ===")
    for elo in bands:
        sf_elo = max(1320, elo)
        name_sim = f"SimHuman_{elo}"
        name_sf = f"SF_{sf_elo}"
        pgn_out = MATCH_DIR / f"sim_audit_{elo}.pgn"
        cmd = [
            str(CUTECHESS),
            "-engine",
            f"name={name_sim}",
            f"cmd={SIM_SCRIPT}",
            f"option.SimElo={elo}",
            "-engine",
            f"name={name_sf}",
            f"cmd={SF_BIN}",
            "option.Human Style=false",
            "option.UCI_LimitStrength=true",
            f"option.UCI_Elo={sf_elo}",
            "-each",
            "proto=uci",
            "tc=5+0.05",
            "timemargin=1000",
            "-games",
            str(games),
            "-repeat",
            "-concurrency",
            str(concurrency),
            "-recover",
            "-pgnout",
            str(pgn_out),
        ]
        w, l, d, frac, diff = run_cutechess(cmd, name_sim, name_sf, pgn_out)
        est = f"{sf_elo + float(diff):.0f}" if diff not in ("-inf", "+inf") else diff
        print(
            f"  SimHuman {elo} vs SF {sf_elo} | {w:2d}-{l:2d}-{d:2d} ({frac*100:5.1f}%) | diff={diff:>6s} | est={est}"
        )


def run_matches(bands: list[int], personalities: list[str], games: int, concurrency: int) -> None:
    print(f"\n=== HumanFish vs SimHumanBlitz ({games} games/match, tc=5+0.05 Blitz) ===")
    by_band: dict[int, list[float]] = {b: [] for b in bands}
    for elo in bands:
        name_sim = f"SimHuman_{elo}"
        for pers in personalities:
            name_hf = f"HF_{pers.replace(' ', '_')}_{elo}"
            pgn_out = MATCH_DIR / f"hf_vs_simhuman_{elo}_{pers.replace(' ', '_')}.pgn"
            cmd = [
                str(CUTECHESS),
                "-engine",
                f"name={name_hf}",
                f"cmd={SF_BIN}",
                "option.Human Style=true",
                "option.Human Opening Book=true",
                "option.Human Limit Strength=true",
                f"option.Human Personality={pers}",
                f"option.Human Elo={elo}",
                "-engine",
                f"name={name_sim}",
                f"cmd={SIM_SCRIPT}",
                f"option.SimElo={elo}",
                "-each",
                "proto=uci",
                "tc=5+0.05",
                "timemargin=1000",
                "-games",
                str(games),
                "-repeat",
                "-concurrency",
                str(concurrency),
                "-recover",
                "-pgnout",
                str(pgn_out),
            ]
            w, l, d, frac, diff = run_cutechess(cmd, name_hf, name_sim, pgn_out)
            by_band[elo].append(frac * 100.0)
            print(
                f"  {pers:14s} @ {elo} vs SimHuman {elo} | {w:2d}-{l:2d}-{d:2d} ({frac*100:5.1f}%) | diff={diff:>6s}"
            )

    print("\nSummary vs Simulated Chess.com Blitz Human:")
    for elo in bands:
        vals = by_band[elo]
        avg = sum(vals) / max(1, len(vals))
        print(f"  Elo {elo}: avg HumanFish score = {avg:5.1f}%")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["audit", "matches", "both"], default="both")
    parser.add_argument("--bands", default="1300,1400,1500,1800,2100")
    parser.add_argument("--personalities", default="Balanced,Aggressive,Romantic,Positional")
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--concurrency", type=int, default=8)
    args = parser.parse_args()

    MATCH_DIR.mkdir(parents=True, exist_ok=True)
    bands = [int(x.strip()) for x in args.bands.split(",") if x.strip()]
    personalities = [x.strip() for x in args.personalities.split(",") if x.strip()]

    if args.mode in ("audit", "both"):
        run_audit(bands, args.games, args.concurrency)
    if args.mode in ("matches", "both"):
        run_matches(bands, personalities, args.games, args.concurrency)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
