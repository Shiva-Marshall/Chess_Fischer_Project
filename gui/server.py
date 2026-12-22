#!/usr/bin/env python3
"""Local web GUI server for playing against HumanFish over UCI."""

from __future__ import annotations

import argparse
import asyncio
import ctypes
import io
import json
import math
import mimetypes
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

try:
    import chess as _pychess
    import chess.polyglot as _pychess_polyglot
except Exception:
    _pychess = None
    _pychess_polyglot = None

try:
    import edge_tts as _edge_tts
except Exception:
    _edge_tts = None


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_ENGINE = ROOT_DIR / "src" / "stockfish"
STATIC_DIR = Path(__file__).resolve().parent / "static"


def is_square_attacked(grid: list[list[str | None]], target_r: int, target_f: int, by_white: bool) -> bool:
    """Return True if any piece belonging to by_white attacks (target_r, target_f)."""
    pawn = "P" if by_white else "p"
    knight = "N" if by_white else "n"
    bishop = "B" if by_white else "b"
    rook = "R" if by_white else "r"
    queen = "Q" if by_white else "q"
    king = "K" if by_white else "k"

    # Pawns attack diagonally forward relative to their color
    pawn_dir = -1 if by_white else 1
    pr = target_r + pawn_dir
    if 0 <= pr < 8:
        for df in (-1, 1):
            pf = target_f + df
            if 0 <= pf < 8 and grid[pr][pf] == pawn:
                return True

    # Knights
    for dr, df in ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)):
        nr, nf = target_r + dr, target_f + df
        if 0 <= nr < 8 and 0 <= nf < 8 and grid[nr][nf] == knight:
            return True

    # Kings (adjacent squares)
    for dr in (-1, 0, 1):
        for df in (-1, 0, 1):
            if dr == 0 and df == 0:
                continue
            kr, kf = target_r + dr, target_f + df
            if 0 <= kr < 8 and 0 <= kf < 8 and grid[kr][kf] == king:
                return True

    # Diagonals (bishop / queen)
    for dr, df in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        r, f = target_r + dr, target_f + df
        while 0 <= r < 8 and 0 <= f < 8:
            ch = grid[r][f]
            if ch is not None:
                if ch in (bishop, queen):
                    return True
                break
            r += dr
            f += df

    # Orthogonals (rook / queen)
    for dr, df in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        r, f = target_r + dr, target_f + df
        while 0 <= r < 8 and 0 <= f < 8:
            ch = grid[r][f]
            if ch is not None:
                if ch in (rook, queen):
                    return True
                break
            r += dr
            f += df

    return False


def normalize_and_validate_fen(fen: str) -> tuple[str | None, str | None]:
    parts = fen.strip().split()
    if len(parts) < 4 or len(parts) > 6:
        return None, "FEN must have 4 to 6 space-separated fields."

    board_part, turn, castling, ep = parts[0], parts[1], parts[2], parts[3]
    ranks = board_part.split("/")
    if len(ranks) != 8:
        return None, "FEN board must have 8 ranks separated by '/'."

    grid: list[list[str | None]] = [[None] * 8 for _ in range(8)]
    wk = 0
    bk = 0
    wk_pos = (0, 0)
    bk_pos = (7, 0)
    for r_idx, rank_str in enumerate(ranks):
        board_r = 7 - r_idx
        files = 0
        for ch in rank_str:
            if ch.isdigit() and "1" <= ch <= "8":
                files += int(ch)
            elif ch in "PNBRQKpnbrqk":
                if files >= 8:
                    return None, f"Rank {8 - r_idx} has too many squares."
                if ch in ("P", "p") and r_idx in (0, 7):
                    return None, "Pawns cannot be placed on the 1st or 8th rank."
                grid[board_r][files] = ch
                if ch == "K":
                    wk += 1
                    wk_pos = (board_r, files)
                elif ch == "k":
                    bk += 1
                    bk_pos = (board_r, files)
                files += 1
            else:
                return None, f"Invalid FEN piece character '{ch}'."
        if files != 8:
            return None, f"Rank {8 - r_idx} does not have 8 squares."

    if wk != 1 or bk != 1:
        return None, "Board must contain exactly one White king and one Black king."
    if turn not in ("w", "b"):
        return None, "Side to move must be 'w' or 'b'."
    if castling != "-" and any(c not in "KQkq" for c in castling):
        return None, "Invalid castling rights field."
    if ep != "-" and not re.match(r"^[a-h][36]$", ep):
        return None, "Invalid en passant square."

    # Guard against positions where the non-moving king can already be captured
    opp_king_pos = bk_pos if turn == "w" else wk_pos
    if is_square_attacked(grid, opp_king_pos[0], opp_king_pos[1], by_white=(turn == "w")):
        side_label = "Black" if turn == "w" else "White"
        return (
            None,
            f"Opponent ({side_label}) king is in check on the current turn. Switch Side to Move or adjust pieces.",
        )

    # Auto-sanitize castling flags if king/rook moved from home squares
    if castling != "-":
        valid_c = ""
        if "K" in castling and grid[0][4] == "K" and grid[0][7] == "R":
            valid_c += "K"
        if "Q" in castling and grid[0][4] == "K" and grid[0][0] == "R":
            valid_c += "Q"
        if "k" in castling and grid[7][4] == "k" and grid[7][7] == "r":
            valid_c += "k"
        if "q" in castling and grid[7][4] == "k" and grid[7][0] == "r":
            valid_c += "q"
        parts[2] = valid_c or "-"

    if len(parts) == 4:
        parts.extend(["0", "1"])
    elif len(parts) == 5:
        parts.append("1")

    return " ".join(parts), None


def has_insufficient_material(fen: str) -> bool:
    board_part = fen.split()[0]
    pieces: list[tuple[str, int, int]] = []
    rank = 7
    file_idx = 0
    for ch in board_part:
        if ch == "/":
            rank -= 1
            file_idx = 0
        elif ch.isdigit():
            file_idx += int(ch)
        else:
            if ch.lower() not in ("k",):
                pieces.append((ch, file_idx, rank))
            file_idx += 1

    if not pieces:
        return True  # K vs K
    if len(pieces) == 1 and pieces[0][0].lower() in ("n", "b"):
        return True  # K+N vs K or K+B vs K
    if len(pieces) == 2:
        p1, p2 = pieces
        if p1[0].lower() == "b" and p2[0].lower() == "b" and p1[0] != p2[0]:
            color1 = (p1[1] + p1[2]) & 1
            color2 = (p2[1] + p2[2]) & 1
            if color1 == color2:
                return True  # K+B vs K+B on same-colored squares
    return False


def parse_board_map(fen: str) -> dict[str, str]:
    board: dict[str, str] = {}
    board_part = fen.split()[0]
    rank = 7
    file_idx = 0
    for ch in board_part:
        if ch == "/":
            rank -= 1
            file_idx = 0
        elif ch.isdigit():
            file_idx += int(ch)
        else:
            sq = "abcdefgh"[file_idx] + str(rank + 1)
            board[sq] = ch
            file_idx += 1
    return board


def uci_to_san(
    prev_fen: str,
    prev_legal_moves: list[str],
    uci: str,
    next_incheck: bool,
    next_status: str,
) -> tuple[str, dict[str, bool]]:
    board = parse_board_map(prev_fen)
    from_sq = uci[:2]
    to_sq = uci[2:4]
    promo = uci[4].upper() if len(uci) == 5 else ""
    piece = board.get(from_sq, "P")
    pt = piece.upper()

    is_castle = pt == "K" and abs(ord(from_sq[0]) - ord(to_sq[0])) == 2
    is_capture = (to_sq in board) or (pt == "P" and from_sq[0] != to_sq[0])

    if is_castle:
        san = "O-O" if to_sq[0] == "g" else "O-O-O"
    elif pt == "P":
        san = f"{from_sq[0]}x{to_sq}" if is_capture else to_sq
        if promo:
            san += f"={promo}"
    else:
        disambig = ""
        others = [
            m
            for m in prev_legal_moves
            if m[:4] != uci[:4] and m[2:4] == to_sq and board.get(m[:2], "") == piece
        ]
        if others:
            same_file = any(m[0] == from_sq[0] for m in others)
            same_rank = any(m[1] == from_sq[1] for m in others)
            if not same_file:
                disambig = from_sq[0]
            elif not same_rank:
                disambig = from_sq[1]
            else:
                disambig = from_sq
        cap_sym = "x" if is_capture else ""
        san = f"{pt}{disambig}{cap_sym}{to_sq}"

    if next_status == "checkmate":
        san += "#"
    elif next_incheck:
        san += "+"

    meta = {
        "isCapture": is_capture,
        "isCastle": is_castle,
        "isCheck": next_incheck,
        "isPromotion": bool(promo),
    }
    return san, meta


_PIECE_MAT_VALS = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900}


