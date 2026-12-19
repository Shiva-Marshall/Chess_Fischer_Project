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

---

## 7. Real Human Elo-Band Study & Empirical Calibration (`1200 – 2100`, 18,000 Games)

Collected `3,000` rated Chess.com Blitz/Rapid games per rating band (`1200`, `1300`, `1500`, `1800`, `2000`, `2100` ±55 Elo; `18,000` games total via `scripts/fetch_elo_games.py`) and extracted Stockfish `humanextract` (`depth 4, multipv 12`) features + conditional softmax weights (`scripts/train_elo_models.py`).

### Empirical Human Move Quality & Style by Elo Band

| Elo Band | Games | Decision Pos | Top-1 % | Top-3 % | ACPL | Med CPL | p75 / p90 CPL | Inacc % | Blunder % | Cap % | Check % | Q-Trade % | M-Trade % | Sac % |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1200** | 2,808 | 24,856 | `39.64%` | `67.13%` | `53.17 cp` | `13` | `67 / 155` | `24.01%` | `6.82%` | `28.13%` | `7.75%` | `0.74%` | `6.16%` | `2.05%` |
| **1300** | 2,806 | 24,954 | `40.18%` | `67.73%` | `50.10 cp` | `11` | `61 / 148` | `22.18%` | `6.38%` | `28.08%` | `7.04%` | `0.70%` | `6.18%` | `1.85%` |
| **1500** | 2,809 | 25,187 | `40.12%` | `67.82%` | `48.51 cp` | `11` | `60 / 144` | `22.40%` | `5.99%` | `27.13%` | `6.99%` | `0.70%` | `5.90%` | `1.74%` |
| **1800** | 2,804 | 25,367 | `41.10%` | `68.87%` | `43.37 cp` | `9` | `52 / 128` | `21.25%` | `4.86%` | `25.31%` | `6.35%` | `0.52%` | `5.15%` | `1.57%` |
| **2000** | 2,805 | 25,552 | `42.00%` | `69.87%` | `42.76 cp` | `8` | `52 / 126` | `21.20%` | `4.65%` | `25.16%` | `6.32%` | `0.60%` | `5.12%` | `1.50%` |
| **2100** | 2,803 | 25,711 | `42.29%` | `69.46%` | `41.61 cp` | `8` | `49.5 / 124` | `20.44%` | `4.56%` | `24.96%` | `6.55%` | `0.65%` | `5.09%` | `1.48%` |

### ML Conditional Softmax Model Validation (`100` Epochs, 23 Features)

| Elo Band | Val Top-1 (vs SF) | Val Top-3 (vs SF) | Val NLL |
|---:|---:|---:|---:|
| **1200** | `41.22%` (`37.62%`) | `72.68%` (`67.41%`) | `1.7387` |
| **1300** | `42.20%` (`36.97%`) | `72.08%` (`67.45%`) | `1.7232` |
| **1500** | `42.74%` (`38.48%`) | `73.18%` (`67.84%`) | `1.7085` |
| **1800** | `40.39%` (`38.83%`) | `71.56%` (`68.05%`) | `1.7673` |
| **2000** | `41.64%` (`38.79%`) | `72.35%` (`69.55%`) | `1.7421` |
| **2100** | `42.08%` (`39.98%`) | `72.95%` (`69.88%`) | `1.7242` |

### Post-Integration 480-Game Calibration Verification (`cutechess-cli`, 20 Games per Cell)

| Band | Opponent | Balanced | Aggressive | Positional | WittyAlien | Band Avg Win% |
|---:|---|---:|---:|---:|---:|---:|
| **1200** | SF `1320` | `7-7-6` (`32.5%`, `est=1193`) | `3-13-4` (`25.0%`, `est=1129`) | `5-14-1` (`27.5%`, `est=1152`) | `5-14-1` (`27.5%`, `est=1152`) | **`28.1%`** *(target ~33%)* |
| **1300** | SF `1320` | `10-9-1` (`52.5%`, `est=1337`) | `5-13-2` (`30.0%`, `est=1173`) | `8-11-1` (`42.5%`, `est=1268`) | `9-11-0` (`45.0%`, `est=1285`) | **`42.5%`** *(target ~47%)* |
| **1500** | SF `1500` | `10-9-1` (`52.5%`, `est=1517`) | `8-10-2` (`45.0%`, `est=1465`) | `11-9-0` (`55.0%`, `est=1535`) | `11-8-1` (`57.5%`, `est=1552`) | **`52.5%`** *(est ~1517)* |
| **1800** | SF `1800` | `10-7-3` (`57.5%`, `est=1852`) | `8-9-3` (`47.5%`, `est=1783`) | `7-10-3` (`42.5%`, `est=1748`) | `8-11-1` (`42.5%`, `est=1748`) | **`47.5%`** *(est ~1783)* |
| **2000** | SF `2000` | `9-7-4` (`55.0%`, `est=2035`) | `6-12-2` (`35.0%`, `est=1892`) | `10-7-3` (`57.5%`, `est=2052`) | `6-11-3` (`37.5%`, `est=1911`) | **`46.2%`** *(est ~1973)* |
| **2100** | SF `2100` | `9-11-0` (`45.0%`, `est=2065`) | `6-9-5` (`42.5%`, `est=2048`) | `12-7-1` (`62.5%`, `est=2189`) | `14-4-2` (`75.0%`, `est=2291`) | **`56.2%`** *(est ~2144)* |

