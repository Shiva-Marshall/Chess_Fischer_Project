#!/usr/bin/env python3
"""Local web GUI server for playing against HumanFish over UCI."""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
import subprocess
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_ENGINE = ROOT_DIR / "src" / "stockfish"
STATIC_DIR = Path(__file__).resolve().parent / "static"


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


class UCIEngineSession:
    def __init__(self, engine_path: Path) -> None:
        self.engine_path = engine_path.resolve()
        self.lock = threading.Lock()
        self.proc = subprocess.Popen(
            [str(self.engine_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=str(self.engine_path.parent),
        )
        self._init_uci()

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

    def get_state(self, fen: str | None, moves: list[str]) -> dict[str, Any]:
        with self.lock:
            self._set_position(fen, moves)
            return self._query_state_locked()

    def new_game(self) -> dict[str, Any]:
        with self.lock:
            self._send("ucinewgame")
            self._wait_ready()
            self._send("position startpos")
            return self._query_state_locked()

    def close(self) -> None:
        with self.lock:
            if self.proc.poll() is None:
                try:
                    self._send("quit")
                    self.proc.wait(timeout=3)
                except Exception:
                    self.proc.kill()


def make_handler(engine: UCIEngineSession) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _send_json(self, payload: dict[str, Any], code: int = 200) -> None:
            data = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            rel = self.path.split("?", 1)[0]
            if rel == "/":
                rel = "/index.html"
            target = (STATIC_DIR / rel.lstrip("/")).resolve()
            if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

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
                else:
                    self._send_json({"error": "Not found"}, code=404)
            except Exception as exc:
                self._send_json({"error": str(exc)}, code=500)

    return Handler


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
    server = ThreadingHTTPServer((args.host, args.port), make_handler(session))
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
