#!/usr/bin/env python3
"""Extract candidate move features via Stockfish `humanextract` and train
a conditional softmax style model for a target player (e.g. GothamChess, MagnusCarlsen).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import chess
import chess.pgn
import numpy as np


def player_matches(name: str, patterns: list[str]) -> bool:
    low = name.lower()
    return any(p in low for p in patterns)


def sample_positions_from_pgn(
    pgn_path: Path,
    patterns: list[str],
    out_tsv: Path,
    max_positions: int,
    min_ply: int = 8,
    max_per_game: int = 6,
) -> tuple[int, int]:
    """Stream PGN games and sample non-book decision positions evenly across games."""
    games_seen = 0
    games_used = 0
    positions = 0
    seen_fens: set[str] = set()

    with pgn_path.open(encoding="utf-8", errors="replace") as src, out_tsv.open(
        "w", encoding="utf-8"
    ) as dst:
        while positions < max_positions:
            game = chess.pgn.read_game(src)
            if game is None:
                break
            games_seen += 1

            w_match = player_matches(game.headers.get("White", ""), patterns)
            b_match = player_matches(game.headers.get("Black", ""), patterns)
            if not (w_match or b_match):
                continue

            board = game.board()
            game_pos: list[tuple[str, str]] = []
            for ply, move in enumerate(game.mainline_moves()):
                if move not in board.legal_moves:
                    break
                is_target = (board.turn == chess.WHITE and w_match) or (
                    board.turn == chess.BLACK and b_match
                )
                if ply >= min_ply and is_target and board.legal_moves.count() > 1:
                    fen = board.fen()
                    if fen not in seen_fens:
                        game_pos.append((fen, move.uci()))
                board.push(move)

            if not game_pos:
                continue

            # Evenly stride across the game (opening exit -> middlegame -> endgame)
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
            if games_used % 2000 == 0:
                print(f"[sample] {games_used} games -> {positions} positions", flush=True)

    return games_used, positions


def run_worker(args: tuple[Path, Path, Path, int, int]) -> Path:
    engine, tsv_chunk, csv_chunk, depth, multipv = args
    cmd = (
        f"humanextract input {tsv_chunk} output {csv_chunk} "
        f"depth {depth} multipv {multipv}\nquit\n"
    )
    proc = subprocess.run(
        [str(engine)],
        input=cmd,
        text=True,
        capture_output=True,
        cwd=str(engine.parent),
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Worker failed: {proc.stderr}")
    return csv_chunk


def extract_features_parallel(
    engine: Path,
    tsv_path: Path,
    workers: int,
    depth: int,
    multipv: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str]]:
    lines = tsv_path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise RuntimeError("No positions sampled.")

    with tempfile.TemporaryDirectory(prefix="hf_extract_") as tmp:
        tmp_dir = Path(tmp)
        chunk_size = (len(lines) + workers - 1) // workers
        tasks: list[tuple[Path, Path, Path, int, int]] = []
        for idx in range(workers):
            chunk = lines[idx * chunk_size : (idx + 1) * chunk_size]
            if not chunk:
                continue
            tsv_chunk = tmp_dir / f"in_{idx}.tsv"
            csv_chunk = tmp_dir / f"out_{idx}.csv"
            tsv_chunk.write_text("\n".join(chunk) + "\n", encoding="utf-8")
            tasks.append((engine, tsv_chunk, csv_chunk, depth, multipv))

        t0 = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(tasks)) as pool:
            csv_files = list(pool.map(run_worker, tasks))
        print(f"[extract] {len(lines)} positions processed in {time.time() - t0:.1f}s", flush=True)

        pos_ids: list[int] = []
        labels: list[int] = []
        feats: list[list[float]] = []
        feat_names: list[str] = []
        pos_offset = 0

        for csv_file in csv_files:
            if not csv_file.exists():
                continue
            with csv_file.open(encoding="utf-8") as fh:
                header = fh.readline().strip().split(",")
                if not feat_names:
                    feat_names = header[2:]
                max_pid_in_file = 0
                for raw in fh:
                    parts = raw.strip().split(",")
                    if len(parts) != len(header):
                        continue
                    pid = int(parts[0])
                    if pid > max_pid_in_file:
                        max_pid_in_file = pid
                    pos_ids.append(pos_offset + pid)
                    labels.append(int(parts[1]))
                    feats.append([float(x) for x in parts[2:]])
                pos_offset += max_pid_in_file

    return (
        np.array(pos_ids, dtype=np.int32),
        np.array(labels, dtype=np.int8),
        np.array(feats, dtype=np.float32),
        feat_names,
    )


def build_group_index(pos_ids: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (starts, ends) slice indices for each unique consecutive PosId."""
    changes = np.flatnonzero(np.diff(pos_ids) != 0) + 1
    starts = np.concatenate(([0], changes))
    ends = np.concatenate((changes, [len(pos_ids)]))
    return starts, ends


