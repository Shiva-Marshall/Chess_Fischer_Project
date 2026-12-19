#!/usr/bin/env python3
"""Analyze thousands of human games across Elo bands (1200..2100), measure real
human centipawn loss / match rate / blunder distributions, and train a 23-feature
conditional softmax ML style model for each Elo band.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import chess.pgn
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train_personality as tp  # noqa: E402

BANDS = [1200, 1300, 1500, 1800, 2000, 2100]


def sample_elo_band_positions(
    pgn_path: Path,
    band: int,
    out_tsv: Path,
    max_positions: int,
    half_width: int = 55,
    min_ply: int = 6,
    max_per_game: int = 10,
) -> tuple[int, int]:
    games_used = 0
    positions = 0
    seen_fens: set[str] = set()
    lo, hi = band - half_width, band + half_width

    with pgn_path.open(encoding="utf-8", errors="replace") as src, out_tsv.open(
        "w", encoding="utf-8"
    ) as dst:
        while positions < max_positions:
            game = chess.pgn.read_game(src)
            if game is None:
                break
            try:
                w_elo = int(game.headers.get("WhiteElo", "0"))
                b_elo = int(game.headers.get("BlackElo", "0"))
            except ValueError:
                continue

            board = game.board()
            game_pos: list[tuple[str, str]] = []
            for ply, move in enumerate(game.mainline_moves()):
                if move not in board.legal_moves:
                    break
                cur_elo = w_elo if board.turn == chess.WHITE else b_elo
                if ply >= min_ply and (lo <= cur_elo <= hi) and board.legal_moves.count() > 1:
                    fen = board.fen()
                    if fen not in seen_fens:
                        game_pos.append((fen, move.uci()))
                board.push(move)

            if not game_pos:
                continue

            if len(game_pos) > max_per_game:
                step = len(game_pos) / max_per_game
                chosen = [game_pos[int(i * step)] for i in range(max_per_game)]
            else:
                chosen = game_pos

            for fen, uci in chosen:
                if positions >= max_positions:
                    break
                seen_fens.add(fen)
                dst.write(f"{fen}\t{uci}\n")
                positions += 1

            games_used += 1

    return games_used, positions


def compute_empirical_stats(
    X: np.ndarray,
    y: np.ndarray,
    starts: np.ndarray,
    ends: np.ndarray,
    feat_names: list[str],
) -> dict[str, float]:
    """Compute exact human play behavior metrics across decision positions."""
    human_mask = y == 1
    H = X[human_mask]
    losses_cp = -H[:, 0] * 100.0  # X[:,0] is sfDiff in [-5.0, 0.0] pawns

    idx_map = {n: i for i, n in enumerate(feat_names)}
    sf_match = 0
    sf_top3 = 0
    for s, e in zip(starts, ends):
        g_sf = X[s:e, 0]
        g_y = y[s:e]
        h_idx = int(np.argmax(g_y))
        order = np.argsort(-g_sf, kind="mergesort")
        if h_idx == order[0] or g_sf[h_idx] >= g_sf[order[0]] - 0.01:
            sf_match += 1
        if h_idx in order[:3]:
            sf_top3 += 1

    n = max(1, len(starts))
    return {
        "positions": float(len(starts)),
        "sf_top1_match_pct": float(sf_match / n * 100.0),
        "sf_top3_match_pct": float(sf_top3 / n * 100.0),
        "acpl_cp": float(np.mean(losses_cp)),
        "median_loss_cp": float(np.median(losses_cp)),
        "p75_loss_cp": float(np.percentile(losses_cp, 75)),
        "p90_loss_cp": float(np.percentile(losses_cp, 90)),
        "inaccuracy_50_150_pct": float(np.mean((losses_cp >= 50.0) & (losses_cp < 200.0)) * 100.0),
        "blunder_200plus_pct": float(np.mean(losses_cp >= 200.0) * 100.0),
        "capture_pct": float(np.mean(H[:, idx_map["isCapture"]]) * 100.0),
        "check_pct": float(np.mean(H[:, idx_map["givesCheck"]]) * 100.0),
        "queen_trade_pct": float(np.mean(H[:, idx_map["isQueenTrade"]]) * 100.0),
        "minor_trade_pct": float(np.mean(H[:, idx_map["isMinorTrade"]]) * 100.0),
        "sacrifice_rate_pct": float(np.mean(H[:, idx_map["sacrifice"]] > 0.05) * 100.0),
        "avg_risk": float(np.mean(H[:, idx_map["risk"]]) * 100.0),
    }


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bands", default="1200,1300,1500,1800,2000,2100")
    parser.add_argument("--max-positions", type=int, default=30000)
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--multipv", type=int, default=12)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--engine", type=Path, default=repo / "src" / "stockfish")
    parser.add_argument(
        "--out-json", type=Path, default=repo / "data" / "elo_bands" / "elo_analysis_summary.json"
    )
    args = parser.parse_args()

    bands = [int(b.strip()) for b in args.bands.split(",") if b.strip()]
    summary: dict[str, dict] = {}
    feat_names: list[str] = []

    for band in bands:
        pgn_path = repo / "data" / "elo_bands" / f"elo_{band}.pgn"
        if not pgn_path.exists():
            raise FileNotFoundError(f"Missing Elo band dataset: {pgn_path}")

        print(f"\n==================== ELO BAND {band} ====================", flush=True)
        with tempfile.TemporaryDirectory(prefix=f"hf_elo_{band}_") as tmp:
            tsv_path = Path(tmp) / f"elo_{band}.tsv"
            games_used, pos_count = sample_elo_band_positions(
                pgn_path, band, tsv_path, args.max_positions
            )
            print(f"[sample:{band}] {pos_count} positions from {games_used} games", flush=True)
            pos_ids, labels, X, names = tp.extract_features_parallel(
                args.engine.resolve(), tsv_path, args.workers, args.depth, args.multipv
            )
            feat_names = names

        starts, ends = tp.build_group_index(pos_ids)
        emp = compute_empirical_stats(X, labels, starts, ends, feat_names)
        print(
            f"[stats:{band}] ACPL={emp['acpl_cp']:.1f}cp | Top1={emp['sf_top1_match_pct']:.1f}% | "
            f"Top3={emp['sf_top3_match_pct']:.1f}% | Blunder(>=200cp)={emp['blunder_200plus_pct']:.1f}% | "
            f"QTrade={emp['queen_trade_pct']:.2f}% | Sac={emp['sacrifice_rate_pct']:.2f}%",
            flush=True,
        )

        w, ml_metrics = tp.train_conditional_softmax(
            X, labels, starts, ends, epochs=args.epochs, seed=100 + band
        )
        print(
            f"[ml:{band}] w[sfDiff]={w[0]:+.4f} | val_nll={ml_metrics['model_nll']:.4f} | "
            f"model_top1={ml_metrics['model_top1']*100:.2f}% (SF={ml_metrics['sf_top1']*100:.2f}%) | "
            f"model_top3={ml_metrics['model_top3']*100:.2f}%",
            flush=True,
        )
        summary[str(band)] = {
            "games_sampled": games_used,
            "empirical": emp,
            "ml_metrics": ml_metrics,
            "feature_names": feat_names,
            "weights": [round(float(x), 4) for x in w],
        }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nSaved full multi-Elo analysis & ML weights -> {args.out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