def material_white_pov(fen: str) -> tuple[int, int]:
    """Return (white_material - black_material, total_non_king_material)."""
    white_m = 0
    black_m = 0
    for ch in fen.split()[0]:
        up = ch.upper()
        val = _PIECE_MAT_VALS.get(up, 0)
        if val:
            if ch.isupper():
                white_m += val
            else:
                black_m += val
    return white_m - black_m, white_m + black_m


def win_pct_white(eval_cp: int | None, eval_mate: int | None, turn: str) -> float:
    """Convert side-to-move eval into White expected win percentage [0..100]."""
    sign = 1.0 if turn == "w" else -1.0
    if eval_mate is not None:
        return 100.0 if (eval_mate * sign) > 0 else 0.0
    cp = float(eval_cp or 0) * sign
    cp = max(-4000.0, min(4000.0, cp))
    return 50.0 + 50.0 * (2.0 / (1.0 + math.exp(-0.00368208 * cp)) - 1.0)


def move_accuracy_from_drop(win_drop: float) -> float:
    """Lichess/CAPS-style move accuracy in [0..100] from expected win% drop."""
    d = max(0.0, win_drop)
    acc = 103.1668 * math.exp(-0.04354 * d) - 3.1669
    return max(0.0, min(100.0, acc))


def base_san_for_uci(prev_fen: str, prev_legal_moves: list[str], uci: str) -> str:
    """Compute base SAN without trailing +/# so PGN tokens match without engine lookahead."""
    board = parse_board_map(prev_fen)
    from_sq = uci[:2]
    to_sq = uci[2:4]
    promo = uci[4].upper() if len(uci) == 5 else ""
    piece = board.get(from_sq, "P")
    pt = piece.upper()
    is_castle = pt == "K" and abs(ord(from_sq[0]) - ord(to_sq[0])) == 2
    is_capture = (to_sq in board) or (pt == "P" and from_sq[0] != to_sq[0])

    if is_castle:
        return "O-O" if to_sq[0] == "g" else "O-O-O"
    if pt == "P":
        san = f"{from_sq[0]}x{to_sq}" if is_capture else to_sq
        if promo:
            san += f"={promo}"
        return san

    disambig = ""
    others = [
        m
        for m in prev_legal_moves
        if m[:4] != uci[:4] and m[2:4] == to_sq and board.get(m[:2], "") == piece
    ]
    if others:
        same_file = any(m[0] == from_sq[0] for m in others)
        same_rank = any(m[1] == from_sq[1] for m in others)
        if not same_file:
            disambig = from_sq[0]
        elif not same_rank:
            disambig = from_sq[1]
        else:
            disambig = from_sq
    cap_sym = "x" if is_capture else ""
    return f"{pt}{disambig}{cap_sym}{to_sq}"


def _fen_to_grid(fen: str) -> list[list[str | None]]:
    grid: list[list[str | None]] = [[None] * 8 for _ in range(8)]
    ranks = fen.split()[0].split("/")
    for r_idx, rank_str in enumerate(ranks):
        board_r = 7 - r_idx
        f = 0
        for ch in rank_str:
            if ch.isdigit():
                f += int(ch)
            else:
                grid[board_r][f] = ch
                f += 1
    return grid


_PIECE_FULL_NAME = {
    "P": "Pawn",
    "N": "Knight",
    "B": "Bishop",
    "R": "Rook",
    "Q": "Queen",
    "K": "King",
}


def build_gotham_coach_commentary(
    *,
    ply_idx: int,
    move_num: int,
    turn: str,
    uci: str,
    san: str,
    fen_before: str,
    fen_after: str,
    best_mv: str,
    best_san: str,
    pv_lines: list[dict[str, Any]],
    post_pv_lines: list[dict[str, Any]],
    cls_name: str,
    phase: str,
    win_drop: float,
    eval_after_mate: int | None,
    status_after: str,
    incheck_after: bool,
) -> dict[str, str]:
    """Generate GothamChess-style tactical/positional commentary grounded in board & engine facts."""
    prefix = f"{move_num}." if turn == "w" else f"{move_num}..."
    board_before = parse_board_map(fen_before)
    board_after = parse_board_map(fen_after)
    moved_ch = board_before.get(uci[:2], "P")
    moved_pt = moved_ch.upper()
    moved_name = _PIECE_FULL_NAME.get(moved_pt, "Piece")
    dest_sq = uci[2:4]
    captured_ch = board_before.get(dest_sq)
    cap_name = _PIECE_FULL_NAME.get(captured_ch.upper(), "piece") if captured_ch else None

    opp_top = post_pv_lines[0] if post_pv_lines else {}
    opp_best_uci = opp_top.get("move", "")
    opp_best_san = opp_top.get("san", "")
    opp_target_ch = board_after.get(opp_best_uci[2:4]) if len(opp_best_uci) >= 4 else None
    opp_target_name = _PIECE_FULL_NAME.get(opp_target_ch.upper(), "piece") if opp_target_ch else None

    best_cap_ch = board_before.get(best_mv[2:4]) if len(best_mv) >= 4 else None
    best_cap_name = _PIECE_FULL_NAME.get(best_cap_ch.upper(), "piece") if best_cap_ch else None

    # Check if played piece or another major piece is left attacked on destination square
    grid_after = _fen_to_grid(fen_after)
    dest_f = ord(dest_sq[0]) - ord("a")
    dest_r = int(dest_sq[1]) - 1
    dest_attacked = is_square_attacked(grid_after, dest_r, dest_f, by_white=(turn == "b"))
    dest_defended = is_square_attacked(grid_after, dest_r, dest_f, by_white=(turn == "w"))

    if status_after == "checkmate":
        return {
            "tag": "Checkmate!",
            "headline": f"BOOM! {prefix}{san} is CHECKMATE!",
            "body": "Game over! That finishes the king off cleanly. Always check your checks first — Checks, Captures, Attacks!",
        }

    if cls_name == "brilliant":
        if moved_pt == "R":
            return {
                "tag": "THE ROOK!!",
                "headline": f"AND HE SACRIFICES... THE ROOOOK! ({prefix}{san}!!)",
                "body": "Pure Levy magic! Giving up the Rook shreds open the position and launches a devastating initiative. Click Show Follow-Up to watch the storm unfold!",
            }
        return {
            "tag": "Brilliant Sacrifice",
            "headline": f"WHAT A MOVE! {prefix}{san}!!",
            "body": f"You sacrificed the {moved_name} on {dest_sq} and the engine loves it! Material doesn't matter when the enemy king has no shelter.",
        }

    if cls_name == "great":
        if best_san.startswith("O-O"):
            return {
                "tag": "King Safety",
                "headline": f"Clutch defensive instinct with {prefix}{san}!",
                "body": "Getting the king to safety at the exact critical moment keeps everything rock solid.",
            }
        return {
            "tag": "Great Find",
            "headline": f"Only move found! {prefix}{san}!",
            "body": "High danger levels here—every other move slipped badly, and you nailed the one critical response!",
        }

    if cls_name == "book":
        return {
            "tag": "Opening Book",
            "headline": f"Clean theory: {prefix}{san}",
            "body": "Right out of main opening principles—fight for the center, activate your minor pieces, and prepare to castle early.",
        }

    if cls_name == "best":
        if incheck_after:
            return {
                "tag": "Checks, Captures, Attacks",
                "headline": f"Forcing chess! {prefix}{san} is top engine choice.",
                "body": "You scanned Checks, Captures, Attacks and found the sharpest check right on target.",
            }
        if san.startswith("O-O"):
            return {
                "tag": "King Safety",
                "headline": f"Castle early, castle often! {prefix}{san}",
                "body": "Top move—getting the king out of the center and connecting your rooks sets up a clean middlegame.",
            }
        if phase == "endgame" and moved_pt == "K":
            return {
                "tag": "Endgame King",
                "headline": f"Activate the King! {prefix}{san} is best.",
                "body": "In the endgame the king stops hiding and becomes an attacking piece. Textbook conversion!",
            }
        if cap_name:
            return {
                "tag": "Clinical Capture",
                "headline": f"Boom! {prefix}{san} wins the {cap_name}.",
                "body": "Accurate tactical calculation—zero hesitation taking what the position gave you.",
            }
        return {
            "tag": "Top Move",
            "headline": f"Engine #1 choice: {prefix}{san}!",
            "body": "Super clean. Active pieces, tight coordination, and zero danger-level slips.",
        }

    if cls_name in ("excellent", "good"):
        if best_san != san and best_mv != uci:
            if "+" in best_san:
                tip = f"Look at Checks, Captures, Attacks—{prefix}{best_san} delivered a sharp check to keep maximum pressure."
            elif best_cap_name:
                tip = f"{prefix}{best_san} was even crisper, grabbing the {best_cap_name} cleanly."
            elif best_san.startswith("O-O"):
                tip = f"Good move, though {prefix}{best_san} tucks your king away immediately."
            else:
                tip = f"Totally playable! Slightly stronger was {prefix}{best_san} for extra piece activity."
            return {
                "tag": "Fine-Tuning" if cls_name == "excellent" else "Solid Idea",
                "headline": f"{'Very solid' if cls_name == 'excellent' else 'Playable'}: {prefix}{san}",
                "body": tip,
            }
        return {
            "tag": "Solid Play",
            "headline": f"Clean move: {prefix}{san}",
            "body": "Keeps your pieces coordinated without creating weaknesses.",
        }

    # Inaccuracy / Mistake / Blunder
    if cls_name == "blunder":
        if "#" in best_san:
            return {
                "tag": "Missed Mate!",
                "headline": f"OH NO! You had CHECKMATE with {prefix}{best_san}!",
                "body": "Always check checks first! Slow down and scan Checks, Captures, Attacks—mate was right on the board.",
            }
        if eval_after_mate is not None and ((turn == "w" and eval_after_mate < 0) or (turn == "b" and eval_after_mate > 0) or (eval_after_mate < 0 and opp_best_san)):
            return {
                "tag": "Danger Levels!",
                "headline": f"Watch the mate threat! {prefix}{san} walks into danger.",
                "body": f"The opponent has a crushing attack starting with {opp_best_san or 'a forcing check'}. Play {prefix}{best_san} to defend!",
            }
        if opp_target_name and opp_best_uci[2:4] == dest_sq and not dest_defended:
            return {
                "tag": "Free Piece!",
                "headline": f"Oh no—free {moved_name} on {dest_sq}!",
                "body": f"You moved the {moved_name} straight onto an undefended square! {opp_best_san} grabs it for free. {prefix}{best_san} keeps everything safe.",
            }
        if opp_target_name and opp_best_san:
            return {
                "tag": "Danger Levels!",
                "headline": f"Big swing ({win_drop:.0f}% win drop)! Your {opp_target_name} is in trouble.",
                "body": f"Before moving, ask: 'Is my {opp_target_name} defended?' {opp_best_san} punishes it. Instead, {prefix}{best_san} holds the position together.",
            }
        if best_cap_name:
            return {
                "tag": "Missed Tactic",
                "headline": f"Whoa—{prefix}{san} misses {prefix}{best_san}!",
                "body": f"Checks, Captures, Attacks! {prefix}{best_san} wins material ({best_cap_name}) right away. Hit Show Follow-Up to see why!",
            }
        return {
            "tag": "Critical Blunder",
            "headline": f"Rough slip with {prefix}{san}!",
            "body": f"This lets the opponent right back in (-{win_drop:.0f}% win chance). Playing {prefix}{best_san} kept control of the board.",
        }

    # Inaccuracy or Mistake
    if phase == "opening" and moved_pt == "Q" and ply_idx < 12:
        return {
            "tag": "Opening Principle",
            "headline": f"Don't bring the Queen out too fast! ({prefix}{san})",
            "body": f"Moving the Queen early lets your opponent win free tempos attacking it. Prefer {prefix}{best_san} to develop minor pieces!",
        }
    if phase == "opening" and best_san.startswith("O-O"):
        return {
            "tag": "King Safety",
            "headline": f"Time to castle! {prefix}{best_san} was better.",
            "body": "Leaving your king in the center slows your rooks down. Castle early and bring pieces toward the center.",
        }
    if dest_attacked and not dest_defended and moved_pt != "P":
        return {
            "tag": "Danger Levels",
            "headline": f"Careful—that {moved_name} on {dest_sq} can be targeted!",
            "body": f"Check danger levels before landing on undefended squares. {prefix}{best_san} kept your pieces tighter.",
        }
    if best_cap_name:
        return {
            "tag": "Checks, Captures, Attacks",
            "headline": f"Missed a crisp capture: {prefix}{best_san}!",
            "body": f"Scan captures first—taking on {best_mv[2:4]} kept the initiative instead of drifting with {prefix}{san}.",
        }
    return {
        "tag": "Coach Tip",
        "headline": f"{'Inaccuracy' if cls_name == 'inaccuracy' else 'Mistake'}: {prefix}{san}",
        "body": f"Drops {win_drop:.0f}% win chance. Better was {prefix}{best_san}—click Show Follow-Up to see how Stockfish continues!",
    }


