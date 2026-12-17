# HumanFish

**HumanFish** is a personality-driven, Elo-calibrated human-style chess engine built on top of [Stockfish](https://stockfishchess.org) (`humanfish` branch), complete with a zero-dependency playable web GUI.

Instead of playing cold 3500+ engine moves or making random handicap blunders, HumanFish uses Stockfish's search as a candidate generator and reranks root moves using nine chess-concept heuristics, personality presets, an Elo-scaled Polyglot opening book, and a calibrated human tactical horizon.

---

## Features

- **6 Chess Personalities** (`src/human/human_bias.cpp`):
  - **Aggressive** *(GUI default)* — Seeks king attacks, pawn storms, initiative, open files, and speculative sacrifices; avoids dry queen trades.
  - **Romantic** — Wild gambits, maximum tactical complexity, and bold material sacrifices.
  - **Balanced** — Natural, all-around human play within tight score bounds.
  - **Positional** — Outposts, bishop pair, center control, connected rooks, and sound structure.
  - **Endgame Specialist** — Prioritizes king safety, structure, and clean conversion with low risk.
  - **Pragmatic** — Low-risk, solid, practical choices with minimal score loss.
- **Smooth Elo Calibration (`1200–3000` Elo)**:
  - Scales tactical horizon continuously (`human_depth_cap`), evaluation variance, human inaccuracy slips, and opening-book depth (`2–12` plies) while guarding against missing obvious forced mates or walking into mate.
  - Setting `Human Elo = 3000` (or `Human Limit Strength = false`) runs uncapped search depth with pure style reranking.
  - Setting `Human Style = false` preserves stock Stockfish behavior.
- **9 Move-Level Heuristics** (`src/human/`):
  - `Development`, `Initiative`, `Attack`, `Positional`, `Sacrifice` (SEE-verified), `KingSafety`, `Space`, `Tempo`, and `Risk`.
- **Playable Web Chess GUI** (`gui/`, `play.sh`):
  - Pure Python standard-library server + HTML/CSS/SVG board (no `pip` or `npm` dependencies required).
  - Drag-and-drop and click-to-move, promotion picker, undo, flip board, FEN loader, and a live **HumanBrain Decision View** showing Stockfish's candidates alongside HumanFish's heuristic breakdown.

---

## Quick Start

### 1. Build the Engine

From the `src/` directory:

```bash
cd src
make -j$(nproc) build ARCH=x86-64-bmi2
```

*(Or `make -j$(nproc) build` to auto-detect your CPU architecture. See `make help` for all targets.)*

### 2. Play in the Web GUI

From the repository root:

```bash
./play.sh
```

This starts `gui/server.py` and opens `http://127.0.0.1:8088/` in your browser (defaulting to **Aggressive @ 2150 Elo**).

Useful flags:

```bash
./play.sh --port 8090 --no-browser
```

### 3. Or Use Any UCI GUI (e.g. Cute Chess)

Point your UCI GUI to `src/stockfish` and enable `Human Style = true`.

---

## Architecture Overview

HumanFish wraps Stockfish's root decision without modifying NNUE evaluation, pruning, or transposition-table search:

1. **Opening Book Probe** (`src/human/book.cpp`, `books/humanfish.bin`):
   - Probes Polyglot book entries up to an Elo-scaled ply cap (`2` plies below `1500`, `4` at `1500–1799`, `6` at `1800–2049`, `8` at `2050–2299`, `10` at `2300–2599`, `12` at `2600+`).
   - Adjusts book move weights per personality and mixes variety when `Human Variety` is enabled.
2. **Calibrated Search** (`src/search.cpp`):
   - Raises internal `multiPV` to `Human MultiPV` (default `12`) when `Human Style` is active so candidate moves receive real search scores instead of `-VALUE_INFINITE`.
   - Applies fractional `human_depth_cap` when `Human Limit Strength` is enabled.
3. **Root Move Reranking & Telemetry** (`src/human/move_preference.cpp`, `src/human/validation.cpp`):
   - Filters candidates within the personality's score loss window, scores all 9 heuristics, adds calibrated human evaluation variance when `Human Limit Strength` is active, and updates `ponder` to match the final chosen move.

---

## UCI Options & Custom Commands

### HumanFish UCI Options

| Option | Type | Default | Description |
|---|---|---|---|
| `Human Style` | check | `false` | Master toggle for HumanFish book + reranking |
| `Human Personality` | string | `Balanced` | `Balanced`, `Aggressive`, `Positional`, `Romantic`, `Endgame Specialist`, `Pragmatic` |
| `Human Elo` | spin (`1200–3000`) | `2150` | Target human playing strength |
| `Human Limit Strength` | check | `true` | Enable Elo-based depth, book, and inaccuracy scaling |
| `Human MultiPV` | spin (`1–32`) | `12` | Number of root candidates evaluated for reranking |
| `Human Opening Book` | check | `true` | Use Polyglot opening book in early plies |
| `Human Book Path` | string | `<empty>` | Optional custom Polyglot `.bin` path (auto-detects `books/humanfish.bin` by default) |
| `Human Variety` | check | `true` | Non-deterministic opening/move variety (disabled in `Human Test Mode`) |
| `Human Debug` | check | `false` | Print per-candidate heuristic breakdown via `info string HumanFish` |
| `Human Test Mode` | check | `false` | Log decisions to `humanfish_results.csv` and make selection deterministic |

### Custom UCI Helper Commands

- `legalmoves` — Outputs current `fen`, `incheck`, `draw`, and FIDE-legal `moves` for the GUI backend.
- `humandataset [move <uci>] [personality <name>] [output <path>]` — Exports all legal moves and 9 heuristic/feature values for a position to CSV.

---

## Calibration & Testing

Matches against unmodified Stockfish (`UCI_LimitStrength = true`) using `cutechess-cli` with `Human Personality = Aggressive`:

| HumanFish Setting | Opponent | Score (W-L-D) | Draw Ratio |
|---|---|---:|---:|
| `Human Elo = 1800` | Stockfish `UCI_Elo = 1800` (`5+0.05`) | `5 - 7 - 0` (`41.7%`) | `0.0%` |
| `Human Elo = 2000` | Stockfish `UCI_Elo = 2000` (`5+0.05`) | `6 - 5 - 1` (`54.2%`) | `8.3%` |
| `Human Elo = 2150` | Stockfish `UCI_Elo = 2150` (`6+0.06`) | `9 - 6 - 1` (`59.4%`) | `6.3%` |
| `Human Elo = 2400` | Stockfish `UCI_Elo = 2400` (`6+0.06`) | `4 - 4 - 4` (`50.0%`) | `33.3%` |

### Scripts (`scripts/`)

- `scripts/humanfish_benchmark.py` — Runs `Human Test Mode` across `tests/humanfish_fens.epd`.
- `scripts/analyze_results.py` — Summarizes move-change rate, score loss, and heuristic activity from CSV output.
- `scripts/build_dataset.py` — Generates `humanfish_training.csv` from PGN games via `humandataset`.
- `scripts/download_book.sh` — Downloads the default Polyglot opening book into `books/humanfish.bin`.

---

## License & Acknowledgements

HumanFish is built upon [Stockfish](https://stockfishchess.org) and is distributed under the [**GNU General Public License version 3**](Copying.txt) (GPL v3).

Stockfish uses neural networks trained on data provided by the [Leela Chess Zero project](https://storage.lczero.org/files/training_data), made available under the [Open Database License](https://opendatacommons.org/licenses/odbl/odbl-10.txt) (ODbL).
