# HumanFish Benchmark, Style Comparison & Elo Calibration Report

This document summarizes empirical test results for **HumanFish** across all 8 personalities (`Aggressive`, `Romantic`, `Balanced`, `Positional`, `Endgame Specialist`, `Pragmatic`, `GothamChess`, and `MagnusCarlsen`), covering:
1. Code & behavioral differences between **Aggressive** and **Romantic**
2. 100-position EPD benchmark (`tests/humanfish_fens.epd`, 83 non-book positions at depth 8)
3. Per-profile Elo calibration matches vs. unmodified Stockfish (`UCI_LimitStrength = true`)
4. 12 cross-personality & cross-Elo head-to-head matches (`cutechess-cli`, 8 games each, `tc=3+0.03`)
5. ML training validation metrics (`GothamChess` and `MagnusCarlsen`)

---

## 1. Aggressive vs. Romantic: Are They Actually Different?

**Yes.** Both seek king attacks and sacrifices, but **Romantic** is noticeably wilder, accepts larger Stockfish evaluation sacrifices, cares less about its own king safety, and prioritizes gambits more heavily in the opening book:

| Parameter / Metric | Aggressive | Romantic | Source |
|---|---:|---:|---|
| `rerankMargin` (base) | `140 cp` | `175 cp` | [human_bias.cpp](../src/human/human_bias.cpp#L28-L102) |
| `maxScoreLoss` (base) | `125 cp` | `160 cp` | [human_bias.cpp](../src/human/human_bias.cpp#L28-L102) |
| `attackWeight` / `sacrificeWeight` | `170` / `185` | `185` / `215` | [human_bias.cpp](../src/human/human_bias.cpp#L28-L102) |
| `willingnessToSacrifice` | `175` | `210` | [human_bias.cpp](../src/human/human_bias.cpp#L28-L102) |
| `acceptableLoss` (in `HumanSacrifice`) | `440 cp` | `510 cp` | [sacrifice.cpp](../src/human/sacrifice.cpp#L54) |
| `kingSafetyWeight` | `85` | `70` | [human_bias.cpp](../src/human/human_bias.cpp#L28-L102) |
| `riskWeight` / `preferredComplexity` | `145` / `165` | `165` / `185` | [human_bias.cpp](../src/human/human_bias.cpp#L28-L102) |
| Opening book sharp multiplier | `4 * sharp` | `6 * sharp + 3 * sac` | [book.cpp](../src/human/book.cpp#L214-L217) |
| EPD move-change rate vs. Stockfish #1 | `33.73%` | `36.14%` | `tests/humanfish_fens.epd` |
| EPD average Stockfish score loss | `19.06 cp` | `23.31 cp` | `tests/humanfish_fens.epd` |
| EPD average HumanBonus | `193.60` | `232.76` | `tests/humanfish_fens.epd` |

### Observed Concrete Move Differences (EPD Depth 8)
- `Aggressive` vs `Romantic` chose **different moves on 3 / 81 (`3.7%`)** shared EPD positions (whereas `Aggressive` vs `Positional` differed on **18 / 81 (`22.2%`)**):
  - `r2q1rk1/1pp1bppp/p1npbn2/4p3/2B1P3/2NP1N2/PPP2PPP/R1BQ1RK1 w - - 0 9`:
    - `Aggressive`: `c4e6` (`0 cp` loss) vs. `Romantic`: `c4d5` (bishop sacrifice, `146 cp` loss — outside `Aggressive`'s `125 cp` base cap, inside `Romantic`'s `160 cp` cap).
  - `r1bq1rk1/pp2bppp/2np1n2/2p1p3/2P1P3/2NP1NP1/PP1B1PBP/R2Q1RK1 b - - 1 9`:
    - `Aggressive`: `c6d4` (`3 cp` loss) vs. `Romantic`: `c8g4` (`31 cp` loss).
  - `4k3/8/2n5/2p1p3/3P4/2P1PN2/8/R3K2R b KQ - 0 1`:
    - `Aggressive`: `c6d4` (`0 cp` loss) vs. `Romantic`: `e5d4` (`179 cp` loss).

---

## 2. EPD Suite Summary (`tests/humanfish_fens.epd`, Depth 8, 83 Non-Book Positions)

| Personality | Move Change % | Avg Score Loss | Avg Human Bonus | Most Active Heuristic |
|---|---:|---:|---:|---|
| **Romantic** | `36.14%` | `23.31 cp` | `232.76` | `Attack` |
| **Aggressive** | `33.73%` | `19.06 cp` | `193.60` | `Attack` |
| **Balanced** | `22.89%` | `7.64 cp` | `93.53` | `Initiative` |
| **Positional** | `22.89%` | `5.42 cp` | `87.17` | `Positional` |

---

## 3. Stockfish Baseline Elo Calibration (20 Games per Match)

Matches run with `cutechess-cli` against unmodified `Stockfish-clean` (`UCI_LimitStrength = true`).

### 1200 Elo Confirmation (vs. Stockfish `UCI_Elo = 1320`, Stockfish's Lowest Setting)
*(Since `1320` is `120` Elo above `1200`, an accurate `1200` engine should score roughly `-120` Elo / `~32–42%`.)*

| Profile @ 1200 | Score (W-L-D) | Win % | Elo Diff vs 1320 | Estimated Elo |
|---|---:|---:|---:|---:|
| **Aggressive** | `4 - 15 - 1` | `22.5%` | `-214.8` | ~`1105` |
| **Romantic** | `5 - 12 - 3` | `32.5%` | `-127.0` | ~`1193` |
| **Balanced** | `6 - 9 - 5` | `42.5%` | `-52.5` | ~`1267` |
| **Positional** | `8 - 11 - 1` | `42.5%` | `-52.5` | ~`1267` |
| **Endgame Specialist** | `6 - 13 - 1` | `32.5%` | `-127.0` | ~`1193` |
| **Pragmatic** | `8 - 11 - 1` | `42.5%` | `-52.5` | ~`1267` |
| **GothamChess** | `6 - 13 - 1` | `32.5%` | `-127.0` | ~`1193` |
| **MagnusCarlsen** | `4 - 14 - 2` | `25.0%` | `-190.8` | ~`1129` |

### 1800 – 2400 Elo Calibration (vs. Matching Stockfish `UCI_Elo`)

| Profile & Elo | Opponent | Games | Score (W-L-D) | Elo Diff | Draw Ratio |
|---|---|---:|---:|---:|---:|
| **Aggressive @ 1800** | Stockfish `1800` | 12 | `5 - 7 - 0` (`41.7%`) | `-58.5` | `0.0%` |
| **Romantic @ 1800** | Stockfish `1800` | 20 | `6 - 9 - 5` (`42.5%`) | `-52.5` | `25.0%` |
| **Balanced @ 1800** | Stockfish `1800` | 20 | `9 - 7 - 4` (`55.0%`) | `+34.9` | `20.0%` |
| **Positional @ 1800** | Stockfish `1800` | 20 | `7 - 11 - 2` (`40.0%`) | `-70.4` | `10.0%` |
| **Endgame Specialist @ 1800** | Stockfish `1800` | 20 | `6 - 13 - 1` (`32.5%`) | `-127.0` | `5.0%` |
| **Pragmatic @ 1800** | Stockfish `1800` | 20 | `13 - 7 - 0` (`65.0%`) | `+107.5` | `0.0%` |
| **GothamChess @ 1800** | Stockfish `1800` | 20 | `11 - 9 - 0` (`55.0%`) | `+34.9` | `0.0%` |
| **MagnusCarlsen @ 1800** | Stockfish `1800` | 20 | `10 - 9 - 1` (`52.5%`) | `+17.4` | `5.0%` |
| **Aggressive @ 2000** | Stockfish `2000` | 12 | `6 - 5 - 1` (`54.2%`) | `+29.0` | `8.3%` |
| **Aggressive @ 2150** | Stockfish `2150` | 16 | `9 - 6 - 1` (`59.4%`) | ~`+65` | `6.3%` |
| **Romantic @ 2150** | Stockfish `2150` | 20 | `10 - 6 - 4` (`60.0%`) | `+70.4` | `20.0%` |
| **Positional @ 2150** | Stockfish `2150` | 20 | `11 - 5 - 4` (`65.0%`) | `+107.5` | `20.0%` |
| **Aggressive @ 2400** | Stockfish `2400` | 12 | `4 - 4 - 4` (`50.0%`) | `0.0` | `33.3%` |

---

## 4. Cross-Personality & Cross-Elo Matches (12 Matches, 8 Games Each, `tc=3+0.03`)

| # | Engine A | Engine B | Score (A-B-D) | A Win % | Elo Diff | Avg Plies | Checkmates |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | **Aggressive 1400** | Romantic 1200 | `7 - 1 - 0` | `87.5%` | `+338.0` | `135.4` | `8 / 8` |
| 2 | Aggressive 1200 | **Romantic 1400** | `2 - 6 - 0` | `25.0%` | `-190.8` | `132.8` | `8 / 8` |
| 3 | Positional 1400 | Aggressive 1200 | `3 - 4 - 1` | `43.8%` | `-43.7` | `185.0` | `7 / 8` |
| 4 | Positional 1200 | **Aggressive 1400** | `2 - 4 - 2` | `37.5%` | `-88.7` | `103.8` | `6 / 8` |
| 5 | **Romantic 1400** | Positional 1200 | `6 - 0 - 2` | `87.5%` | `+338.0` | `138.8` | `6 / 8` |
| 6 | Romantic 1200 | **Positional 1400** | `2 - 6 - 0` | `25.0%` | `-190.8` | `148.0` | `8 / 8` |
| 7 | **Endgame Specialist 1400** | Balanced 1200 | `4 - 3 - 1` | `56.3%` | `+43.7` | `98.0` | `7 / 8` |
| 8 | Endgame Specialist 1200 | **Pragmatic 1400** | `1 - 5 - 2` | `25.0%` | `-190.8` | `164.1` | `6 / 8` |
| 9 | **GothamChess 1800** | Positional 1600 | `5 - 2 - 1` | `68.8%` | `+137.0` | `116.8` | `7 / 8` |
| 10 | **MagnusCarlsen 2150** | Romantic 1800 | `8 - 0 - 0` | `100.0%` | `∞` | `125.0` | `8 / 8` |
| 11 | Romantic 1800 | Positional 1800 | `4 - 3 - 1` | `56.3%` | `+43.7` | `125.0` | `7 / 8` |
| 12 | Aggressive 2150 | **Positional 2150** | `1 - 6 - 1` | `18.8%` | `-254.7` | `118.8` | `7 / 8` |

### Key Takeaways from the Cross-Matchup Matrix
- **Symmetric Elo consistency**: `Aggressive 1400` beat `Romantic 1200` (`7-1-0`) and `Romantic 1400` beat `Aggressive 1200` (`6-2-0`); `Romantic 1400` beat `Positional 1200` (`6-0-2`) and `Positional 1400` beat `Romantic 1200` (`6-2-0`).
- **Higher-rating dominance**: `GothamChess 1800` beat `Positional 1600` (`5-2-1`), `MagnusCarlsen 2150` swept `Romantic 1800` (`8-0-0`), and `MagnusCarlsen 2850` beat `GothamChess 2400` (`8-1-1` in the earlier 10-game match).
- **Same-Elo stylistic dynamics**: At `1800`, `Romantic` vs `Positional` was nearly even (`4-3-1`). At `2150`, `Positional` (`107.5` Elo vs SF `2150`) outperformed `Aggressive` (`1-6-1`) because conservative positional choices punish speculative engine-vs-engine sacrifices at deeper horizons.

---

## 5. ML Player Cloning Validation Summary

| Personality | Games Fetched | Polyglot Book | Decision Positions (Candidates) | Val Top-1 (vs SF) | Val Top-3 (vs SF) |
|---|---:|---:|---:|---:|---:|
| **GothamChess** | `15,000` (Chess.com) | `44,123` entries | `51,818` (`596,894`) | `41.77%–41.99%` (`42.09%`) | **`73.92%`** (`72.90%`) |
| **MagnusCarlsen** | `9,957` (Chess.com + Masters) | `29,204` entries | `53,093` (`616,474`) | **`47.50%–47.88%`** (`47.48%`) | **`78.05%–78.59%`** (`77.43%`) |
| **WittyAlien** | `30,000` (Chess.com `Witty_Alien`) | `61,461` entries (`61,098` pos) | `53,704` (`619,141`) | **`42.78%`** (`41.69%`) | **`73.44%`** (`70.19%`) |

---

## 6. Witty Alien (`WittyAlien`) 100-Game Validation & Style Study
- **Dataset Profile (`data/players/witty_alien.pgn`, 30,000 games)**: Avg rating `2618` (peak `2906`), `68.0%` win rate, `2.9%` draw rate; top openings include Caro-Kann (`1,546` games, Alien Gambit `Ng5` -> `Nxf7` `100%` weight in `books/witty_alien.bin`), Englund Gambit (`2,477` games, `e5` max weight on `1. d4`), Vienna Game (`586`), and Danish Gambit (`579`).
- **EPD Sacrificial Metrics (`tests/humanfish_fens.epd`, Depth 8, no book)**: `39.0%` move-change rate vs. Stockfish #1 (`16.4 cp` avg loss, `32.6` avg attack, `5` SEE sacrifices) — noticeably sharper than `GothamChess` (`26.0%` / `1` sac) and `MagnusCarlsen` (`18.0%` / `0` sac), right alongside `Aggressive` (`37.0%`) and `Romantic` (`42.0%`).
- **100-Game `cutechess-cli` Tournament (`tc=2+0.02`, saved to `matches/witty_alien_100_games.pgn`)**:

| Matchup | Score (W-L-D) | Win % | Elo Diff | Notes |
|---|---:|---:|---:|---|
| `WittyAlien_2500` vs `GothamChess_2400` | `8 - 14 - 3` | `38.0%` | `-85.0 ± 139.1` | Englund/Alien book gambits give pawns for sharp attacks |
| `WittyAlien_2500` vs `MagnusCarlsen_2850` | `2 - 18 - 5` | `18.0%` | `-263.4 ± 169.9` | Expected Elo gap vs 2850 + 2 wins in wild lines |
| `WittyAlien_2150` vs `Aggressive_2150` | `9 - 14 - 2` | `40.0%` | `-70.4 ± 141.1` | Open attacking battles (8% draws) |
| `WittyAlien_2150` vs `Positional_2150` | `10 - 11 - 4` | `48.0%` | `-13.9 ± 130.6` | Virtually equal rating parity at 2150 |
| **Total (100 games)** | **`29 - 57 - 14`** | **`36.0%`** | — | **86 / 100 checkmates**, `19` Englund Gambits (`5-11-3`) |
