#!/home/shiva/chessfun/Stockfish/.venv/bin/python
"""Independent UCI engine simulating real Chess.com Blitz humans (1200..2200).

Uses pure unmodified Stockfish (`Human Style=false`) for MultiPV move candidates,
Chess.com opening frequency tables (`human_blitz_openings.json`), shallow human
Blitz tactical depth + time-scramble decay, and empirical Chess.com ACPL /
inaccuracy / blunder distributions from `elo_analysis_summary.json`.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

import chess
import chess.engine

ROOT = Path(__file__).resolve().parents[1]
ENGINE_BIN = ROOT / "src" / "stockfish"
OPENINGS_JSON = ROOT / "data" / "elo_bands" / "human_blitz_openings.json"
SUMMARY_JSON = ROOT / "data" / "elo_bands" / "elo_analysis_summary.json"


def interp_table(elo: int, table: dict[int, float]) -> float:
    keys = sorted(table.keys())
    if elo <= keys[0]:
        return table[keys[0]]
    if elo >= keys[-1]:
        return table[keys[-1]]
    for i in range(len(keys) - 1):
        k0, k1 = keys[i], keys[i + 1]
        if k0 <= elo <= k1:
            t = (elo - k0) / float(k1 - k0)
            return table[k0] * (1.0 - t) + table[k1] * t
    return table[keys[-1]]


def score_to_cp(score: chess.engine.PovScore, pov: chess.Color) -> int:
    s = score.pov(pov)
    if s.is_mate():
        m = s.mate()
        if m is None:
            return 0
        return (20000 - abs(m) * 50) if m > 0 else (-20000 + abs(m) * 50)
    cp = s.score()
    return 0 if cp is None else int(cp)


class SimulatedHumanBlitz:
    def __init__(self, elo: int, seed: int | None = None) -> None:
        self.elo = max(1000, min(2300, elo))
        self.rng = random.Random(seed)
        self.openings = json.loads(OPENINGS_JSON.read_text(encoding="utf-8"))
        summary = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))

        self.bands = sorted(int(k) for k in summary.keys())
        # Depth curve + tactical/positional error curves calibrated to real human Blitz play:
        # shallow depth handles multi-move horizon blindness naturally, while explicit slips
        # model tactical oversights in Blitz (including time scramble decay).
        self.depth_curve = {1000: 1.00, 1200: 1.00, 1300: 1.15, 1400: 1.75, 1500: 2.25, 1800: 3.10, 2100: 3.65}
        self.inacc_curve = {1000: 0.30, 1200: 0.26, 1300: 0.22, 1400: 0.18, 1500: 0.15, 1800: 0.095, 2100: 0.068}
        self.inacc_max_cp = {1000: 210, 1200: 155, 1300: 135, 1400: 115, 1500: 95, 1800: 70, 2100: 58}
        self.blunder_curve = {1000: 0.145, 1200: 0.095, 1300: 0.072, 1400: 0.050, 1500: 0.036, 1800: 0.017, 2100: 0.011}
        self.blunder_max_cp = {1000: 650, 1200: 460, 1300: 380, 1400: 320, 1500: 260, 1800: 200, 2100: 175}
        self.temp_curve = {1000: 65.0, 1200: 45.0, 1300: 38.0, 1400: 32.0, 1500: 28.0, 1800: 20.0, 2100: 16.5}

        self.engine = chess.engine.SimpleEngine.popen_uci(str(ENGINE_BIN))
        self.engine.configure({"Human Style": False, "Threads": 1, "Hash": 16})
        self.init_time_ms: int | None = None

    def close(self) -> None:
        try:
            self.engine.quit()
        except Exception:
            pass

    def _closest_opening_bands(self) -> list[str]:
        if str(self.elo) in self.openings:
            return [str(self.elo)]
        lower = max((b for b in self.bands if b <= self.elo), default=self.bands[0])
        upper = min((b for b in self.bands if b >= self.elo), default=self.bands[-1])
        return [str(lower), str(upper)] if lower != upper else [str(lower)]

    def _try_book_move(self, board: chess.Board) -> chess.Move | None:
        max_ply = int(round(interp_table(self.elo, {1000: 2, 1200: 4, 1300: 5, 1500: 6, 1800: 8, 2100: 10})))
        if board.ply() >= max_ply:
            return None
        epd = board.epd()
        merged: dict[str, int] = {}
        for bkey in self._closest_opening_bands():
            for uci, cnt in self.openings.get(bkey, {}).get(epd, []):
                merged[uci] = merged.get(uci, 0) + int(cnt)
        if not merged:
            return None
        legal = {m.uci(): m for m in board.legal_moves}
        choices = [(legal[u], w) for u, w in merged.items() if u in legal]
        if not choices:
            return None
        total = sum(w for _, w in choices)
        pick = self.rng.uniform(0.0, float(total))
        acc = 0.0
        for mv, w in choices:
            acc += w
            if pick <= acc:
                return mv
        return choices[-1][0]

    def choose_move(self, board: chess.Board, time_ms: int | None = None) -> chess.Move:
        book_mv = self._try_book_move(board)
        if book_mv is not None:
            return book_mv

        legal_moves = list(board.legal_moves)
        if len(legal_moves) == 1:
            return legal_moves[0]

        # Simulate Blitz clock pressure: below 25% of starting clock -> drop depth & raise slip rate
        time_trouble = 0.0
        if time_ms is not None:
            if self.init_time_ms is None or time_ms > self.init_time_ms:
                self.init_time_ms = max(1000, time_ms)
            thresh = self.init_time_ms * 0.25
            if time_ms < thresh and thresh > 0:
                time_trouble = min(1.0, (thresh - time_ms) / thresh)

        target_depth = interp_table(self.elo, self.depth_curve) - 0.85 * time_trouble
        base_d = max(1, int(math.floor(target_depth)))
        frac = max(0.0, target_depth - base_d)
        depth = base_d + (1 if self.rng.random() < frac else 0)

        infos = self.engine.analyse(
            board,
            chess.engine.Limit(depth=depth),
            multipv=min(12, len(legal_moves)),
        )
        cands: list[tuple[chess.Move, int]] = []
        seen: set[chess.Move] = set()
        for info in infos:
            pv = info.get("pv")
            score = info.get("score")
            if not pv or score is None:
                continue
            mv = pv[0]
            if mv in seen:
                continue
            seen.add(mv)
            cands.append((mv, score_to_cp(score, board.turn)))

        if not cands:
            return self.rng.choice(legal_moves)
        cands.sort(key=lambda x: x[1], reverse=True)
        if len(cands) == 1:
            return cands[0][0]

        best_mv, best_cp = cands[0]
        second_cp = cands[1][1]
        inacc_p = interp_table(self.elo, self.inacc_curve) + 0.04 * time_trouble
        blunder_p = interp_table(self.elo, self.blunder_curve) + 0.025 * time_trouble
        inacc_cap = int(round(interp_table(self.elo, self.inacc_max_cp)))
        blunder_cap = int(round(interp_table(self.elo, self.blunder_max_cp)))

        # Forced/huge-gap recapture/mate is only missed under rare blunder roll
        obvious_gap = best_cp - second_cp
        if obvious_gap >= 250 and best_cp > -300:
            if self.rng.random() >= blunder_p * 0.45:
                return best_mv

        roll = self.rng.random()
        if roll < blunder_p:
            # Realistic human blunder (natural active move in the blunder window)
            pool = [(mv, cp) for mv, cp in cands[1:] if 80 <= (best_cp - cp) <= blunder_cap]
            if not pool:
                pool = [(mv, cp) for mv, cp in cands[1:] if (best_cp - cp) >= 60]
            if pool:
                weights = []
                for mv, cp in pool:
                    w = 1.0
                    if board.is_capture(mv):
                        w *= 2.2
                    if board.gives_check(mv):
                        w *= 1.8
                    loss = max(60, best_cp - cp)
                    w *= 1.0 / (1.0 + (loss / 180.0))
                    weights.append(w)
                return self.rng.choices([m for m, _ in pool], weights=weights, k=1)[0]

        elif roll < blunder_p + inacc_p:
            # Realistic human inaccuracy in the Elo-scaled inaccuracy window
            pool = [(mv, cp) for mv, cp in cands[1:] if 20 <= (best_cp - cp) <= inacc_cap]
            if pool:
                weights = []
                for mv, cp in pool:
                    w = 1.0
                    if board.is_capture(mv):
                        w *= 1.6
                    if board.gives_check(mv):
                        w *= 1.5
                    if board.is_castling(mv):
                        w *= 1.8
                    weights.append(w)
                return self.rng.choices([m for m, _ in pool], weights=weights, k=1)[0]

        # Normal human move selection over near-best window (<= 65 cp)
        temp = interp_table(self.elo, self.temp_curve)
        near = [(mv, cp) for mv, cp in cands if (best_cp - cp) <= 65] or [cands[0]]
        weights = []
        for idx, (mv, cp) in enumerate(near):
            loss = max(0, best_cp - cp)
            w = math.exp(-loss / temp)
            if idx == 0:
                w *= 1.15
            if board.is_castling(mv):
                w *= 1.4
            elif board.gives_check(mv):
                w *= 1.2
            elif board.is_capture(mv):
                w *= 1.15
            weights.append(w)
        return self.rng.choices([m for m, _ in near], weights=weights, k=1)[0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--elo", type=int, default=1500)
    args = parser.parse_args()

    sim = SimulatedHumanBlitz(args.elo)
    board = chess.Board()

    try:
        for raw in sys.stdin:
            line = raw.strip()
            if not line:
                continue
            parts = line.split()
            cmd = parts[0]

            if cmd == "uci":
                print(f"id name SimHumanBlitz_{sim.elo}")
                print("id author HumanFish Empirical Calibration")
                print(f"option name SimElo type spin default {sim.elo} min 1000 max 2300")
                print("uciok", flush=True)
            elif cmd == "isready":
                print("readyok", flush=True)
            elif cmd == "setoption":
                if "name" in parts and "value" in parts:
                    ni = parts.index("name") + 1
                    vi = parts.index("value")
                    opt_name = " ".join(parts[ni:vi])
                    opt_val = " ".join(parts[vi + 1 :])
                    if opt_name == "SimElo":
                        new_elo = max(1000, min(2300, int(opt_val)))
                        sim.elo = new_elo
            elif cmd == "ucinewgame":
                board = chess.Board()
                sim.init_time_ms = None
            elif cmd == "position":
                idx = 1
                if idx < len(parts) and parts[idx] == "startpos":
                    board = chess.Board()
                    idx += 1
                elif idx < len(parts) and parts[idx] == "fen":
                    idx += 1
                    fen_tokens: list[str] = []
                    while idx < len(parts) and parts[idx] != "moves":
                        fen_tokens.append(parts[idx])
                        idx += 1
                    board = chess.Board(" ".join(fen_tokens))
                if idx < len(parts) and parts[idx] == "moves":
                    for uci in parts[idx + 1 :]:
                        board.push_uci(uci)
            elif cmd == "go":
                rem_ms = None
                flag = "wtime" if board.turn == chess.WHITE else "btime"
                if flag in parts:
                    fi = parts.index(flag)
                    if fi + 1 < len(parts):
                        try:
                            rem_ms = int(parts[fi + 1])
                        except ValueError:
                            rem_ms = None
                mv = sim.choose_move(board, time_ms=rem_ms)
                print(f"bestmove {mv.uci()}", flush=True)
            elif cmd == "quit":
                break
    finally:
        sim.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
