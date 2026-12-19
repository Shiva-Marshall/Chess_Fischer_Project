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

namespace HumanMovePreference {

namespace {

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

    // Calibrated human margin & realistic inaccuracy model:
    // Lower Elo widens tolerance, increases human evaluation noise, and occasionally
    // triggers a human-like inaccuracy (still avoiding forced mates/catastrophic blunders).
    Stockfish::Value effectiveMargin  = personality.rerankMargin;
    Stockfish::Value effectiveMaxLoss = personality.maxScoreLoss;
    int              jitterAmplitude  = 0;
    bool             humanSlip        = false;

    static std::atomic<std::uint64_t> callCounter{0};
    const std::uint64_t               baseSeed =
      pos.key()
      ^ (variety && !testMode
           ? (std::uint64_t(Stockfish::now()) ^ (++callCounter * 0x9e3779b97f4a7c15ULL))
           : 0ULL);

    if (limitStrength && humanElo < 2900)
    {
        const int eloGap = std::clamp(2900 - humanElo, 0, 1700);
        // Base tolerance & evaluation noise scale smoothly with Elo gap.
        int extraMargin = (eloGap * eloGap) / 7500;
        jitterAmplitude = std::clamp((eloGap * 13) / 100 - 15, 0, 220);

        const bool isSolidOrClone =
          (personality.type == HumanBias::PersonalityType::Positional
           || personality.type == HumanBias::PersonalityType::EndgameSpecialist
           || personality.type == HumanBias::PersonalityType::Pragmatic
           || personality.type == HumanBias::PersonalityType::GothamChess
           || personality.type == HumanBias::PersonalityType::MagnusCarlsen);

        if (isSolidOrClone && humanElo < 2700)
        {
            const int solidScale = std::clamp((2700 - humanElo) * 100 / 900, 0, 100);
            jitterAmplitude += (jitterAmplitude * 15 * solidScale) / 10000;
        }

        const int lowEloBoost = std::max(0, 1700 - humanElo);  // 0 at >=1700, 500 at 1200
        if (lowEloBoost > 0)
        {
            extraMargin += (lowEloBoost * lowEloBoost) / 750;  // +333 cp at 1200
            jitterAmplitude += (lowEloBoost * 105) / 100;      // +525 cp jitter at 1200
        }

        // Two-regime empirical human error model calibrated from 1200..2100 ACPL & blunder stats:
        // ~20-24% inaccuracy rate (~50-150 cp) + ~4.6-6.8% blunder rate (>=200 cp)
        if (!testMode)
        {
            const int u1400Boost = std::max(0, 1450 - humanElo);  // extra beginner tactical slips <1450
            int inaccPct   = std::clamp(13 + eloGap / 65 + lowEloBoost / 22, 6, 32);
            int blunderPct = std::clamp(2 + eloGap / 240 + u1400Boost / 28, 0, 18);
            if (isSolidOrClone && humanElo < 2700)
                inaccPct = std::min(34, inaccPct + 2);

            const int roll = std::abs(deterministic_jitter(baseSeed ^ 0x517cc1b727220a95ULL, 49)) * 2;
            if (roll < blunderPct)
            {
                humanSlip             = true;
                const int blunderDrop = 135 + eloGap / 7 + (lowEloBoost * 3) / 4;
                extraMargin += blunderDrop;
                jitterAmplitude += blunderDrop / 2;
            }
            else if (roll < blunderPct + inaccPct)
            {
                humanSlip           = true;
                const int inaccDrop = 60 + eloGap / 11 + lowEloBoost / 2;
                extraMargin += inaccDrop;
                jitterAmplitude += inaccDrop / 2;
            }
        }

        jitterAmplitude        = std::clamp(jitterAmplitude, 0, 950);
        const int minEloMargin = (eloGap * eloGap) / 5000 + (lowEloBoost * 3) / 4;
        effectiveMargin        = Stockfish::Value(std::max(int(effectiveMargin) + extraMargin, minEloMargin));
        effectiveMaxLoss       = Stockfish::Value(std::max(int(effectiveMaxLoss) + extraMargin, minEloMargin));
    }

