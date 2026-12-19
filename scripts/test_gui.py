#!/usr/bin/env python3
"""Automated end-to-end test suite for the HumanFish Web GUI and HTTP/UCI backend."""

import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(ROOT, "gui", "static")


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def http_get(url: str) -> tuple[int, str, str]:
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, resp.headers.get("Content-Type", ""), resp.read().decode("utf-8")


def http_post(url: str, payload: dict) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def wait_for_server(base_url: str, proc: subprocess.Popen, timeout_s: float = 12.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if proc.poll() is not None:
            out, err = proc.communicate()
            raise RuntimeError(f"GUI server exited early ({proc.returncode}): {out} {err}")
        try:
            code, _, _ = http_get(base_url + "/")
            if code == 200:
                return
        except Exception:
            time.sleep(0.15)
    raise TimeoutError("Timed out waiting for HumanFish GUI server to start")


def check_static_contract(base_url: str) -> None:
    code, ctype, html = http_get(base_url + "/")
    assert code == 200 and "text/html" in ctype, f"Unexpected /: {code} {ctype}"
    for html_tok in (
        "HumanFish",
        "evalBarWhite",
        "copyPgnBtn",
        "modeFreeBtn",
        "freeBoardDock",
        "evalGraphSvg",
        "openingBadge",
        "evalPctBadge",
        "sfArrowHead",
        "freeBankTop",
        "freeBankBottom",
        "freeTurnWhite",
        "freeTurnBlack",
        "freeCalculateBtn",
        "arrowSourceSelect",
        "arrowCountSelect",
        "Selected Personality",
        "rank1ArrowHead",
        "rank5ArrowHead",
        "engineLinesCard",
        "engineLinesTable",
        "engineLinesBody",
        "modeReviewBtn",
        "reviewPanel",
        "reviewReportCard",
        "chesscomUserInput",
        "chesscomFetchBtn",
        "pgnReviewInput",
        "analyzePgnBtn",
        "reviewClassTableBody",
        "reviewBestHead",
        "engineControlsCard",
        "decisionCard",
        "movesPgnCard",
        "reviewGraphSvg",
        "reviewMoveList",
        "reviewCalloutEmblem",
        "reviewWhiteGameElo",
        "reviewBlackGameElo",
        "reviewPhaseTable",
        "reviewPhaseTableBody",
        "reviewSubTabs",
        "reviewTabReportBtn",
        "reviewTabAnalysisBtn",
        "reviewReportTabPane",
        "reviewAnalysisTabPane",
        "startCoachReviewBtn",
        "coachCard",
        "coachHeadline",
        "coachBody",
        "coachShowLineBtn",
        "coachVoiceToggleBtn",
        "reviewTimelineCard",
        "assets/gothamchess.jpg",
    ):
        assert html_tok in html, f"Missing HTML element {html_tok}"

    # Verify GothamChess cartoon avatar image and TTS audio endpoint are served cleanly
    req_img = urllib.request.Request(base_url + "/assets/gothamchess.jpg", method="GET")
    with urllib.request.urlopen(req_img, timeout=10) as resp_img:
        assert resp_img.status == 200 and "image/jpeg" in resp_img.headers.get("Content-Type", "")
        assert len(resp_img.read()) > 1000

    req_tts = urllib.request.Request(
        base_url + "/api/tts?text=And%20he%20sacrifices%20the%20rook", method="GET"
    )
    with urllib.request.urlopen(req_tts, timeout=10) as resp_tts:
        ctype_tts = resp_tts.headers.get("Content-Type", "")
        audio_bytes = resp_tts.read()
        assert resp_tts.status == 200 and ("audio/wav" in ctype_tts or "audio/mpeg" in ctype_tts), ctype_tts
        assert len(audio_bytes) > 2000, len(audio_bytes)

    # Ensure freeBoardDock lives inside the right side-column, not below board-column
    assert html.index('class="side-column"') < html.index('id="freeBoardDock"'), html

    code_css, ctype_css, css = http_get(base_url + "/style.css")
    assert code_css == 200 and "text/css" in ctype_css, f"Unexpected /style.css: {code_css}"
    for cls in (
        ".eval-bar-white",
        ".theme-wood",
        ".theme-green",
        ".clock-box",
        ".bonus-bar-fill",
        ".free-dock",
        ".free-bank",
        ".bank-piece",
        ".calc-btn",
        ".rank-pill",
        ".pv-table",
        ".pv-eval",
        ".pv-cont",
        ".eval-graph-svg",
        ".opening-badge",
        ".review-acc-grid",
        ".review-class-table",
        ".sq-grade-badge",
        ".move-grade-tag",
        ".piece.sliding",
        ".sq-brilliant-fx",
        ".brilliant-spark",
        ".acc-meter-fill",
        ".review-elo-row",
        ".review-phase-table",
        ".phase-acc-pill",
        ".king-fallen",
        ".sq-checkmated-fx",
        ".sq-mate-badge",
        ".sq-capture-fx",
        ".sq-sac-fx",
        ".review-subtabs",
        ".coach-card",
        ".coach-avatar-wrap.speaking",
        ".coach-bubble",
    ):
        assert cls in css, f"Missing CSS selector {cls}"

    code_js, ctype_js, js = http_get(base_url + "/app.js")
    assert code_js == 200 and "javascript" in ctype_js, f"Unexpected /app.js: {code_js}"

    # Verify every DOM ID referenced by getElementById(...) in app.js exists in index.html
    html_ids = set(re.findall(r'id="([^"]+)"', html))
    js_ids = set(re.findall(r'document\.getElementById\("([^"]+)"\)', js))
    missing = sorted(js_ids - html_ids)
    assert not missing, f"app.js references missing HTML IDs: {missing}"

    # Verify JS syntax with node if available
    app_js_path = os.path.join(STATIC_DIR, "app.js")
    res = subprocess.run(["node", "--check", app_js_path], capture_output=True, text=True)
    assert res.returncode == 0, f"node --check failed: {res.stderr}"
    print("[PASS] Static assets, CSS classes, DOM ID contract, and JS syntax")


def check_new_game_and_state(base_url: str) -> None:
    code, st = http_post(base_url + "/api/new_game", {})
    assert code == 200, f"/api/new_game returned {code}: {st}"
    assert st["turn"] == "w"
    assert st["status"] == "playing"
    assert len(st["legalMoves"]) == 20
    assert st["sanMoves"] == []
    assert len(st["fenHistory"]) == 1
    assert st["lastMoveMeta"] == {}

    # Test castling (O-O), capture (not yet), and fenHistory length
    moves = ["e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "g8f6", "e1g1"]
    code, st = http_post(base_url + "/api/state", {"moves": moves})
    assert code == 200, st
    assert st["sanMoves"] == ["e4", "e5", "Nf3", "Nc6", "Bc4", "Nf6", "O-O"], st["sanMoves"]
    assert len(st["fenHistory"]) == len(moves) + 1
    assert st["lastMoveMeta"]["isCastle"] is True
    assert st["lastMoveMeta"]["san"] == "O-O"

    # Test knight file disambiguation (Nbd2) — d2 is open (white pawn is on d4)
    code, st = http_post(
        base_url + "/api/state",
        {
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/5N2/PPP1PPPP/RNBQKB1R w KQkq - 0 1",
            "moves": ["b1d2"],
        },
    )
    assert code == 200 and st["sanMoves"] == ["Nbd2"], st

    # Test pawn capture & promotion with check
    code, st = http_post(
        base_url + "/api/state",
        {
            "fen": "3qk3/4P3/8/8/8/8/8/4K3 w - - 0 1",
            "moves": ["e7d8q"],
        },
    )
    assert code == 200, st
    assert st["sanMoves"] == ["exd8=Q+"], st["sanMoves"]
    meta = st["lastMoveMeta"]
    assert meta["isCapture"] and meta["isPromotion"] and meta["isCheck"], meta

    # Test Scholar's mate checkmate symbol '#'
    mate_moves = ["e2e4", "e7e5", "d1h5", "b8c6", "f1c4", "g8f6", "h5f7"]
    code, st = http_post(base_url + "/api/state", {"moves": mate_moves})
    assert code == 200 and st["status"] == "checkmate", st
    assert st["sanMoves"][-1] == "Qxf7#", st["sanMoves"]

    # Test invalid FEN rejection returns 400
    code, err = http_post(base_url + "/api/state", {"fen": "invalid-fen", "moves": []})
    assert code == 400 and "error" in err, (code, err)

    # Test short 4-field FEN normalization
    code, st = http_post(base_url + "/api/state", {"fen": "4k3/8/8/8/8/8/4P3/4K3 w - -", "moves": []})
    assert code == 200 and st["fen"].endswith("0 1"), st

    # Test Free Board safety: opponent king in check on wrong side-to-move returns clean 400 (no UCI crash)
    code, err = http_post(base_url + "/api/state", {"fen": "4k3/8/8/8/8/8/4Q3/4K3 w - - 0 1", "moves": []})
    assert code == 400 and "switch side" in err["error"].lower(), (code, err)

    # Test Free Board stale castling sanitization (White king displaced to f1 keeps black castling only)
    code, st = http_post(
        base_url + "/api/state",
        {"fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQ1KNR w KQkq - 0 1", "moves": []},
    )
    assert code == 200 and "kq" in st["fen"] and "K" not in st["fen"].split()[2], st

    # Verify engine responds normally from an asymmetric Free Board position (White moved twice)
    code, res = http_post(
        base_url + "/api/engine_move",
        {
            "fen": "rnbqkbnr/pppppppp/8/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 1",
            "moves": [],
            "preview": True,
            "humanStyle": True,
            "personality": "Aggressive",
            "elo": 2150,
            "limitStrength": True,
            "openingBook": False,
            "movetime": 300,
        },
    )
    assert code == 200 and res["move"] and res["state"]["turn"] == "b", res
    print("[PASS] /api/new_game, /api/state SAN/castling/promotion/checkmate/validation")


def check_engine_endpoints(base_url: str) -> None:
    # Preview move does not mutate sanMoves and returns candidate telemetry with SAN
    code, res = http_post(
        base_url + "/api/engine_move",
        {
            "moves": ["e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "f8c5"],
            "preview": True,
            "humanStyle": True,
            "personality": "Aggressive",
            "elo": 2150,
            "limitStrength": True,
            "openingBook": False,
            "movetime": 300,
        },
    )
    assert code == 200, res
    assert res["preview"] is True
    assert res["move"] in res["state"]["legalMoves"] or res["move"]
    assert res["moveSan"], res
    assert len(res["state"]["sanMoves"]) == 6
    assert res["elapsedMs"] >= 0
    if res["candidates"]:
        assert "san" in res["candidates"][0], res["candidates"][0]

    # Verify MultiPV top-5 ranked lines under Pure Stockfish (for Free Board arrow count 1..5)
    code, res = http_post(
        base_url + "/api/engine_move",
        {
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "moves": [],
            "preview": True,
            "humanStyle": False,
            "openingBook": False,
            "movetime": 350,
            "multiPv": 5,
        },
    )
    assert code == 200, res
    pv_lines = res.get("pvLines") or []
    assert len(pv_lines) == 5, pv_lines
    assert [line["rank"] for line in pv_lines] == [1, 2, 3, 4, 5], pv_lines
    for line in pv_lines:
        assert line["move"] in res["state"]["legalMoves"]
        assert line["san"] and (line["scoreCp"] is not None or line["scoreMate"] is not None)

    # Verify dedicated /api/engine_lines (full-strength Pure Stockfish Top 5 + SAN continuations)
    code, lines_res = http_post(
        base_url + "/api/engine_lines",
        {
            "fen": "rnbqkbnr/pppppppp/8/8/8/7N/PPPPPPPP/RNBQKB1R b KQkq - 0 1",
            "moves": [],
            "multiPv": 5,
            "movetime": 300,
        },
    )
    assert code == 200, lines_res
    top5 = lines_res.get("pvLines") or []
    assert len(top5) == 5, lines_res
    assert [line["rank"] for line in top5] == [1, 2, 3, 4, 5], top5
    assert all(len(line.get("pvSan") or []) >= 1 for line in top5), top5
    assert lines_res["depth"] >= 1

    # Actual engine move with live clock controls (wtime/btime/winc/binc)
    for personality in ("Romantic", "GothamChess", "MagnusCarlsen", "WittyAlien"):
        code, res = http_post(
            base_url + "/api/engine_move",
            {
                "moves": ["e2e4", "e7e5"],
                "preview": False,
                "humanStyle": True,
                "personality": personality,
                "elo": 2000,
                "limitStrength": True,
                "openingBook": True,
                "wtime": 180000,
                "btime": 180000,
                "winc": 2000,
                "binc": 2000,
            },
        )
        assert code == 200, (personality, res)
        assert res["preview"] is False
        assert len(res["state"]["sanMoves"]) == 3, res["state"]["sanMoves"]
        assert res["moveSan"] == res["state"]["sanMoves"][-1]
        assert res["elapsedMs"] >= 0

    print("[PASS] /api/engine_move preview, clocks, SAN telemetry, and personalities")


def check_game_review_endpoints(base_url: str) -> None:
    sample_pgn = """[Event "Live Chess"]
[Site "Chess.com"]
[White "PlayerA"]
[Black "PlayerB"]
[WhiteElo "1520"]
[BlackElo "1505"]
[Result "0-1"]
[TimeControl "180"]

1. f3 {[%clk 0:03:00]} 1... e5 {[%clk 0:02:59]} 2. g4?? {[%clk 0:02:58]} 2... Qh4# {[%clk 0:02:57]} 0-1
"""
    code, res = http_post(
        base_url + "/api/review_pgn",
        {"pgn": sample_pgn, "depth": 8, "multiPv": 3},
    )
    assert code == 200, res
    assert res["headers"]["white"] == "PlayerA" and res["headers"]["black"] == "PlayerB", res["headers"]
    assert res["uciMoves"] == ["f2f3", "e7e5", "g2g4", "d8h4"], res["uciMoves"]
    assert res["sanMoves"] == ["f3", "e5", "g4", "Qh4#"], res["sanMoves"]
    assert len(res["fenHistory"]) == 5 and len(res["evalHistory"]) == 5, res
    assert res["statusHistory"][-1] == "checkmate" and res["moves"][-1]["statusAfter"] == "checkmate", res
    assert len(res["moves"]) == 4, res
    g4_move = res["moves"][2]
    assert g4_move["san"] == "g4" and g4_move["classification"] == "blunder", g4_move
    assert g4_move["clk"] == "0:02:58", g4_move
    assert len(g4_move.get("topLines") or []) >= 1 and g4_move["bestSan"], g4_move
    assert g4_move.get("coach") and g4_move["coach"]["headline"] and g4_move["coach"]["body"], g4_move
    assert res["moves"][3]["coach"]["tag"] == "Checkmate!", res["moves"][3]
    rc = res["reportCard"]
    assert rc["white"]["counts"]["blunder"] >= 1, rc
    assert 0.0 <= rc["white"]["accuracy"] < rc["black"]["accuracy"] <= 100.0, rc
    assert 300 <= rc["white"]["estimatedElo"] < rc["black"]["estimatedElo"] <= 3100, rc
    assert rc.get("coachSummary") and rc["coachSummary"]["headline"], rc

    # Empty / invalid PGN & invalid username should cleanly return 400
    code_err, _ = http_post(base_url + "/api/review_pgn", {"pgn": ""})
    assert code_err == 400
    code_user_err, _ = http_post(base_url + "/api/fetch_chesscom_games", {"username": "!!!"})
    assert code_user_err == 400
    print("[PASS] /api/review_pgn offline analysis, report card, move grades, and validation")


def main() -> int:
    port = find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    play_sh = os.path.join(ROOT, "play.sh")
    proc = subprocess.Popen(
        [play_sh, "--port", str(port), "--no-browser"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        wait_for_server(base_url, proc)
        check_static_contract(base_url)
        check_new_game_and_state(base_url)
        check_engine_endpoints(base_url)
        check_game_review_endpoints(base_url)
        print("ALL GUI TESTS PASSED")
        return 0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


if __name__ == "__main__":
    sys.exit(main())