---

## 8. HumanFish vs. Independent Simulated Chess.com Blitz Humans (`1300 – 2100`, 900 Games, All 9 Personalities)

Built an independent UCI Blitz human simulator ([sim_human_uci.py](../scripts/sim_human_uci.py)) using unmodified `Stockfish` (`Human Style=false`) at shallow human lookahead (`1.15–3.65` ply) with real Chess.com opening frequency books ([human_blitz_openings.json](../data/elo_bands/human_blitz_openings.json)), Blitz clock-scramble decay (`<25%` time remaining), and empirical human inaccuracy/blunder sampling.

### Simulator Strength Audit (vs. Stockfish `UCI_LimitStrength`, 20 Games Each)

| SimHuman Rating | Opponent | Score (W-L-D) | Win % | Estimated Elo |
|---:|---|---:|---:|---:|
| **SimHuman 1300** | SF `1320` | `9 - 11 - 0` | `45.0%` | `1285` |
| **SimHuman 1400** | SF `1400` | `11 - 9 - 0` | `55.0%` | `1435` |
| **SimHuman 1500** | SF `1500` | `10 - 10 - 0` | `50.0%` | `1500` |
| **SimHuman 1800** | SF `1800` | `8 - 12 - 0` | `40.0%` | `1730` |
| **SimHuman 2100** | SF `2100` | `9 - 9 - 2` | `50.0%` | `2100` |

### HumanFish vs. Same-Elo Simulated Blitz Human (`tc=5+0.05`, 20 Games per Cell)

| Elo | SimHuman Est. | Balanced | Aggressive | Romantic | Positional | Endgame Sp. | Pragmatic | GothamChess | MagnusCarlsen | WittyAlien | 9-Style Avg |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1300** | `1285` | `10-8-2` (`55.0%`) | `5-13-2` (`30.0%`) | `9-9-2` (`50.0%`) | `4-13-3` (`27.5%`) | `8-10-2` (`45.0%`) | `5-10-5` (`37.5%`) | `5-13-2` (`30.0%`) | `6-12-2` (`35.0%`) | `8-5-7` (`57.5%`) | **`40.8%`** |
| **1400** | `1435` | `12-8-0` (`60.0%`) | `7-12-1` (`37.5%`) | `5-13-2` (`30.0%`) | `6-12-2` (`35.0%`) | `6-13-1` (`32.5%`) | `8-11-1` (`42.5%`) | `7-12-1` (`37.5%`) | `5-13-2` (`30.0%`) | `5-14-1` (`27.5%`) | **`36.9%`** |
| **1500** | `1500` | `8-11-1` (`42.5%`) | `6-13-1` (`32.5%`) | `6-13-1` (`32.5%`) | `6-14-0` (`30.0%`) | `7-11-2` (`40.0%`) | `5-15-0` (`25.0%`) | `3-15-2` (`20.0%`) | `4-15-1` (`22.5%`) | `7-13-0` (`35.0%`) | **`31.1%`** |
| **1800** | `1730` | `13-6-1` (`67.5%`) | `12-6-2` (`65.0%`) | `11-7-2` (`60.0%`) | `6-11-3` (`37.5%`) | `12-5-3` (`67.5%`) | `11-5-4` (`65.0%`) | `9-11-0` (`45.0%`) | `9-9-2` (`50.0%`) | `6-14-0` (`30.0%`) | **`54.2%`** |
| **2100** | `2100` | `12-7-1` (`62.5%`) | `5-7-8` (`45.0%`) | `13-6-1` (`67.5%`) | `7-10-3` (`42.5%`) | `7-12-1` (`37.5%`) | `8-10-2` (`45.0%`) | `10-6-4` (`60.0%`) | `8-11-1` (`42.5%`) | `8-4-8` (`60.0%`) | **`51.4%`** |
