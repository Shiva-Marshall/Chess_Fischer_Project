#!/usr/bin/env python3
"""Analyze Witty_Alien PGN style stats, run tactical/sacrificial probes,
and execute a 100-game cutechess-cli tournament against GothamChess,
MagnusCarlsen, Aggressive, and Positional.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
CUTECHESS = Path("/home/shiva/chessfun/cutechess/build/cutechess-cli")
ENGINE = ROOT / "src" / "stockfish"
DEFAULT_PGN = ROOT / "data" / "players" / "witty_alien.pgn"
MATCH_DIR = ROOT / "matches"


def analyze_player_pgn(pgn_path: Path, sample_limit: int = 30000) -> dict:
    total = 0
    wins = losses = draws = 0
    ratings: list[int] = []
    openings: Counter[str] = Counter()
    alien_gambit_hits = 0
    short_games = 0
    plies_sum = 0
    white_sac_markers = 0

    with pgn_path.open(encoding="utf-8", errors="replace") as fh:
        buf: list[str] = []
        while total < sample_limit:
            line = fh.readline()
            if not line:
                break
            if line.startswith("[Event ") and buf:
                total += 1
                block = "".join(buf)
                buf.clear()
                _process_block(
                    block,
                    ratings,
                    openings,
                    stats := {"w": 0, "l": 0, "d": 0, "ag": 0, "short": 0, "plies": 0},
                )
                wins += stats["w"]
                losses += stats["l"]
                draws += stats["d"]
                alien_gambit_hits += stats["ag"]
                short_games += stats["short"]
                plies_sum += stats["plies"]
            buf.append(line)
        if buf and total < sample_limit:
            total += 1
            block = "".join(buf)
            _process_block(
                block,
                ratings,
                openings,
                stats := {"w": 0, "l": 0, "d": 0, "ag": 0, "short": 0, "plies": 0},
            )
            wins += stats["w"]
            losses += stats["l"]
            draws += stats["d"]
            alien_gambit_hits += stats["ag"]
            short_games += stats["short"]
            plies_sum += stats["plies"]

    avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
    max_rating = max(ratings) if ratings else 0
    return {
        "total_games": total,
        "wins": wins,
        "losses": losses,
        "draws": draws,
        "win_pct": (wins + 0.5 * draws) / max(1, total) * 100.0,
        "draw_pct": draws / max(1, total) * 100.0,
        "avg_rating": avg_rating,
        "max_rating": max_rating,
        "avg_plies": plies_sum / max(1, total),
        "short_under_25_moves_pct": short_games / max(1, total) * 100.0,
        "alien_gambit_games": alien_gambit_hits,
        "top_openings": openings.most_common(12),
    }


def _process_block(
    block: str, ratings: list[int], openings: Counter[str], out: dict[str, int]
) -> None:
    m_w = re.search(r'^\[White "([^"]+)"\]', block, re.M)
    m_b = re.search(r'^\[Black "([^"]+)"\]', block, re.M)
    m_res = re.search(r'^\[Result "([^"]+)"\]', block, re.M)
    m_eco = re.search(r'^\[ECO "([^"]+)"\]', block, re.M)
    m_url = re.search(r'^\[ECOUrl "[^"]*/openings/([^"]+)"\]', block, re.M)

    w_name = m_w.group(1).lower() if m_w else ""
    b_name = m_b.group(1).lower() if m_b else ""
    is_w = "witty_alien" in w_name
    is_b = "witty_alien" in b_name

    if is_w:
        m_elo = re.search(r'^\[WhiteElo "(\d+)"\]', block, re.M)
        if m_elo:
            ratings.append(int(m_elo.group(1)))
    elif is_b:
        m_elo = re.search(r'^\[BlackElo "(\d+)"\]', block, re.M)
        if m_elo:
            ratings.append(int(m_elo.group(1)))

    res = m_res.group(1) if m_res else "*"
    if res == "1/2-1/2":
        out["d"] = 1
    elif (res == "1-0" and is_w) or (res == "0-1" and is_b):
        out["w"] = 1
    elif (res == "0-1" and is_w) or (res == "1-0" and is_b):
        out["l"] = 1

    if m_url:
        name = m_url.group(1).split("...")[0].replace("-", " ")[:48]
        openings[name] += 1
    elif m_eco:
        openings[m_eco.group(1)] += 1

    body = block.split("\n\n", 1)[-1]
    clean_moves = re.sub(r"\{[^}]*\}", "", body)
    moves_n = len(re.findall(r"\b\d+\.", clean_moves))
    out["plies"] = moves_n * 2
    if moves_n <= 25:
        out["short"] = 1

    # Detect Caro-Kann Alien Gambit signature (1. e4 c6 ... Ng5 ... Nxf7 or Bg5/h4/Ng5)
    if "1. e4 c6" in clean_moves and ("Ng5" in clean_moves or "Nxf7" in clean_moves):
        out["ag"] = 1


def probe_epd_metrics(personality: str, fens: list[str], depth: int = 8) -> dict:
    proc = subprocess.Popen(
        [str(ENGINE)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=str(ENGINE.parent),
    )
    assert proc.stdin and proc.stdout

    def send(cmd: str) -> None:
        proc.stdin.write(cmd + "\n")
        proc.stdin.flush()

    send("uci")
    while "uciok" not in proc.stdout.readline():
        pass
    send("setoption name Human Style value true")
    send("setoption name Human Test Mode value false")
    send("setoption name Human Variety value false")
    send("setoption name Human Debug value true")
    send("setoption name Human Opening Book value false")
    send("setoption name Human Limit Strength value false")
    send("setoption name Human Elo value 2500")
    send(f"setoption name Human Personality value {personality}")
    send("isready")
    while "readyok" not in proc.stdout.readline():
        pass

    total = len(fens)
    changed = 0
    loss_sum = 0
    sac_sum = 0
    atk_sum = 0
    risk_sum = 0
    bonus_sum = 0
    nonzero_sac = 0

    for fen in fens:
        send(f"position fen {fen}")
        send(f"go depth {depth}")
        while True:
            line = proc.stdout.readline()
            if not line:
                break
            if "SELECTED" in line:
                m_a = re.search(r"Attack (-?\d+)", line)
                m_s = re.search(r"Sacrifice (-?\d+)", line)
                m_r = re.search(r"Risk (-?\d+)", line)
                m_b = re.search(r"HumanBonus (-?\d+)", line)
                if m_a:
                    atk_sum += int(m_a.group(1))
                if m_s:
                    sv = int(m_s.group(1))
                    sac_sum += sv
                    if sv > 0:
                        nonzero_sac += 1
                if m_r:
                    risk_sum += int(m_r.group(1))
                if m_b:
                    bonus_sum += int(m_b.group(1))
            elif line.startswith("info string HumanFish StockfishBest "):
                m_sel = re.search(
                    r"StockfishBest (\S+) Selected (\S+) StockfishScoreLoss (-?\d+)", line
                )
                if m_sel:
                    if m_sel.group(1) != m_sel.group(2):
                        changed += 1
                    loss_sum += int(m_sel.group(3))
            elif line.startswith("bestmove "):
                break

    send("quit")
    proc.wait(timeout=5)
    return {
        "personality": personality,
        "positions": total,
        "change_pct": changed / max(1, total) * 100.0,
        "avg_loss": loss_sum / max(1, total),
        "avg_sac": sac_sum / max(1, total),
        "sac_moves": nonzero_sac,
        "avg_atk": atk_sum / max(1, total),
        "avg_risk": risk_sum / max(1, total),
        "avg_bonus": bonus_sum / max(1, total),
    }


def probe_alien_gambit() -> dict[str, str]:
    # Critical tactical & Alien Gambit positions (non-book tests):
    # 1. Alien Gambit: 1.e4 c6 2.d4 d5 3.Nc3 dxe4 4.Nxe4 Bf5 5.Ng3 Bg6 6.Nf3 Nd7 7.h4 h6 8.h5 Bh7 9.Ng5!? or 1.e4 c6 2.d4 d5 3.Nc3 dxe4 4.Nxe4 Nf6 5.Ng5 h6 6.Nxf7!
    fens = {
        "AlienGambit_Nxf7": "rnbqkb1r/ppp1ppp1/2p2n1p/6N1/3P4/8/PPP2PPP/R1BQKBNR w KQkq - 0 6",
        "GreekGift_Bxh7": "r1bq1rk1/pppn1ppp/4pn2/3p4/2PP4/2NBP3/PPQ2PPP/R1B1K2R w KQ - 2 9",
        "FriedLiver_Nxf7": "r1bqkb1r/ppp2ppp/2n5/3np1N1/2B5/8/PPPP1PPP/RNBQK2R w KQkq - 0 6",
    }
    results = {}
    proc = subprocess.Popen(
        [str(ENGINE)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=str(ENGINE.parent),
    )
    assert proc.stdin and proc.stdout

    def send(cmd: str) -> None:
        proc.stdin.write(cmd + "\n")
        proc.stdin.flush()

    send("uci")
    while "uciok" not in proc.stdout.readline():
        pass
    send("setoption name Human Style value true")
    send("setoption name Human Test Mode value true")
    send("setoption name Human Opening Book value false")
    send("setoption name Human Elo value 2500")
    for pname in ("WittyAlien", "GothamChess", "MagnusCarlsen", "Romantic"):
        send(f"setoption name Human Personality value {pname}")
        send("isready")
        while "readyok" not in proc.stdout.readline():
            pass
        for fname, fen in fens.items():
            send(f"position fen {fen}")
            send("go depth 8")
            bm = ""
            while True:
                ln = proc.stdout.readline()
                if not ln:
                    break
                if ln.startswith("bestmove "):
                    bm = ln.split()[1]
                    break
            results[f"{pname}:{fname}"] = bm
    send("quit")
    proc.wait(timeout=5)
    return results


def run_cutechess_match(
    name_a: str,
    pers_a: str,
    elo_a: int,
    name_b: str,
    pers_b: str,
    elo_b: int,
    games: int,
    pgn_out: Path,
    concurrency: int = 6,
) -> dict:
    cmd = [
        str(CUTECHESS),
        "-engine",
        f"name={name_a}",
        f"cmd={ENGINE}",
        "option.Human Style=true",
        "option.Human Opening Book=true",
        "option.Human Limit Strength=true",
        f"option.Human Personality={pers_a}",
        f"option.Human Elo={elo_a}",
        "-engine",
        f"name={name_b}",
        f"cmd={ENGINE}",
        "option.Human Style=true",
        "option.Human Opening Book=true",
        "option.Human Limit Strength=true",
        f"option.Human Personality={pers_b}",
        f"option.Human Elo={elo_b}",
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
        rf"Score of {re.escape(name_a)} vs {re.escape(name_b)}: (\d+) - (\d+) - (\d+)", text
    )
    m_elo = re.findall(r"Elo difference: ([^,]+)", text)
    w, l, d = map(int, m_score[-1]) if m_score else (0, 0, 0)
    total = max(1, w + l + d)
    elo_diff = m_elo[-1].strip() if m_elo else "N/A"
    return {
        "match": f"{name_a} vs {name_b}",
        "games": w + l + d,
        "w": w,
        "l": l,
        "d": d,
        "win_pct": (w + 0.5 * d) / total * 100.0,
        "elo_diff": elo_diff,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-matches", action="store_true")
    parser.add_argument("--games-per-match", type=int, default=25)
    args = parser.parse_args()

    print("=== 1. Witty_Alien Dataset Study (30,000 Public Games) ===", flush=True)
    ds = analyze_player_pgn(DEFAULT_PGN)
    print(ds, flush=True)

    fens_path = ROOT / "tests" / "humanfish_fens.epd"
    fens = []
    for raw in fens_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip().split(";")[0].strip()
        if line and not line.startswith("#") and len(line.split()) >= 6:
            fens.append(" ".join(line.split()[:6]))

    print("\n=== 2. EPD Heuristic & Sacrificial Style Comparison (Depth 8) ===", flush=True)
    epd_rows = []
    for pname in ("WittyAlien", "Romantic", "Aggressive", "GothamChess", "MagnusCarlsen", "Positional"):
        row = probe_epd_metrics(pname, fens, depth=8)
        epd_rows.append(row)
        print(
            f"  {pname:14s}: change={row['change_pct']:5.1f}% | loss={row['avg_loss']:5.1f}cp | "
            f"sac={row['avg_sac']:5.1f} ({row['sac_moves']:2d} moves) | atk={row['avg_atk']:5.1f} | "
            f"risk={row['avg_risk']:5.1f} | bonus={row['avg_bonus']:6.1f}",
            flush=True,
        )

    print("\n=== 3. Signature Sacrificial & Alien Gambit Probes ===", flush=True)
    probes = probe_alien_gambit()
    for k, v in probes.items():
        print(f"  {k}: {v}", flush=True)

    if args.skip_matches:
        return 0

    MATCH_DIR.mkdir(parents=True, exist_ok=True)
    combined_pgn = MATCH_DIR / "witty_alien_100_games.pgn"
    if combined_pgn.exists():
        combined_pgn.unlink()

    g = args.games_per_match
    specs = [
        ("WittyAlien_2500", "WittyAlien", 2500, "GothamChess_2400", "GothamChess", 2400, g),
        ("WittyAlien_2500", "WittyAlien", 2500, "MagnusCarlsen_2850", "MagnusCarlsen", 2850, g),
        ("WittyAlien_2150", "WittyAlien", 2150, "Aggressive_2150", "Aggressive", 2150, g),
        ("WittyAlien_2150", "WittyAlien", 2150, "Positional_2150", "Positional", 2150, g),
    ]

    print(f"\n=== 4. Running {g * 4}-Game Match Suite via cutechess-cli ===", flush=True)
    all_results = []
    for idx, spec in enumerate(specs):
        tmp_pgn = MATCH_DIR / f"_tmp_witty_{idx}.pgn"
        if tmp_pgn.exists():
            tmp_pgn.unlink()
        res = run_cutechess_match(*spec, tmp_pgn)
        all_results.append(res)
        print(
            f"  {res['match']:40s} | {res['w']}-{res['l']}-{res['d']} "
            f"({res['win_pct']:5.1f}%) | Elo: {res['elo_diff']}",
            flush=True,
        )
        if tmp_pgn.exists():
            with combined_pgn.open("a", encoding="utf-8") as out_fh:
                out_fh.write(tmp_pgn.read_text(encoding="utf-8", errors="replace"))
            tmp_pgn.unlink()

    total_games = sum(r["games"] for r in all_results)
    total_w = sum(r["w"] for r in all_results)
    total_l = sum(r["l"] for r in all_results)
    total_d = sum(r["d"] for r in all_results)
    print(
        f"\nTOTAL: {total_games} games | WittyAlien {total_w}-{total_l}-{total_d} "
        f"({(total_w + 0.5*total_d)/max(1,total_games)*100:.1f}%)",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