def _build_game_coach_summary(
    white_rc: dict[str, Any],
    black_rc: dict[str, Any],
    analyzed_moves: list[dict[str, Any]],
    headers: dict[str, str],
) -> dict[str, Any]:
    w_name = headers.get("White", "White")
    b_name = headers.get("Black", "Black")
    w_bl = white_rc["counts"]["blunder"] + white_rc["counts"]["mistake"]
    b_bl = black_rc["counts"]["blunder"] + black_rc["counts"]["mistake"]
    bril = sum(1 for m in analyzed_moves if m["classification"] == "brilliant")
    if bril > 0:
        headline = f"Fireworks! This game featured {bril} brilliant sacrifice{'s' if bril > 1 else ''}!"
    elif white_rc["accuracy"] >= 88 and black_rc["accuracy"] >= 88:
        headline = "Super high-level battle! Both sides kept danger levels sharp."
    elif abs(white_rc["accuracy"] - black_rc["accuracy"]) >= 12:
        leader = w_name if white_rc["accuracy"] > black_rc["accuracy"] else b_name
        headline = f"{leader} dominated accuracy—capitalizing on Checks, Captures, Attacks!"
    else:
        headline = f"Sharp fight! Let's review the {w_bl + b_bl} biggest turning points together."

    bullets = [
        f"{w_name} played at ~{white_rc['estimatedElo']} Elo ({white_rc['accuracy']:.1f} accuracy) vs {b_name} at ~{black_rc['estimatedElo']} Elo ({black_rc['accuracy']:.1f}).",
        "Step through Key Moves with Levy Rozman (GothamChess Coach) & hit Show Follow-Up to see winning continuations live!",
    ]
    return {"headline": headline, "bullets": bullets}