    // Determine eligible subset based on Stockfish score window.
    std::vector<Stockfish::usize> eligibleIdx;
    eligibleIdx.reserve(rootMoves.size());

    for (Stockfish::usize i = 0; i < rootMoves.size(); ++i)
    {
        const Stockfish::Value score = rootMoves[i].score;
        if (score == -Stockfish::VALUE_INFINITE)
            break;

        if (bestIsWin && !Stockfish::is_win(score))
            break;
        if (!bestIsLoss && Stockfish::is_loss(score))
            break;

        // rootMoves are sorted by Stockfish score descending.
        const Stockfish::Value scoreLoss = bestScore - score;
        if (scoreLoss <= effectiveMargin && scoreLoss <= effectiveMaxLoss)
            eligibleIdx.push_back(i);
        else
            break;  // further moves have even lower score
    }

    // Compute finalScore for eligible moves without modifying stockfishScore.
    struct Eligible {
        Stockfish::usize  idx;
        Stockfish::Value  stockfishScore;
        DecisionBreakdown breakdown;
        Stockfish::Value  finalScore;
    };

    std::vector<Eligible> eligible;
    eligible.reserve(eligibleIdx.size());

    std::vector<HumanValidation::Candidate> candidates;
    candidates.reserve(eligibleIdx.size());

    for (Stockfish::usize idx : eligibleIdx)
    {
        const auto& rm = rootMoves[idx];

        const DecisionBreakdown breakdown = evaluate_move(pos, rm.pv[0], personality);
        const int               rmCp =
          Stockfish::is_win(rm.score)    ? 20000
          : Stockfish::is_loss(rm.score) ? -20000
                                         : Stockfish::UCIEngine::to_cp(rm.score, pos);
        const int               bestCp =
          Stockfish::is_win(bestScore)    ? 20000
          : Stockfish::is_loss(bestScore) ? -20000
                                          : Stockfish::UCIEngine::to_cp(bestScore, pos);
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
            // Blend core personality weights with the empirical Elo-band ML human baseline
            // so captures, trades, development, and positional judgment match real players at this Elo.
            const int eloCp     = HumanStyleModel::elo_baseline_bonus_cp(humanElo, feat);
            const int eloWeight = std::clamp(20 + ((2900 - humanElo) * 30) / 1700, 15, 50);
            rawBonus            = (rawBonus * (100 - eloWeight) + eloCp * eloWeight) / 100;
        }

        int dampedBonus = rawBonus;
        if (limitStrength && humanElo < 1650)
        {
            const int scalePct = std::clamp(50 + ((humanElo - 1200) * 50) / 450, 50, 100);
            dampedBonus        = (rawBonus * scalePct) / 100;
        }
        const Stockfish::Value  humanBonus = Stockfish::Value(humanSlip ? (dampedBonus / 2) : dampedBonus);
        const int               noise =
          (!testMode && jitterAmplitude > 0)
            ? deterministic_jitter(baseSeed ^ std::uint64_t(rm.pv[0].raw()), jitterAmplitude)
            : 0;
        const Stockfish::Value finalScore = rm.score + humanBonus + Stockfish::Value(noise);

        eligible.push_back(Eligible{idx, rm.score, breakdown, finalScore});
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
    Stockfish::Value       selectedHumanBonus     = Stockfish::Value(0);

    for (HumanValidation::Candidate& c : candidates)
        if (c.move == selectedMove)
        {
            c.selected         = true;
            selectedHumanBonus = Stockfish::Value(c.breakdown.total());
            break;
        }

    assert(bestScore - selectedStockfishScore <= effectiveMargin);
    assert(bestScore - selectedStockfishScore <= effectiveMaxLoss);

    HumanValidation::record_decision(pos, stockfishBestMove, selectedMove, bestScore,
                                     selectedStockfishScore, selectedHumanBonus, candidates, debug,
                                     testMode, personalityName);
}

}  // namespace HumanMovePreference