def evaluate_groups(
    X: np.ndarray,
    y: np.ndarray,
    starts: np.ndarray,
    ends: np.ndarray,
    w: np.ndarray,
) -> tuple[float, float, float]:
    logits = X @ w
    nll = 0.0
    top1 = 0
    top3 = 0
    total = len(starts)

    for s, e in zip(starts, ends):
        g_logits = logits[s:e]
        g_y = y[s:e]
        human_idx = int(np.argmax(g_y))
        m = float(np.max(g_logits))
        exp_l = np.exp(g_logits - m)
        probs = exp_l / float(np.sum(exp_l))
        nll -= float(np.log(max(probs[human_idx], 1e-12)))

        order = np.argsort(-g_logits, kind="mergesort")
        if order[0] == human_idx:
            top1 += 1
        if human_idx in order[:3]:
            top3 += 1

    return nll / max(1, total), top1 / max(1, total), top3 / max(1, total)


def train_conditional_softmax(
    X: np.ndarray,
    y: np.ndarray,
    starts: np.ndarray,
    ends: np.ndarray,
    val_frac: float = 0.2,
    epochs: int = 120,
    lr: float = 0.04,
    l2: float = 5e-4,
    seed: int = 42,
) -> tuple[np.ndarray, dict[str, float]]:
    rng = np.random.default_rng(seed)
    n_groups = len(starts)
    perm = rng.permutation(n_groups)
    n_val = max(1, int(n_groups * val_frac))
    val_idx = perm[:n_val]
    tr_idx = perm[n_val:]

    tr_starts, tr_ends = starts[tr_idx], ends[tr_idx]
    val_starts, val_ends = starts[val_idx], ends[val_idx]

    n_features = X.shape[1]
    w = np.zeros(n_features, dtype=np.float64)
    w[0] = 2.0  # prior on sfDiff

    # Stockfish #1 baseline on validation set
    w_sf = np.zeros(n_features, dtype=np.float64)
    w_sf[0] = 1.0
    _, sf_top1, sf_top3 = evaluate_groups(X, y, val_starts, val_ends, w_sf)

    # Adam optimizer over shuffled position groups
    m_adam = np.zeros_like(w)
    v_adam = np.zeros_like(w)
    beta1, beta2, eps = 0.9, 0.999, 1e-8
    batch_size = 512
    step = 0
    best_val_nll = float("inf")
    best_w = w.copy()

    for epoch in range(1, epochs + 1):
        order = rng.permutation(len(tr_starts))
        for b_start in range(0, len(order), batch_size):
            batch_ids = order[b_start : b_start + batch_size]
            grad = np.zeros_like(w)
            for idx in batch_ids:
                s, e = tr_starts[idx], tr_ends[idx]
                g_x = X[s:e]
                g_y = y[s:e]
                g_logits = g_x @ w
                mx = float(np.max(g_logits))
                exp_l = np.exp(g_logits - mx)
                probs = exp_l / float(np.sum(exp_l))
                diff = probs - g_y
                grad += g_x.T @ diff

            grad = grad / len(batch_ids) + l2 * w
            step += 1
            m_adam = beta1 * m_adam + (1.0 - beta1) * grad
            v_adam = beta2 * v_adam + (1.0 - beta2) * (grad * grad)
            m_hat = m_adam / (1.0 - beta1**step)
            v_hat = v_adam / (1.0 - beta2**step)
            w -= lr * m_hat / (np.sqrt(v_hat) + eps)

        if epoch % 20 == 0 or epoch == epochs:
            val_nll, val_top1, val_top3 = evaluate_groups(X, y, val_starts, val_ends, w)
            if val_nll < best_val_nll:
                best_val_nll = val_nll
                best_w = w.copy()
            print(
                f"  epoch {epoch:3d} | val_nll={val_nll:.4f} | "
                f"top1={val_top1*100:.2f}% (SF={sf_top1*100:.2f}%) | "
                f"top3={val_top3*100:.2f}% (SF={sf_top3*100:.2f}%)",
                flush=True,
            )

    val_nll, val_top1, val_top3 = evaluate_groups(X, y, val_starts, val_ends, best_w)
    metrics = {
        "train_positions": float(len(tr_starts)),
        "val_positions": float(len(val_starts)),
        "sf_top1": sf_top1,
        "sf_top3": sf_top3,
        "model_nll": val_nll,
        "model_top1": val_top1,
        "model_top3": val_top3,
    }
    return best_w, metrics


