#!/usr/bin/env python3
"""Run cutechess-cli calibration matches across Elo bands (1200..2100)
against Stockfish UCI_LimitStrength baselines.
"""

from __future__ import annotations

import argparse
import math
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUTECHESS = Path("/home/shiva/chessfun/cutechess/build/cutechess-cli")
ENGINE = ROOT / "src" / "stockfish"
MATCH_DIR = ROOT / "matches"


def elo_diff_from_score(score_frac: float) -> str:
    if score_frac <= 0.0:
        return "-inf"
    if score_frac >= 1.0:
        return "+inf"
    return f"{-400.0 * math.log10(1.0 / score_frac - 1.0):+.1f}"


def run_calibration_match(
    personality: str,
    human_elo: int,
    sf_elo: int,
    games: int,
    pgn_out: Path,
    concurrency: int = 8,
) -> dict:
    name_hf = f"HF_{personality.replace(' ', '_')}_{human_elo}"
    name_sf = f"SF_{sf_elo}"
    cmd = [
        str(CUTECHESS),
        "-engine",
        f"name={name_hf}",
        f"cmd={ENGINE}",
        "option.Human Style=true",
        "option.Human Opening Book=true",
        "option.Human Limit Strength=true",
        f"option.Human Personality={personality}",
        f"option.Human Elo={human_elo}",
        "-engine",
        f"name={name_sf}",
        f"cmd={ENGINE}",
        "option.Human Style=false",
        "option.UCI_LimitStrength=true",
        f"option.UCI_Elo={sf_elo}",
        "-each",
        "proto=uci",
        "tc=2+0.02",
        "timemargin=500",
        "-games",
        str(games),
        "-repeat",
        "-concurrency",
        str(concurrency),
        "-recover",
        "-pgnout",
        str(pgn_out),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    text = res.stdout + "\n" + res.stderr
    m_score = re.findall(
        rf"Score of {re.escape(name_hf)} vs {re.escape(name_sf)}: (\d+) - (\d+) - (\d+)", text
    )
    w, l, d = map(int, m_score[-1]) if m_score else (0, 0, 0)
    tot = max(1, w + l + d)
    frac = (w + 0.5 * d) / tot
    diff_str = elo_diff_from_score(frac)
    est_elo = (
        f"{sf_elo + float(diff_str):.0f}"
        if diff_str not in ("-inf", "+inf")
        else ("<<1320" if diff_str == "-inf" else ">>sf")
    )
    return {
        "personality": personality,
        "target_elo": human_elo,
        "sf_elo": sf_elo,
        "games": tot,
        "w": w,
        "l": l,
        "d": d,
        "win_pct": frac * 100.0,
        "elo_diff": diff_str,
        "est_elo": est_elo,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bands", default="1200,1300,1500,1800,2000,2100")
    parser.add_argument("--personalities", default="Balanced,Aggressive,Positional,WittyAlien")
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--concurrency", type=int, default=8)
    args = parser.parse_args()

    bands = [int(b.strip()) for b in args.bands.split(",") if b.strip()]
    personalities = [p.strip() for p in args.personalities.split(",") if p.strip()]
    MATCH_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for band in bands:
        sf_elo = max(1320, band)
        for pers in personalities:
            tmp_pgn = MATCH_DIR / f"_calib_{pers.replace(' ', '_')}_{band}.pgn"
            if tmp_pgn.exists():
                tmp_pgn.unlink()
            r = run_calibration_match(
                pers, band, sf_elo, args.games, tmp_pgn, args.concurrency
            )
            rows.append(r)
            print(
                f"  {r['personality']:14s} @ {r['target_elo']} vs SF {r['sf_elo']} | "
                f"{r['w']:2d}-{r['l']:2d}-{r['d']:2d} ({r['win_pct']:5.1f}%) | "
                f"diff={r['elo_diff']} | est={r['est_elo']}",
                flush=True,
            )
            if tmp_pgn.exists():
                tmp_pgn.unlink()

    print("\nSummary by Target Elo:")
    for band in bands:
        sub = [x for x in rows if x["target_elo"] == band]
        avg_win = sum(x["win_pct"] for x in sub) / max(1, len(sub))
        print(f"  Band {band}: avg win% vs SF {max(1320, band)} = {avg_win:.1f}%", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