def parse_pgn_text(pgn_text: str) -> tuple[dict[str, str], list[str], list[str | None]]:
    """Parse first game in PGN text into (headers, san_tokens, clk_per_move)."""
    text = (pgn_text or "").strip()
    if not text:
        raise ValueError("PGN is empty.")

    headers: dict[str, str] = {}
    body_lines: list[str] = []
    in_headers = True
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if headers:
                in_headers = False
            continue
        m = re.match(r'^\[([A-Za-z0-9_]+)\s+"(.*)"\]$', line)
        if in_headers and m:
            headers[m.group(1)] = m.group(2)
        else:
            in_headers = False
            # Stop if a second PGN game header begins after moves
            if re.match(r'^\[Event\s+"', line) and body_lines:
                break
            body_lines.append(line)

    movetext = "\n".join(body_lines)
    tokens: list[str] = []
    clocks: list[str | None] = []
    i = 0
    n = len(movetext)
    pending_clk: str | None = None
    last_clk_idx = -1

    while i < n:
        ch = movetext[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "{":
            end = movetext.find("}", i + 1)
            comment = movetext[i + 1 : end if end != -1 else n]
            m_clk = re.search(r"\[%clk\s+([0-9:.]+)\]", comment)
            if m_clk and last_clk_idx >= 0:
                clocks[last_clk_idx] = m_clk.group(1)
            i = (end + 1) if end != -1 else n
            continue
        if ch == ";":
            end = movetext.find("\n", i + 1)
            i = (end + 1) if end != -1 else n
            continue
        if ch == "(":
            depth_p = 1
            i += 1
            while i < n and depth_p > 0:
                if movetext[i] == "{":
                    e2 = movetext.find("}", i + 1)
                    i = (e2 + 1) if e2 != -1 else n
                    continue
                if movetext[i] == "(":
                    depth_p += 1
                elif movetext[i] == ")":
                    depth_p -= 1
                i += 1
            continue
        if ch == "$":
            i += 1
            while i < n and movetext[i].isdigit():
                i += 1
            continue
        j = i
        while j < n and not movetext[j].isspace() and movetext[j] not in "{}();":
            j += 1
        tok = movetext[i:j]
        i = j
        # Strip move-number prefix such as "1." or "12..."
        if re.match(r"^\d+\.+$", tok):
            continue
        tok = re.sub(r"^\d+\.+", "", tok)
        if not tok or tok == "...":
            continue
        if tok in ("1-0", "0-1", "1/2-1/2", "*"):
            break
        # Strip annotation glyphs like !, ?, !!, ?!, etc.
        clean = re.sub(r"[!?]+$", "", tok)
        if clean:
            tokens.append(clean)
            clocks.append(pending_clk)
            last_clk_idx = len(tokens) - 1
            pending_clk = None

    if not tokens:
        raise ValueError("No chess moves found in the PGN.")
    return headers, tokens, clocks


def fetch_chesscom_games(username: str, limit: int = 15) -> dict[str, Any]:
    """Fetch recent standard Chess.com games via public PubAPI."""
    user = re.sub(r"[^A-Za-z0-9_-]", "", (username or "").strip().lower())
    if not user:
        raise ValueError("Please enter a valid Chess.com username.")
    limit = max(1, min(30, int(limit)))
    headers = {"User-Agent": "HumanFish-GameReview/1.0 (local-desktop-gui)"}

    arch_url = f"https://api.chess.com/pub/player/{user}/games/archives"
    req = urllib.request.Request(arch_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            arch_data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise ValueError(f"Chess.com user '{username}' was not found.") from exc
        raise ValueError(f"Chess.com API error ({exc.code}).") from exc
    except Exception as exc:
        raise ValueError(f"Unable to reach Chess.com (offline or timeout): {exc}") from exc

    archives = arch_data.get("archives") or []
    if not archives:
        raise ValueError(f"No public games found for '{username}'.")

    collected: list[dict[str, Any]] = []
    for m_url in reversed(archives[-2:]):
        req_m = urllib.request.Request(m_url, headers=headers)
        with urllib.request.urlopen(req_m, timeout=10) as resp:
            m_data = json.loads(resp.read().decode("utf-8"))
        for g in reversed(m_data.get("games") or []):
            if g.get("rules") != "chess" or not g.get("pgn"):
                continue
            w = g.get("white") or {}
            b = g.get("black") or {}
            collected.append(
                {
                    "url": g.get("url", ""),
                    "white": w.get("username", "White"),
                    "whiteElo": w.get("rating", "?"),
                    "whiteResult": w.get("result", ""),
                    "black": b.get("username", "Black"),
                    "blackElo": b.get("rating", "?"),
                    "blackResult": b.get("result", ""),
                    "timeClass": g.get("time_class", ""),
                    "timeControl": g.get("time_control", ""),
                    "endTime": g.get("end_time", 0),
                    "pgn": g.get("pgn", ""),
                }
            )
            if len(collected) >= limit:
                break
        if len(collected) >= limit:
            break

    return {"username": username.strip(), "games": collected}


def parse_human_candidate(line: str) -> dict[str, Any] | None:
    # Format from HumanValidation::print_candidate:
    # info string HumanFish [SELECTED ]<move> Development <d> Initiative <i> ...
    m = re.match(
        r"^info string HumanFish (SELECTED |\s{9})(\S+)\s+"
        r"Development (-?\d+) Initiative (-?\d+) Attack (-?\d+) Positional (-?\d+) "
        r"Sacrifice (-?\d+) KingSafety (-?\d+) Space (-?\d+) Tempo (-?\d+) Risk (-?\d+) "
        r"HumanBonus (-?\d+) FinalScore (-?\d+)$",
        line,
    )
    if not m:
        return None
    return {
        "selected": m.group(1).strip() == "SELECTED",
        "move": m.group(2),
        "development": int(m.group(3)),
        "initiative": int(m.group(4)),
        "attack": int(m.group(5)),
        "positional": int(m.group(6)),
        "sacrifice": int(m.group(7)),
        "kingSafety": int(m.group(8)),
        "space": int(m.group(9)),
        "tempo": int(m.group(10)),
        "risk": int(m.group(11)),
        "humanBonus": int(m.group(12)),
        "finalScore": int(m.group(13)),
    }


class UCIEngineSession:
    def _spawn(self) -> None:
        self.proc = subprocess.Popen(
            [str(self.engine_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=str(self.engine_path.parent),
        )
        self._send("uci")
        while True:
            if self._readline().strip() == "uciok":
                break
        self._wait_ready()

    def _ensure_alive_locked(self) -> None:
        if self.proc.poll() is not None:
            self._state_cache.clear()
            self._spawn()

    def __init__(self, engine_path: Path) -> None:
        self.engine_path = engine_path.resolve()
        self.lock = threading.Lock()
        self._state_cache: dict[tuple[str, tuple[str, ...]], dict[str, Any]] = {}
        self._spawn()

    def _init_uci(self) -> None:
        with self.lock:
            self._ensure_alive_locked()

    def _send(self, cmd: str) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(cmd + "\n")
        self.proc.stdin.flush()

    def _readline(self) -> str:
        assert self.proc.stdout is not None
        line = self.proc.stdout.readline()
        if line == "":
            raise RuntimeError("UCI engine terminated unexpectedly")
        return line.rstrip("\r\n")

    def _wait_ready(self) -> None:
        self._send("isready")
        while True:
            if self._readline().strip() == "readyok":
                return

    def _init_uci(self) -> None:
        with self.lock:
            self._send("uci")
            while True:
                if self._readline().strip() == "uciok":
                    break
            self._wait_ready()

    def _set_position(self, fen: str | None, moves: list[str]) -> None:
        base = f"position fen {fen}" if fen else "position startpos"
        if moves:
            base += " moves " + " ".join(moves)
        self._send(base)

    def _query_state_locked(self) -> dict[str, Any]:
        self._send("legalmoves")
        fen = ""
        incheck = False
        draw = False
        moves: list[str] = []
        while True:
            line = self._readline()
            if line.startswith("legalmoves fen "):
                fen = line[len("legalmoves fen ") :]
            elif line.startswith("legalmoves incheck "):
                incheck = line.endswith("1")
            elif line.startswith("legalmoves draw "):
                draw = line.endswith("1")
            elif line.startswith("legalmoves moves"):
                rest = line[len("legalmoves moves") :].strip()
                moves = rest.split() if rest else []
                break

        turn = fen.split()[1] if len(fen.split()) >= 2 else "w"
        insufficient = has_insufficient_material(fen) if fen else False
        if not moves:
            status = "checkmate" if incheck else "stalemate"
        elif draw or insufficient:
            status = "draw"
        else:
            status = "playing"

        return {
            "fen": fen,
            "turn": turn,
            "incheck": incheck,
            "draw": draw or insufficient,
            "insufficientMaterial": insufficient,
            "legalMoves": moves,
            "status": status,
        }

    def _state_for_prefix_locked(self, base_fen: str | None, prefix: list[str]) -> dict[str, Any]:
        cache_key = (base_fen or "startpos", tuple(prefix))
        cached = self._state_cache.get(cache_key)
        if cached is not None:
            return cached
        self._set_position(base_fen, prefix)
        st = self._query_state_locked()
        if len(self._state_cache) > 2048:
            self._state_cache.clear()
        self._state_cache[cache_key] = st
        return st

    def _enrich_history_locked(
        self, base_fen: str | None, moves: list[str], final_state: dict[str, Any]
    ) -> dict[str, Any]:
        start_st = self._state_for_prefix_locked(base_fen, [])
        fen_history = [start_st["fen"]]
        san_moves: list[str] = []
        last_meta: dict[str, Any] = {}

        prev_st = start_st
        for idx in range(len(moves)):
            prefix = moves[: idx + 1]
            cur_st = final_state if idx == len(moves) - 1 else self._state_for_prefix_locked(base_fen, prefix)
            san, meta = uci_to_san(
                prev_st["fen"],
                prev_st["legalMoves"],
                moves[idx],
                cur_st["incheck"],
                cur_st["status"],
            )
            san_moves.append(san)
            fen_history.append(cur_st["fen"])
            last_meta = {"san": san, **meta}
            prev_st = cur_st

        enriched = dict(final_state)
        enriched["sanMoves"] = san_moves
        enriched["fenHistory"] = fen_history
        enriched["lastMoveMeta"] = last_meta
        return enriched

    def get_state(self, fen: str | None, moves: list[str]) -> dict[str, Any]:
        if fen:
            norm, err = normalize_and_validate_fen(fen)
            if err:
                raise ValueError(err)
            fen = norm
        with self.lock:
            self._ensure_alive_locked()
            self._set_position(fen, moves)
            st = self._query_state_locked()
            self._state_cache[(fen or "startpos", tuple(moves))] = st
            return self._enrich_history_locked(fen, moves, st)

    def new_game(self) -> dict[str, Any]:
        with self.lock:
            self._ensure_alive_locked()
            self._send("ucinewgame")
            self._wait_ready()
            self._state_cache.clear()
            self._send("position startpos")
            st = self._query_state_locked()
            self._state_cache[("startpos", ())] = st
            return self._enrich_history_locked(None, [], st)

    def engine_move(self, params: dict[str, Any]) -> dict[str, Any]:
        fen = params.get("fen") or None
        if fen:
            norm, err = normalize_and_validate_fen(fen)
            if err:
                raise ValueError(err)
            fen = norm
        moves = list(params.get("moves") or [])
        preview = bool(params.get("preview", False))
        human_style = bool(params.get("humanStyle", True))
        personality = str(params.get("personality", "Aggressive"))
        elo = int(params.get("elo", 2150))
        limit_strength = bool(params.get("limitStrength", True))
        opening_book = bool(params.get("openingBook", True))
        movetime = max(100, min(10000, int(params.get("movetime", 900))))
        multi_pv = max(1, min(8, int(params.get("multiPv", 1))))
        wtime = params.get("wtime")
        btime = params.get("btime")
        winc = int(params.get("winc", 0))
        binc = int(params.get("binc", 0))

        with self.lock:
            self._ensure_alive_locked()
            self._send(f"setoption name Human Style value {'true' if human_style else 'false'}")
            self._send(f"setoption name Human Personality value {personality}")
            self._send(f"setoption name Human Elo value {elo}")
            self._send(
                f"setoption name Human Limit Strength value {'true' if limit_strength else 'false'}"
            )
            self._send(
                f"setoption name Human Opening Book value {'true' if opening_book else 'false'}"
            )
            self._send("setoption name Human Debug value true")
            self._send("setoption name Human Test Mode value false")
            self._send("setoption name Human Variety value true")
            self._send(f"setoption name MultiPV value {1 if human_style else multi_pv}")
            self._wait_ready()

            self._set_position(fen, moves)
            pre_state = self._query_state_locked()
            if pre_state["status"] != "playing":
                return {"state": pre_state, "move": None}

            t_start = time.monotonic()
            if wtime is not None and btime is not None:
                wt = max(50, int(wtime))
                bt = max(50, int(btime))
                self._send(f"go wtime {wt} btime {bt} winc {max(0, winc)} binc {max(0, binc)}")
            else:
                self._send(f"go movetime {movetime}")

            bestmove: str | None = None
            ponder: str | None = None
            book_hit = False
            book_weight = 0
            depth = 0
            eval_cp: int | None = None
            eval_mate: int | None = None
            sf_scores: dict[str, int] = {}
            candidates: list[dict[str, Any]] = []
            pv_map: dict[int, dict[str, Any]] = {}
            sf_best: str | None = None
            score_loss = 0

            while True:
                line = self._readline()
                if line.startswith("info string HumanBook HIT "):
                    book_hit = True
                    m_w = re.search(r"weight=(\d+)", line)
                    if m_w:
                        book_weight = int(m_w.group(1))
                elif line.startswith("info string HumanFish "):
                    cand = parse_human_candidate(line)
                    if cand is not None:
                        candidates.append(cand)
                        continue
                    m_sf = re.match(
                        r"^info string HumanFish (\S+) StockfishScore (-?\d+)$", line
                    )
                    if m_sf:
                        sf_scores[m_sf.group(1)] = int(m_sf.group(2))
                        continue
                    m_sel = re.match(
                        r"^info string HumanFish StockfishBest (\S+) Selected (\S+) StockfishScoreLoss (-?\d+)$",
                        line,
                    )
                    if m_sel:
                        sf_best = m_sel.group(1)
                        score_loss = int(m_sel.group(3))
                elif line.startswith("info "):
                    m_d = re.search(r"\bdepth (\d+)\b", line)
                    cur_depth = int(m_d.group(1)) if m_d else depth
                    m_mpv = re.search(r"\bmultipv (\d+)\b", line)
                    cur_mpv = int(m_mpv.group(1)) if m_mpv else 1
                    m_cp = re.search(r"\bscore cp (-?\d+)\b", line)
                    m_mt = re.search(r"\bscore mate (-?\d+)\b", line)
                    m_pv = re.search(
                        r"\bpv ([a-h][1-8][a-h][1-8][qrbn]?(?:\s+[a-h][1-8][a-h][1-8][qrbn]?)*)",
                        line,
                    )
                    if m_d and cur_mpv == 1:
                        depth = cur_depth
                    if cur_mpv == 1:
                        if m_cp:
                            eval_cp = int(m_cp.group(1))
                            eval_mate = None
                        elif m_mt:
                            eval_mate = int(m_mt.group(1))
                            eval_cp = None
                    if m_pv and (m_cp or m_mt):
                        pv_moves = m_pv.group(1).split()
                        if pv_moves:
                            pv_map[cur_mpv] = {
                                "rank": cur_mpv,
                                "move": pv_moves[0],
                                "depth": cur_depth,
                                "scoreCp": int(m_cp.group(1)) if m_cp else None,
                                "scoreMate": int(m_mt.group(1)) if m_mt else None,
                                "pv": pv_moves[:6],
                            }
                elif line.startswith("bestmove "):
                    parts = line.split()
                    if len(parts) >= 2 and parts[1] != "(none)":
                        bestmove = parts[1]
                    if len(parts) >= 4 and parts[2] == "ponder":
                        ponder = parts[3]
                    break

            elapsed_ms = int(round((time.monotonic() - t_start) * 1000))
            for cand in candidates:
                cand["stockfishScore"] = sf_scores.get(cand["move"], 0)
                cand_next = self._state_for_prefix_locked(fen, moves + [cand["move"]])
                cand["san"], _ = uci_to_san(
                    pre_state["fen"],
                    pre_state["legalMoves"],
                    cand["move"],
                    cand_next["incheck"],
                    cand_next["status"],
                )

            pv_lines = self._format_pv_lines_locked(fen, moves, pre_state, pv_map)

            if preview:
                post_state = self._enrich_history_locked(fen, moves, pre_state)
                if bestmove:
                    next_st = self._state_for_prefix_locked(fen, moves + [bestmove])
                    preview_san, _ = uci_to_san(
                        pre_state["fen"],
                        pre_state["legalMoves"],
                        bestmove,
                        next_st["incheck"],
                        next_st["status"],
                    )
                else:
                    preview_san = None
            else:
                if bestmove:
                    moves.append(bestmove)
                self._set_position(fen, moves)
                raw_post = self._query_state_locked()
                self._state_cache[(fen or "startpos", tuple(moves))] = raw_post
                post_state = self._enrich_history_locked(fen, moves, raw_post)
                preview_san = post_state["sanMoves"][-1] if post_state["sanMoves"] else None

            return {
                "move": bestmove,
                "moveSan": preview_san,
                "ponder": ponder,
                "preview": preview,
                "bookHit": book_hit,
                "bookWeight": book_weight,
                "depth": depth,
                "evalCp": eval_cp,
                "evalMate": eval_mate,
                "stockfishBest": sf_best,
                "scoreLoss": score_loss,
                "elapsedMs": elapsed_ms,
                "candidates": candidates,
                "pvLines": pv_lines,
                "state": post_state,
            }

    def _format_pv_lines_locked(
        self,
        fen: str | None,
        moves: list[str],
        pre_state: dict[str, Any],
        pv_map: dict[int, dict[str, Any]],
    ) -> list[dict[str, Any]]:
        pv_lines: list[dict[str, Any]] = []
        for r_key in sorted(pv_map):
            entry = dict(pv_map[r_key])
            cur_st = pre_state
            prefix = list(moves)
            pv_san: list[str] = []
            for idx, mv in enumerate(entry.get("pv") or []):
                if mv not in cur_st["legalMoves"]:
                    pv_san.append(mv)
                    break
                prefix.append(mv)
                nxt = self._state_for_prefix_locked(fen, prefix)
                san, _ = uci_to_san(
                    cur_st["fen"],
                    cur_st["legalMoves"],
                    mv,
                    nxt["incheck"],
                    nxt["status"],
                )
                pv_san.append(san)
                cur_st = nxt
                if idx >= 7:
                    break
            entry["san"] = pv_san[0] if pv_san else entry.get("move", "")
            entry["pvSan"] = pv_san
            pv_lines.append(entry)
        return pv_lines

    def engine_lines(self, params: dict[str, Any]) -> dict[str, Any]:
        """Compute full-strength Pure Stockfish top MultiPV lines with SAN continuations."""
        fen = params.get("fen") or None
        if fen:
            norm, err = normalize_and_validate_fen(fen)
            if err:
                raise ValueError(err)
            fen = norm
        moves = list(params.get("moves") or [])
        multi_pv = max(1, min(8, int(params.get("multiPv", 5))))
        movetime = max(100, min(5000, int(params.get("movetime", 350))))

        with self.lock:
            self._ensure_alive_locked()
            self._send("setoption name Human Style value false")
            self._send("setoption name Human Limit Strength value false")
            self._send("setoption name Human Opening Book value false")
            self._send("setoption name Human Debug value false")
            self._send(f"setoption name MultiPV value {multi_pv}")
            self._wait_ready()

            self._set_position(fen, moves)
            pre_state = self._query_state_locked()
            if pre_state["status"] != "playing":
                return {
                    "depth": 0,
                    "evalCp": None,
                    "evalMate": None,
                    "elapsedMs": 0,
                    "pvLines": [],
                    "state": pre_state,
                }

            t_start = time.monotonic()
            self._send(f"go movetime {movetime}")
            depth = 0
            eval_cp: int | None = None
            eval_mate: int | None = None
            pv_map: dict[int, dict[str, Any]] = {}

            while True:
                line = self._readline()
                if line.startswith("info "):
                    m_d = re.search(r"\bdepth (\d+)\b", line)
                    cur_depth = int(m_d.group(1)) if m_d else depth
                    m_mpv = re.search(r"\bmultipv (\d+)\b", line)
                    cur_mpv = int(m_mpv.group(1)) if m_mpv else 1
                    m_cp = re.search(r"\bscore cp (-?\d+)\b", line)
                    m_mt = re.search(r"\bscore mate (-?\d+)\b", line)
                    m_pv = re.search(
                        r"\bpv ([a-h][1-8][a-h][1-8][qrbn]?(?:\s+[a-h][1-8][a-h][1-8][qrbn]?)*)",
                        line,
                    )
                    if m_d and cur_mpv == 1:
                        depth = cur_depth
                    if cur_mpv == 1:
                        if m_cp:
                            eval_cp = int(m_cp.group(1))
                            eval_mate = None
                        elif m_mt:
                            eval_mate = int(m_mt.group(1))
                            eval_cp = None
                    if m_pv and (m_cp or m_mt):
                        pv_moves = m_pv.group(1).split()
                        if pv_moves:
                            pv_map[cur_mpv] = {
                                "rank": cur_mpv,
                                "move": pv_moves[0],
                                "depth": cur_depth,
                                "scoreCp": int(m_cp.group(1)) if m_cp else None,
                                "scoreMate": int(m_mt.group(1)) if m_mt else None,
                                "pv": pv_moves[:6],
                            }
                elif line.startswith("bestmove "):
                    break

            elapsed_ms = int(round((time.monotonic() - t_start) * 1000))
            pv_lines = self._format_pv_lines_locked(fen, moves, pre_state, pv_map)
            return {
                "depth": depth,
                "evalCp": eval_cp,
                "evalMate": eval_mate,
                "elapsedMs": elapsed_ms,
                "pvLines": pv_lines,
                "state": self._enrich_history_locked(fen, moves, pre_state),
            }

    def _run_search_locked(
        self,
        fen: str | None,
        moves: list[str],
        depth: int,
        multi_pv: int,
    ) -> tuple[int, int | None, int | None, dict[int, dict[str, Any]]]:
        """Run Stockfish search to fixed depth and return (depth, eval_cp, eval_mate, pv_map)."""
        self._set_position(fen, moves)
        self._send(f"go depth {depth}")
        reached = 0
        eval_cp: int | None = None
        eval_mate: int | None = None
        pv_map: dict[int, dict[str, Any]] = {}

        while True:
            line = self._readline()
            if line.startswith("info "):
                m_d = re.search(r"\bdepth (\d+)\b", line)
                cur_depth = int(m_d.group(1)) if m_d else reached
                m_mpv = re.search(r"\bmultipv (\d+)\b", line)
                cur_mpv = int(m_mpv.group(1)) if m_mpv else 1
                m_cp = re.search(r"\bscore cp (-?\d+)\b", line)
                m_mt = re.search(r"\bscore mate (-?\d+)\b", line)
                m_pv = re.search(
                    r"\bpv ([a-h][1-8][a-h][1-8][qrbn]?(?:\s+[a-h][1-8][a-h][1-8][qrbn]?)*)",
                    line,
                )
                if m_d and cur_mpv == 1:
                    reached = cur_depth
                if cur_mpv == 1:
                    if m_cp:
                        eval_cp = int(m_cp.group(1))
                        eval_mate = None
                    elif m_mt:
                        eval_mate = int(m_mt.group(1))
                        eval_cp = None
                if m_pv and (m_cp or m_mt):
                    pv_moves = m_pv.group(1).split()
                    if pv_moves:
                        pv_map[cur_mpv] = {
                            "rank": cur_mpv,
                            "move": pv_moves[0],
                            "depth": cur_depth,
                            "scoreCp": int(m_cp.group(1)) if m_cp else None,
                            "scoreMate": int(m_mt.group(1)) if m_mt else None,
                            "pv": pv_moves[:6],
                        }
            elif line.startswith("bestmove "):
                break

        return reached, eval_cp, eval_mate, pv_map

    def review_pgn(self, params: dict[str, Any]) -> dict[str, Any]:
        """Analyze an entire PGN game offline with Stockfish and build a full report card."""
        pgn_text = str(params.get("pgn") or "")
        depth = max(6, min(18, int(params.get("depth", 12))))
        multi_pv = max(2, min(5, int(params.get("multiPv", 3))))

        headers, san_tokens, clocks = parse_pgn_text(pgn_text)
        start_fen: str | None = headers.get("FEN") or None
        if start_fen:
            norm_fen, err = normalize_and_validate_fen(start_fen)
            if err:
                raise ValueError(f"Invalid starting FEN in PGN: {err}")
            start_fen = norm_fen

        book_path = ROOT_DIR / "books" / "humanfish.bin"
        has_polyglot = bool(_pychess and _pychess_polyglot and book_path.is_file())

        t_start = time.monotonic()
        with self.lock:
            self._ensure_alive_locked()
            self._send("setoption name Human Style value false")
            self._send("setoption name Human Limit Strength value false")
            self._send("setoption name Human Opening Book value false")
            self._send("setoption name Human Debug value false")
            self._send(f"setoption name MultiPV value {multi_pv}")
            self._wait_ready()

            # 1) Resolve SAN tokens cleanly to UCI moves and pre/post FEN states
            uci_moves: list[str] = []
            norm_sans: list[str] = []
            states: list[dict[str, Any]] = [self._state_for_prefix_locked(start_fen, [])]
            book_flags: list[bool] = []
            poly_reader = _pychess_polyglot.open_reader(str(book_path)) if has_polyglot else None

            try:
                for idx, raw_tok in enumerate(san_tokens):
                    cur_st = states[-1]
                    tok = raw_tok.replace("0-0-0", "O-O-O").replace("0-0", "O-O")
                    tok_base = tok.rstrip("+#")

                    matched_uci: str | None = None
                    for legal in cur_st["legalMoves"]:
                        b_san = base_san_for_uci(cur_st["fen"], cur_st["legalMoves"], legal)
                        if b_san == tok_base or legal == tok:
                            matched_uci = legal
                            break
                    if matched_uci is None:
                        raise ValueError(
                            f"Illegal or unrecognized move '{raw_tok}' at ply {idx + 1}."
                        )

                    # Check opening book membership before pushing move
                    in_book = False
                    if poly_reader is not None and idx < 16 and start_fen is None:
                        try:
                            pb = _pychess.Board(cur_st["fen"])
                            for entry in poly_reader.find_all(pb):
                                if entry.move.uci() == matched_uci:
                                    in_book = True
                                    break
                        except Exception:
                            in_book = False
                    elif start_fen is None and idx < 6:
                        in_book = True

                    next_prefix = uci_moves + [matched_uci]
                    nxt_st = self._state_for_prefix_locked(start_fen, next_prefix)
                    canon_san, _ = uci_to_san(
                        cur_st["fen"],
                        cur_st["legalMoves"],
                        matched_uci,
                        nxt_st["incheck"],
                        nxt_st["status"],
                    )
                    uci_moves.append(matched_uci)
                    norm_sans.append(canon_san)
                    states.append(nxt_st)
                    book_flags.append(in_book)
            finally:
                if poly_reader is not None:
                    poly_reader.close()

            # 2) Single-pass Stockfish evaluation across all plies 0..N
            pos_evals: list[dict[str, Any]] = []
            for p_idx in range(len(uci_moves) + 1):
                st = states[p_idx]
                if st["status"] != "playing":
                    # Terminal position score from current turn's perspective
                    mate_val = 0 if st["status"] == "checkmate" else None
                    w_pct = 50.0
                    if st["status"] == "checkmate":
                        w_pct = 0.0 if st["turn"] == "w" else 100.0
                    pos_evals.append(
                        {
                            "depth": depth,
                            "evalCp": None if st["status"] == "checkmate" else 0,
                            "evalMate": mate_val,
                            "whiteWinPct": w_pct,
                            "pvLines": [],
                        }
                    )
                    continue

                prefix = uci_moves[:p_idx]
                reached, ev_cp, ev_mt, pv_map = self._run_search_locked(
                    start_fen, prefix, depth, multi_pv
                )
                pv_lines = self._format_pv_lines_locked(start_fen, prefix, st, pv_map)
                pos_evals.append(
                    {
                        "depth": reached,
                        "evalCp": ev_cp,
                        "evalMate": ev_mt,
                        "whiteWinPct": win_pct_white(ev_cp, ev_mt, st["turn"]),
                        "pvLines": pv_lines,
                    }
                )

        # 3) Grade every move and aggregate White & Black report cards
        cls_keys = [
            "brilliant",
            "great",
            "best",
            "excellent",
            "good",
            "book",
            "inaccuracy",
            "mistake",
            "blunder",
        ]
        side_stats: dict[str, dict[str, Any]] = {
            side: {
                "counts": {k: 0 for k in cls_keys},
                "accs": [],
                "cpLosses": [],
                "winDrops": [],
                "phases": {"opening": [], "middlegame": [], "endgame": []},
            }
            for side in ("w", "b")
        }

        analyzed_moves: list[dict[str, Any]] = []
        eval_history: list[int] = []
        for pe in pos_evals:
            if pe["evalMate"] is not None:
                st_turn = states[len(eval_history)]["turn"]
                m_val = pe["evalMate"] * (1 if st_turn == "w" else -1)
                eval_history.append(600 if m_val > 0 else (-600 if m_val < 0 else (600 if st_turn == "b" else -600)))
            else:
                st_turn = states[len(eval_history)]["turn"]
                w_cp = (pe["evalCp"] or 0) * (1 if st_turn == "w" else -1)
                eval_history.append(max(-600, min(600, w_cp)))

        in_opening_theory = True
        for idx, uci in enumerate(uci_moves):
            pre_st = states[idx]
            post_st = states[idx + 1]
            turn = pre_st["turn"]
            pre_ev = pos_evals[idx]
            post_ev = pos_evals[idx + 1]

            w_before = pre_ev["whiteWinPct"]
            w_after = post_ev["whiteWinPct"]
            mover_win_before = w_before if turn == "w" else (100.0 - w_before)
            mover_win_after = w_after if turn == "w" else (100.0 - w_after)
            win_drop = max(0.0, mover_win_before - mover_win_after)

            # Centipawn loss from mover's POV (capped at 500cp per move for ACPL stability)
            def pov_cp(ev: dict[str, Any], side: str, st_obj: dict[str, Any]) -> int:
                if ev["evalMate"] is not None:
                    w_m = ev["evalMate"] * (1 if st_obj["turn"] == "w" else -1)
                    if ev["evalMate"] == 0 and st_obj["status"] == "checkmate":
                        w_m = -1 if st_obj["turn"] == "w" else 1
                    cp_v = 1000 if w_m > 0 else -1000
                else:
                    cp_v = (ev["evalCp"] or 0) * (1 if st_obj["turn"] == "w" else -1)
                return cp_v if side == "w" else -cp_v

            before_cp = pov_cp(pre_ev, turn, pre_st)
            after_cp = pov_cp(post_ev, turn, post_st)
            cp_loss = min(500, max(0, before_cp - after_cp))

            pv_lines = pre_ev["pvLines"]
            best_mv = pv_lines[0]["move"] if pv_lines else uci
            best_san = pv_lines[0]["san"] if pv_lines else norm_sans[idx]

            second_win = mover_win_before
            if len(pv_lines) >= 2:
                s2_w = win_pct_white(pv_lines[1].get("scoreCp"), pv_lines[1].get("scoreMate"), turn)
                second_win = s2_w if turn == "w" else (100.0 - s2_w)

            # Phase detection
            mat_before_w, tot_mat = material_white_pov(pre_st["fen"])
            mat_after_w, _ = material_white_pov(post_st["fen"])
            mat_before = mat_before_w if turn == "w" else -mat_before_w
            mat_after = mat_after_w if turn == "w" else -mat_after_w
            if tot_mat <= 2600:
                phase = "endgame"
            elif idx < 16:
                phase = "opening"
            else:
                phase = "middlegame"

            # Classification logic
            if not book_flags[idx] or win_drop > 3.0:
                in_opening_theory = False
            is_book = in_opening_theory and book_flags[idx]

            # Sound sacrifice check for Brilliant (!!): either played move already drops material cleanly
            # or best PV continuation involves a real material sacrifice that keeps strong/winning eval
            is_sac = False
            if (
                not is_book
                and (uci == best_mv or win_drop <= 2.2)
                and mover_win_before < 88.0
                and mover_win_after >= 45.0
                and (mover_win_before - second_win) >= 3.5
            ):
                if mat_after <= mat_before - 100:
                    is_sac = True
                elif pv_lines and len(pv_lines[0].get("pv") or []) >= 2:
                    # Also detect leaving a non-pawn piece offered cleanly on the destination square
                    board_post = parse_board_map(post_st["fen"])
                    dest_piece = board_post.get(uci[2:4], "").upper()
                    if dest_piece in ("N", "B", "R", "Q"):
                        # Check if opponent's top reply captures it cleanly
                        reply = pv_lines[0]["pv"][1]
                        if len(reply) >= 4 and reply[2:4] == uci[2:4] and mat_after <= mat_before + 100:
                            is_sac = True

            if is_book:
                cls_name = "book"
            elif is_sac:
                cls_name = "brilliant"
            elif win_drop <= 1.5 and (mover_win_before - second_win) >= 12.0 and mover_win_after >= 35.0:
                cls_name = "great"
            elif uci == best_mv or win_drop <= 0.6:
                cls_name = "best"
            elif win_drop <= 2.5:
                cls_name = "excellent"
            elif win_drop <= 5.5:
                cls_name = "good"
            elif win_drop <= 10.5:
                cls_name = "inaccuracy"
            elif win_drop <= 21.0:
                cls_name = "mistake"
            else:
                cls_name = "blunder"

            acc = 100.0 if cls_name in ("book", "brilliant", "great", "best") else move_accuracy_from_drop(win_drop)

            bucket = side_stats[turn]
            bucket["counts"][cls_name] += 1
            bucket["accs"].append(acc)
            bucket["cpLosses"].append(cp_loss)
            bucket["winDrops"].append(win_drop)
            bucket["phases"][phase].append(acc)

            coach_info = build_gotham_coach_commentary(
                ply_idx=idx,
                move_num=(idx // 2) + 1,
                turn=turn,
                uci=uci,
                san=norm_sans[idx],
                fen_before=pre_st["fen"],
                fen_after=post_st["fen"],
                best_mv=best_mv,
                best_san=best_san,
                pv_lines=pv_lines,
                post_pv_lines=post_ev.get("pvLines") or [],
                cls_name=cls_name,
                phase=phase,
                win_drop=win_drop,
                eval_after_mate=post_ev["evalMate"],
                status_after=post_st["status"],
                incheck_after=post_st["incheck"],
            )

            analyzed_moves.append(
                {
                    "ply": idx + 1,
                    "moveNumber": (idx // 2) + 1,
                    "turn": turn,
                    "uci": uci,
                    "san": norm_sans[idx],
                    "fenBefore": pre_st["fen"],
                    "fenAfter": post_st["fen"],
                    "whiteWinBefore": round(w_before, 1),
                    "whiteWinAfter": round(w_after, 1),
                    "evalBeforeCp": pre_ev["evalCp"],
                    "evalBeforeMate": pre_ev["evalMate"],
                    "evalAfterCp": post_ev["evalCp"],
                    "evalAfterMate": post_ev["evalMate"],
                    "turnBefore": pre_st["turn"],
                    "turnAfter": post_st["turn"],
                    "winDrop": round(win_drop, 1),
                    "cpLoss": cp_loss,
                    "accuracy": round(acc, 1),
                    "classification": cls_name,
                    "bestMove": best_mv,
                    "bestSan": best_san,
                    "topLines": pv_lines,
                    "phase": phase,
                    "statusAfter": post_st["status"],
                    "incheckAfter": post_st["incheck"],
                    "clk": clocks[idx] if idx < len(clocks) else None,
                    "coach": coach_info,
                }
            )

        def parse_elo_header(val: str) -> int | None:
            try:
                v = int(str(val or "").strip())
                return v if 200 <= v <= 3500 else None
            except ValueError:
                return None

        white_hdr_elo = parse_elo_header(headers.get("WhiteElo", ""))
        black_hdr_elo = parse_elo_header(headers.get("BlackElo", ""))

        def estimate_played_elo(
            overall_acc: float,
            acpl: float,
            n_moves: int,
            opp_elo: int | None,
        ) -> int:
            # Empirical accuracy/ACPL -> Elo curve calibrated against Chess.com 600..2600 play
            global_est = (
                350.0
                + 2450.0 * ((max(0.0, min(100.0, overall_acc)) / 100.0) ** 3.2)
                - min(350.0, acpl * 1.4)
            )
            if opp_elo is not None and n_moves >= 5:
                rel_est = opp_elo + (overall_acc - 75.0) * 18.0
                raw_est = 0.55 * global_est + 0.45 * rel_est
            else:
                raw_est = global_est
            if n_moves < 4:
                raw_est = min(1900.0, raw_est)
            clamped = max(300.0, min(3100.0, raw_est))
            return int(round(clamped / 25.0) * 25)

        def summarize_side(st_data: dict[str, Any], opp_elo: int | None) -> dict[str, Any]:
            accs = st_data["accs"]
            if not accs:
                return {
                    "accuracy": 0.0,
                    "acpl": 0.0,
                    "estimatedElo": 400,
                    "counts": st_data["counts"],
                    "phases": {"opening": None, "middlegame": None, "endgame": None},
                }
            mean_acc = sum(accs) / len(accs)
            rms_drop = math.sqrt(sum(d * d for d in st_data["winDrops"]) / len(accs))
            vol_acc = max(0.0, min(100.0, 103.1668 * math.exp(-0.04354 * rms_drop) - 3.1669))
            overall_acc = 0.65 * mean_acc + 0.35 * vol_acc
            acpl = sum(st_data["cpLosses"]) / len(accs)
            phases_out: dict[str, float | None] = {}
            for ph, vals in st_data["phases"].items():
                phases_out[ph] = round(sum(vals) / len(vals), 1) if vals else None
            return {
                "accuracy": round(overall_acc, 1),
                "acpl": round(acpl, 1),
                "estimatedElo": estimate_played_elo(overall_acc, acpl, len(accs), opp_elo),
                "counts": st_data["counts"],
                "phases": phases_out,
            }

        white_summary = summarize_side(side_stats["w"], black_hdr_elo)
        black_summary = summarize_side(side_stats["b"], white_hdr_elo)
        coach_summary = _build_game_coach_summary(white_summary, black_summary, analyzed_moves, headers)

        elapsed_ms = int(round((time.monotonic() - t_start) * 1000))
        return {
            "elapsedMs": elapsed_ms,
            "depth": depth,
            "headers": {
                "white": headers.get("White", "White"),
                "black": headers.get("Black", "Black"),
                "whiteElo": headers.get("WhiteElo", ""),
                "blackElo": headers.get("BlackElo", ""),
                "result": headers.get("Result", "*"),
                "event": headers.get("Event", "PGN Game Review"),
                "date": headers.get("Date", ""),
                "opening": headers.get("Opening", ""),
                "eco": headers.get("ECO", ""),
                "timeControl": headers.get("TimeControl", ""),
            },
            "startFen": states[0]["fen"],
            "fenHistory": [s["fen"] for s in states],
            "statusHistory": [s["status"] for s in states],
            "incheckHistory": [s["incheck"] for s in states],
            "evalHistory": eval_history,
            "uciMoves": uci_moves,
            "sanMoves": norm_sans,
            "moves": analyzed_moves,
            "reportCard": {
                "white": white_summary,
                "black": black_summary,
                "coachSummary": coach_summary,
            },
        }

    def close(self) -> None:
        with self.lock:
            if self.proc.poll() is None:
                try:
                    self._send("quit")
                    self.proc.wait(timeout=3)
                except Exception:
                    self.proc.kill()


_TTS_CACHE: dict[str, tuple[bytes, str]] = {}
_TTS_CACHE_LOCK = threading.Lock()
_ESPEAK_LOCK = threading.Lock()
_ESPEAK_STATE: dict[str, Any] = {"initialized": False, "lib": None, "sr": 22050, "chunks": []}


def _espeak_wav_bytes(text: str) -> bytes:
    """Synthesize offline PCM WAV audio cleanly using libespeak-ng.so.1."""
    with _ESPEAK_LOCK:
        if not _ESPEAK_STATE["initialized"]:
            lib_path = Path("/lib/x86_64-linux-gnu/libespeak-ng.so.1")
            if not lib_path.exists():
                raise RuntimeError("libespeak-ng.so.1 not available")
            lib = ctypes.CDLL(str(lib_path))
            cb_type = ctypes.CFUNCTYPE(
                ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p
            )

            @cb_type
            def synth_cb(wav_ptr, numsamples, _events):
                if wav_ptr and numsamples > 0:
                    _ESPEAK_STATE["chunks"].append(ctypes.string_at(wav_ptr, numsamples * 2))
                return 0

            lib.espeak_Initialize.restype = ctypes.c_int
            sr = lib.espeak_Initialize(2, 0, None, 0)
            if sr <= 0:
                raise RuntimeError("Failed to initialize libespeak-ng")
            lib.espeak_SetSynthCallback(synth_cb)
            lib.espeak_SetVoiceByName(b"en-us")
            lib.espeak_SetParameter(1, 178, 0)  # rate
            _ESPEAK_STATE["cb_ref"] = synth_cb
            _ESPEAK_STATE["lib"] = lib
            _ESPEAK_STATE["sr"] = sr
            _ESPEAK_STATE["initialized"] = True

        lib = _ESPEAK_STATE["lib"]
        _ESPEAK_STATE["chunks"] = []
        raw_bytes = text.encode("utf-8", errors="ignore")
        lib.espeak_Synth(raw_bytes, len(raw_bytes) + 1, 0, 1, 0, 1, None, None)
        lib.espeak_Synchronize()
        pcm = b"".join(_ESPEAK_STATE["chunks"])

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(_ESPEAK_STATE["sr"]))
        wf.writeframes(pcm)
    return buf.getvalue()


async def _edge_tts_mp3_async(text: str) -> bytes:
    comm = _edge_tts.Communicate(text, voice="en-US-AndrewNeural", rate="+8%")
    chunks: list[bytes] = []
    async for msg in comm.stream():
        if msg.get("type") == "audio" and msg.get("data"):
            chunks.append(msg["data"])
    if not chunks:
        raise RuntimeError("Empty edge-tts stream")
    return b"".join(chunks)


def synthesize_coach_audio(text: str) -> tuple[bytes, str]:
    """Return (audio_bytes, mime_type) using natural Edge TTS or offline espeak-ng fallback."""
    clean = re.sub(r"\s+", " ", (text or "").strip())[:600]
    if not clean:
        raise ValueError("Missing text for TTS")

    with _TTS_CACHE_LOCK:
        cached = _TTS_CACHE.get(clean)
        if cached is not None:
            return cached

    result: tuple[bytes, str] | None = None
    if _edge_tts is not None:
        try:
            mp3_data = asyncio.run(asyncio.wait_for(_edge_tts_mp3_async(clean), timeout=5.0))
            if mp3_data:
                result = (mp3_data, "audio/mpeg")
        except Exception:
            result = None

    if result is None:
        wav_data = _espeak_wav_bytes(clean)
        result = (wav_data, "audio/wav")

    with _TTS_CACHE_LOCK:
        if len(_TTS_CACHE) >= 120:
            _TTS_CACHE.pop(next(iter(_TTS_CACHE)))
        _TTS_CACHE[clean] = result
    return result


def make_handler(engine: UCIEngineSession) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _write_bytes(self, data: bytes) -> bool:
            try:
                self.wfile.write(data)
                return True
            except (BrokenPipeError, ConnectionResetError):
                return False

        def _send_json(self, payload: dict[str, Any], code: int = 200) -> None:
            data = json.dumps(payload).encode("utf-8")
            try:
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self._write_bytes(data)
            except (BrokenPipeError, ConnectionResetError):
                return

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            parsed = urllib.parse.urlsplit(self.path)
            rel = parsed.path
            if rel == "/api/tts":
                qs = urllib.parse.parse_qs(parsed.query)
                text = (qs.get("text") or [""])[0]
                try:
                    audio_bytes, mime = synthesize_coach_audio(text)
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", mime)
                    self.send_header("Content-Length", str(len(audio_bytes)))
                    self.send_header("Cache-Control", "max-age=3600")
                    self.end_headers()
                    self._write_bytes(audio_bytes)
                except (BrokenPipeError, ConnectionResetError):
                    return
                except ValueError as exc:
                    self._send_json({"error": str(exc)}, code=400)
                except Exception as exc:
                    self._send_json({"error": str(exc)}, code=500)
                return
            if rel == "/":
                rel = "/index.html"
            target = (STATIC_DIR / rel.lstrip("/")).resolve()
            if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
                try:
                    self.send_error(HTTPStatus.NOT_FOUND)
                except (BrokenPipeError, ConnectionResetError):
                    pass
                return
            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            try:
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", mime or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self._write_bytes(data)
            except (BrokenPipeError, ConnectionResetError):
                return

        def do_POST(self) -> None:
            try:
                body = self._read_json()
                if self.path == "/api/new_game":
                    self._send_json(engine.new_game())
                elif self.path == "/api/state":
                    self._send_json(
                        engine.get_state(body.get("fen") or None, list(body.get("moves") or []))
                    )
                elif self.path == "/api/engine_move":
                    self._send_json(engine.engine_move(body))
                elif self.path == "/api/engine_lines":
                    self._send_json(engine.engine_lines(body))
                elif self.path == "/api/review_pgn":
                    self._send_json(engine.review_pgn(body))
                elif self.path == "/api/fetch_chesscom_games":
                    self._send_json(
                        fetch_chesscom_games(
                            str(body.get("username") or ""),
                            int(body.get("limit", 15)),
                        )
                    )
                else:
                    self._send_json({"error": "Not found"}, code=404)
            except (BrokenPipeError, ConnectionResetError):
                return
            except ValueError as exc:
                self._send_json({"error": str(exc)}, code=400)
            except Exception as exc:
                self._send_json({"error": str(exc)}, code=500)

    return Handler


class QuietThreadingHTTPServer(ThreadingHTTPServer):
    def handle_error(self, request: Any, client_address: Any) -> None:
        _, exc, _ = sys.exc_info()
        if isinstance(exc, (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


def main() -> int:
    parser = argparse.ArgumentParser(description="HumanFish Playable Web GUI")
    parser.add_argument("--engine", type=Path, default=DEFAULT_ENGINE)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    if not args.engine.exists():
        print(f"Engine binary not found: {args.engine}", file=sys.stderr)
        return 1

    session = UCIEngineSession(args.engine)
    server = QuietThreadingHTTPServer((args.host, args.port), make_handler(session))
    url = f"http://{args.host}:{args.port}/"
    print(f"HumanFish GUI running at {url}")
    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
