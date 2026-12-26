/*
  HumanFish move preference module

  Root move reranking only. This module does not affect Stockfish search,
  NNUE, transposition tables, move generation, or evaluation.
*/

#include "attack.h"
#include "development.h"
#include "initiative.h"
#include "king_safety.h"
#include "move_preference.h"
#include "positional.h"
#include "risk.h"
#include "sacrifice.h"
#include "space.h"
#include "style_model.h"
#include "tempo.h"
#include "validation.h"

#include "../misc.h"
#include "../uci.h"

#include <algorithm>
#include <atomic>
#include <cassert>
#include <cstdint>
#include <mutex>

namespace HumanMovePreference {

namespace {

struct SideStreakState {
    int lastPly       = -1;
    int streakAtEntry = 0;
    int streak        = 0;
};

std::mutex      g_streakMutex;
SideStreakState g_sideStreak[2];

int deterministic_jitter(std::uint64_t seed, int amplitude) {
    if (amplitude <= 0)
        return 0;

    std::uint64_t z = seed + 0x9e3779b97f4a7c15ULL;
    z               = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z               = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    z ^= (z >> 31);

    const int span = amplitude * 2 + 1;
    return int(z % std::uint64_t(span)) - amplitude;
}

}  // namespace

DecisionBreakdown evaluate_move(const Stockfish::Position&    pos,
                                Stockfish::Move               move,
                                const HumanBias::Personality& personality) {
    DecisionBreakdown breakdown;
    breakdown.use_personality(personality);

    breakdown.development = HumanDevelopment::evaluate(pos, move, personality);
    breakdown.initiative  = HumanInitiative::evaluate(pos, move, personality);
    breakdown.attack      = HumanAttack::evaluate(pos, move, personality);
    breakdown.positional  = HumanPositional::evaluate(pos, move, personality);
    breakdown.sacrifices  = HumanSacrifice::evaluate(pos, move, personality);
    breakdown.kingSafety  = HumanKingSafety::evaluate(pos, move, personality);
    breakdown.space       = HumanSpace::evaluate(pos, move, personality);
    breakdown.tempo       = HumanTempo::evaluate(pos, move, personality);
    breakdown.risk        = HumanRisk::evaluate(pos, move, personality);

    return breakdown;
}

void rerank_root_moves(std::vector<Stockfish::Search::RootMove>& rootMoves,
                       const Stockfish::Position&                pos,
                       const HumanBias::Personality&             personality,
                       bool                                      debug,
                       bool                                      testMode,
                       const char*                               personalityName,
                       int                                       humanElo,
                       bool                                      limitStrength,
                       bool                                      variety) {
    if (rootMoves.empty())
        return;

    const Stockfish::Value bestScore         = rootMoves[0].score;
    const Stockfish::Move  stockfishBestMove = rootMoves[0].pv[0];

    // Never rerank away from a proven forced mate or TB win into a slower/non-winning move,
    // and never rerank a non-losing move into a forced loss.
    const bool bestIsWin  = Stockfish::is_win(bestScore);
    const bool bestIsLoss = Stockfish::is_loss(bestScore);

    auto value_to_cp_safe = [&](Stockfish::Value v) -> int {
        if (Stockfish::is_win(v))
            return 20000;
        if (Stockfish::is_loss(v))
            return -20000;
        return Stockfish::UCIEngine::to_cp(v, pos);
    };

    const int  bestCp       = value_to_cp_safe(bestScore);
    const bool isOpening    = (pos.game_ply() < 12);
    const bool isEndgame    = (pos.non_pawn_material() <= Stockfish::Value(2600));
    const bool isMiddlegame = (!isOpening && !isEndgame);
    const int  sideIdx      = (pos.side_to_move() == Stockfish::WHITE) ? 0 : 1;
    const int  curPly       = pos.game_ply();

    int prevBestStreak = 0;
    if (!testMode && limitStrength)
    {
        std::lock_guard<std::mutex> lk(g_streakMutex);
        const auto& st = g_sideStreak[sideIdx];
        if (st.lastPly == curPly)
            prevBestStreak = st.streakAtEntry;
        else if (st.lastPly >= 0 && curPly == st.lastPly + 2)
            prevBestStreak = st.streak;
        else
            prevBestStreak = 0;
    }

    // Calibrated human margin & realistic inaccuracy/mistake/blunder model in TRUE centipawns.
    // Lower Elo widens candidate tolerance, adds middlegame positional inaccuracies up to 2000 Elo,
    // favors Good/Excellent moves when close alternatives exist, and avoids 4+ non-obvious Best streaks <=1800.
    int  baseStyleMarginCp = int(personality.rerankMargin);
    int  baseStyleMaxCp    = int(personality.maxScoreLoss);
    int  effectiveMarginCp = baseStyleMarginCp;
    int  effectiveMaxCp    = baseStyleMaxCp;
    int  jitterAmplitudeCp = 0;
    int  styleAuthorityPct = 42;
    int  softCloseGoodCp   = 0;
    bool humanSlip         = false;
    int  slipMinLossCp     = 0;
    int  slipMaxLossCp     = 0;

    static std::atomic<std::uint64_t> callCounter{0};
    const std::uint64_t               baseSeed =
      pos.key()
      ^ (variety && !testMode
           ? (std::uint64_t(Stockfish::now()) ^ (++callCounter * 0x9e3779b97f4a7c15ULL))
           : 0ULL);

    if (limitStrength && humanElo < 2900)
    {
        const int eloGap      = std::clamp(2900 - humanElo, 0, 1700);
        const int lowEloBoost = std::max(0, 1700 - humanElo);  // 0 at >=1700, 500 at 1200
        const int u1380Boost  = std::max(0, 1380 - humanElo);

        // Normal candidate window & positional jitter in true centipawns.
        int extraMarginCp = (eloGap * eloGap) / 45000;
        jitterAmplitudeCp = std::clamp((eloGap * 25) / 1000, 0, 58);
        if (lowEloBoost > 0)
        {
            extraMarginCp     += (lowEloBoost * lowEloBoost) / 3600;
            jitterAmplitudeCp += (lowEloBoost * 14) / 100;
        }

        const bool isSolidStyle =
          (personality.type == HumanBias::PersonalityType::Balanced
           || personality.type == HumanBias::PersonalityType::Positional
           || personality.type == HumanBias::PersonalityType::EndgameSpecialist
           || personality.type == HumanBias::PersonalityType::Pragmatic
           || personality.type == HumanBias::PersonalityType::MagnusCarlsen);

        if (isSolidStyle && humanElo < 2600)
        {
            const int solidScale = std::clamp((2600 - humanElo) * 100 / 900, 0, 100);
            jitterAmplitudeCp += (jitterAmplitudeCp * 22 * solidScale) / 10000 + 5;
        }

        // Up to ~1850 Elo, softly encourage Good/Excellent alternatives when close to #1
        // so players mix Good/Excellent moves instead of robotically spamming Best.
        if (humanElo <= 1900)
        {
            softCloseGoodCp = std::clamp(13 + (1900 - humanElo) / 60, 10, 26);
        }

        styleAuthorityPct = std::clamp(18 + eloGap / 95, 18, 34);
        if (HumanStyleModel::has_trained_model(personality.type) && humanElo < 1750)
        {
            const int mlScale = std::clamp(55 + ((humanElo - 1200) * 45) / 550, 55, 100);
            styleAuthorityPct = (styleAuthorityPct * mlScale) / 100;
        }
        baseStyleMarginCp = std::min(baseStyleMarginCp, 90);
        baseStyleMaxCp    = std::min(baseStyleMaxCp, 85);

        // Phase-aware human inaccuracy / mistake / blunder overlay (up to 2050 Elo in middlegame):
        // - 1300..1500 middlegame: multiple positional inaccuracies (~15-21%), modest mistakes (~3-6%)
        // - 1700..1800 middlegame: a few positional inaccuracies (~11-15%), fewer mistakes (~2-3%)
        // - 1900..2050 middlegame: occasional positional inaccuracies (~7-10%), rare mistakes (~1.5%)
        if (!testMode && !bestIsWin && !bestIsLoss && humanElo < 2450)
        {
            int inaccPct   = std::clamp(3 + eloGap / 185 + lowEloBoost / 100 + u1380Boost / 95, 1, 15);
            int mistakePct = std::clamp(eloGap / 620 + lowEloBoost / 190 + u1380Boost / 85, 0, 6);
            int blunderPct = std::clamp(u1380Boost / 90, 0, 3);

            if (isMiddlegame && humanElo <= 2050)
            {
                const int mgExtraInacc =
                  (humanElo <= 1550) ? (8 + (1550 - humanElo) / 75)
                  : (humanElo <= 1850) ? (6 + (1850 - humanElo) / 90)
                                       : (4 + (2050 - humanElo) / 90);
                inaccPct = std::clamp(inaccPct + mgExtraInacc, 4, 24);
                if (humanElo >= 1500 && mistakePct > 4)
                    mistakePct = 4;
            }
            else if (isOpening && humanElo >= 1600)
            {
                inaccPct = std::max(2, inaccPct - 2);
            }

            const int roll = std::abs(deterministic_jitter(baseSeed ^ 0x517cc1b727220a95ULL, 49)) * 2;
            if (roll < blunderPct)
            {
                humanSlip     = true;
                slipMinLossCp = 165;
                slipMaxLossCp = 285 + u1380Boost / 5;
                extraMarginCp = std::max(extraMarginCp, slipMaxLossCp);
            }
            else if (roll < blunderPct + mistakePct)
            {
                humanSlip     = true;
                slipMinLossCp = 78;
                slipMaxLossCp = 160 + lowEloBoost / 10;
                extraMarginCp = std::max(extraMarginCp, slipMaxLossCp);
            }
            else if (roll < blunderPct + mistakePct + inaccPct)
            {
                humanSlip     = true;
                slipMinLossCp = isMiddlegame ? 26 : 30;
                slipMaxLossCp = (isMiddlegame ? 76 : 82) + lowEloBoost / 14;
                extraMarginCp = std::max(extraMarginCp, slipMaxLossCp);
            }
        }

        jitterAmplitudeCp  = std::clamp(jitterAmplitudeCp, 0, 155);
        const int minEloCp = (eloGap * eloGap) / 26000 + lowEloBoost / 5;
        effectiveMarginCp  = std::max(baseStyleMarginCp + extraMarginCp, minEloCp);
        effectiveMaxCp     = std::max(baseStyleMaxCp + extraMarginCp, minEloCp);
    }

    // Determine eligible subset based on true centipawn loss window.
    std::vector<Stockfish::usize> eligibleIdx;
    std::vector<int>              eligibleCp;
    eligibleIdx.reserve(rootMoves.size());
    eligibleCp.reserve(rootMoves.size());

    for (Stockfish::usize i = 0; i < rootMoves.size(); ++i)
    {
        const Stockfish::Value score = rootMoves[i].score;
        if (score == -Stockfish::VALUE_INFINITE)
            break;

        if (bestIsWin && !Stockfish::is_win(score))
            break;
        if (!bestIsLoss && Stockfish::is_loss(score))
            break;

        const int rmCp   = value_to_cp_safe(score);
        const int cpLoss = std::max(0, bestCp - rmCp);
        if (cpLoss <= effectiveMarginCp && cpLoss <= effectiveMaxCp)
        {
            eligibleIdx.push_back(i);
            eligibleCp.push_back(cpLoss);
        }
        else if (bestScore - score > Stockfish::Value(effectiveMaxCp * 5 + 300))
        {
            break;
        }
    }

    // Compute finalScore for eligible moves in true centipawns.
    struct Eligible {
        Stockfish::usize  idx;
        Stockfish::Value  stockfishScore;
        int               cpLoss;
        DecisionBreakdown breakdown;
        Stockfish::Value  finalScore;
    };

    std::vector<Eligible> eligible;
    eligible.reserve(eligibleIdx.size());

    std::vector<HumanValidation::Candidate> candidates;
    candidates.reserve(eligibleIdx.size());

    // Determine if best move is clearly forced/obvious (2nd best drops >= 115 cp, mate, or only move).
    const bool obviousMove = bestIsWin || bestIsLoss || eligibleCp.size() < 2 || eligibleCp[1] >= 115;

    bool hasSlipCandidate = false;
    if (humanSlip)
    {
        // Guard obvious forced recaptures/free pieces (best move leads by >= 220 cp)
        // unless it's an explicit blunder roll.
        const bool obviousTactic = (eligibleCp.size() >= 2 && eligibleCp[1] >= 220);
        if (!obviousTactic || slipMinLossCp >= 165)
        {
            for (int cpL : eligibleCp)
            {
                if (cpL >= slipMinLossCp && cpL <= slipMaxLossCp)
                {
                    hasSlipCandidate = true;
                    break;
                }
            }
        }
    }

    // Anti-streak logic up to 1850 Elo: once a player has played 2 consecutive non-obvious Best moves
    // and a solid Good/Excellent alternative exists (<= streakBreakMaxCp), pick the Good/Excellent
    // move before forming a 3-4+ non-obvious robotic Best streak.
    bool      hasStreakBreakCandidate = false;
    const int streakBreakMinCp        = (std::abs(bestCp) >= 120) ? 24 : 18;
    const int streakBreakMaxCp        = (humanElo <= 1700) ? 60 : (humanElo <= 1800) ? 52 : 42;
    if (!testMode && limitStrength && humanElo <= 1850 && !obviousMove && !hasSlipCandidate
        && prevBestStreak >= 2)
    {
        for (int cpL : eligibleCp)
        {
            if (cpL >= streakBreakMinCp && cpL <= streakBreakMaxCp)
            {
                hasStreakBreakCandidate = true;
                break;
            }
        }
    }

    for (Stockfish::usize posIdx = 0; posIdx < eligibleIdx.size(); ++posIdx)
    {
        const Stockfish::usize idx    = eligibleIdx[posIdx];
        const int              cpLoss = eligibleCp[posIdx];
        const auto&            rm     = rootMoves[idx];

        const DecisionBreakdown breakdown = evaluate_move(pos, rm.pv[0], personality);
        const int               rmCp      = value_to_cp_safe(rm.score);
        const auto              feat =
          HumanStyleModel::extract_features(pos, rm.pv[0], rmCp, bestCp, breakdown);

        int rawBonus = breakdown.total();
        if (HumanStyleModel::has_trained_model(personality.type))
        {
            rawBonus = HumanStyleModel::style_bonus_cp(personality.type, feat);
            if (limitStrength && humanElo < 2900)
            {
                const int natElo = (personality.type == HumanBias::PersonalityType::GothamChess) ? 2400
                                 : (personality.type == HumanBias::PersonalityType::WittyAlien)  ? 2500
                                                                                                 : 2850;
                const int eloCp  = HumanStyleModel::elo_baseline_bonus_cp(humanElo, feat);
                const int gapPct = std::clamp((std::abs(natElo - humanElo) * 100) / 1400, 0, 55);
                rawBonus         = (rawBonus * (100 - gapPct) + eloCp * gapPct) / 100;
            }
        }
        else if (limitStrength && humanElo < 2900)
        {
            const int eloCp     = HumanStyleModel::elo_baseline_bonus_cp(humanElo, feat);
            const int eloWeight = std::clamp(20 + ((2900 - humanElo) * 30) / 1700, 15, 50);
            rawBonus            = (rawBonus * (100 - eloWeight) + eloCp * eloWeight) / 100;
        }

        int dampedBonus = (rawBonus * styleAuthorityPct) / 100;
        if (limitStrength && humanElo < 1650)
        {
            const int scalePct = std::clamp(50 + ((humanElo - 1200) * 50) / 450, 50, 100);
            dampedBonus        = (dampedBonus * scalePct) / 100;
        }

        // If a human slip rolled or breaking a 3+ non-obvious Best streak up to 1800 Elo,
        // steer selection cleanly into the target inaccuracy or Good/Excellent band.
        int slipAdjust = 0;
        if (hasSlipCandidate)
        {
            const bool inBand = (cpLoss >= slipMinLossCp && cpLoss <= slipMaxLossCp);
            slipAdjust        = inBand ? 1200 : -1200;
        }
        else if (hasStreakBreakCandidate)
        {
            const bool inGoodBand = (cpLoss >= streakBreakMinCp && cpLoss <= streakBreakMaxCp);
            slipAdjust            = inGoodBand ? 700 : (cpLoss < streakBreakMinCp ? -700 : -1200);
        }
        else if (softCloseGoodCp > 0 && !obviousMove && cpLoss >= 12 && cpLoss <= 46)
        {
            slipAdjust = softCloseGoodCp;
        }

        const int noise =
          (!testMode && jitterAmplitudeCp > 0)
            ? deterministic_jitter(baseSeed ^ std::uint64_t(rm.pv[0].raw()), jitterAmplitudeCp)
            : 0;
        const Stockfish::Value finalScore =
          Stockfish::Value(rmCp + dampedBonus + noise + slipAdjust);

        eligible.push_back(Eligible{idx, rm.score, cpLoss, breakdown, finalScore});
        candidates.push_back(
          HumanValidation::Candidate{rm.pv[0], rm.score, breakdown, finalScore, false});
    }

    if (eligible.size() <= 1)
    {
        if (!candidates.empty())
            candidates[0].selected = true;

        HumanValidation::record_decision(
          pos, stockfishBestMove, rootMoves[0].pv[0], bestScore, rootMoves[0].score,
          Stockfish::Value(candidates.empty() ? 0 : candidates[0].breakdown.total()), candidates,
          debug, testMode, personalityName);
        return;
    }

    // Stable-sort only the eligible subset by finalScore.
    std::stable_sort(eligible.begin(), eligible.end(), [](const Eligible& a, const Eligible& b) {
        return a.finalScore > b.finalScore;
    });

    auto reordered = rootMoves;
    for (Stockfish::usize k = 0; k < eligible.size(); ++k)
    {
        const Stockfish::usize targetPos = eligibleIdx[k];
        reordered[targetPos]             = rootMoves[eligible[k].idx];
    }

    rootMoves.swap(reordered);

    const Stockfish::Move  selectedMove           = rootMoves[0].pv[0];
    const Stockfish::Value selectedStockfishScore = rootMoves[0].score;
    const int              selectedCpLoss         = std::max(0, bestCp - value_to_cp_safe(selectedStockfishScore));
    if (!testMode && limitStrength)
    {
        int nextStreak = prevBestStreak;
        if (selectedCpLoss > 12)
            nextStreak = 0;
        else if (!obviousMove)
            nextStreak = prevBestStreak + 1;

        std::lock_guard<std::mutex> lk(g_streakMutex);
        g_sideStreak[sideIdx] = SideStreakState{curPly, prevBestStreak, nextStreak};
    }
    Stockfish::Value       selectedHumanBonus     = Stockfish::Value(0);

    for (HumanValidation::Candidate& c : candidates)
        if (c.move == selectedMove)
        {
            c.selected         = true;
            selectedHumanBonus = Stockfish::Value(c.breakdown.total());
            break;
        }

    assert(selectedCpLoss <= effectiveMarginCp);
    assert(selectedCpLoss <= effectiveMaxCp);

    HumanValidation::record_decision(pos, stockfishBestMove, selectedMove, bestScore,
                                     selectedStockfishScore, selectedHumanBonus, candidates, debug,
                                     testMode, personalityName);
}

}  // namespace HumanMovePreference