def update_cpp_weights(cpp_path: Path, symbol: str, weights: np.ndarray) -> None:
    text = cpp_path.read_text(encoding="utf-8")
    formatted = ", ".join(f"{val:.4f}" for val in weights)
    pattern = re.compile(
        rf"(constexpr FeatureVector {symbol} = \{{)[^}}]*(\}};)",
        re.DOTALL,
    )
    new_text, count = pattern.subn(rf"\1\n  {formatted}\2", text, count=1)
    if count != 1:
        raise RuntimeError(f"Could not find {symbol} in {cpp_path}")
    cpp_path.write_text(new_text, encoding="utf-8")
    print(f"Updated {symbol} in {cpp_path}", flush=True)


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("--player", required=True, help="Comma-separated player name substrings")
    parser.add_argument("--symbol", default="", help="C++ weight symbol to update (e.g. GothamWeights)")
    parser.add_argument("--engine", type=Path, default=repo / "src" / "stockfish")
    parser.add_argument("--max-positions", type=int, default=55000)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--multipv", type=int, default=12)
    parser.add_argument("--epochs", type=int, default=100)
    args = parser.parse_args()

    patterns = [p.strip().lower() for p in args.player.split(",") if p.strip()]
    with tempfile.TemporaryDirectory(prefix="hf_sample_") as tmp:
        tsv_path = Path(tmp) / "positions.tsv"
        games_used, pos_count = sample_positions_from_pgn(
            args.pgn, patterns, tsv_path, args.max_positions
        )
        print(f"Sampled {pos_count} positions from {games_used} games in {args.pgn.name}", flush=True)
        pos_ids, labels, X, feat_names = extract_features_parallel(
            args.engine.resolve(), tsv_path, args.workers, args.depth, args.multipv
        )

    starts, ends = build_group_index(pos_ids)
    print(f"Extracted {len(starts)} valid decision positions ({len(X)} candidate rows)", flush=True)

    w, metrics = train_conditional_softmax(X, labels, starts, ends, epochs=args.epochs)
    print("\n=== Learned Weights ===", flush=True)
    for name, val in zip(feat_names, w):
        print(f"  {name:20s}: {val:+.4f}", flush=True)
    print("Metrics:", metrics, flush=True)

    if args.symbol:
        update_cpp_weights(repo / "src" / "human" / "style_model.cpp", args.symbol, w)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
