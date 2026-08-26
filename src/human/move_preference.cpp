/*
  HumanFish move preference module

  Root move reranking only. This module does not affect Stockfish search,
  NNUE, transposition tables, move generation, or evaluation.
*/

#include "development.h"
#include "initiative.h"
#include "attack.h"
#include "king_safety.h"
#include "move_preference.h"
#include "positional.h"
#include "risk.h"
#include "sacrifice.h"
#include "space.h"
#include "tempo.h"
#include "validation.h"

#include <cassert>

namespace HumanMovePreference {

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
                       const char*                               personalityName) {

    if (rootMoves.empty())
        return;

    const Stockfish::Value bestScore = rootMoves[0].score;
    const Stockfish::Move  stockfishBestMove = rootMoves[0].pv[0];

    // Determine eligible subset based on Stockfish score window.
    std::vector<Stockfish::usize> eligibleIdx;
    eligibleIdx.reserve(rootMoves.size());

    for (Stockfish::usize i = 0; i < rootMoves.size(); ++i)
    {
        // rootMoves are sorted by Stockfish score descending.
        // Eligibility condition (bestScore - moveScore <= margin)
        const Stockfish::Value scoreLoss = bestScore - rootMoves[i].score;
        if (scoreLoss <= personality.rerankMargin && scoreLoss <= personality.maxScoreLoss)
            eligibleIdx.push_back(i);
        else
            break;  // further moves have even lower score
    }

    // Compute finalScore for eligible moves without modifying stockfishScore.
    // Final score is stockfishScore + Value(breakdown.total()).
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
        const Stockfish::Value  humanBonus = Stockfish::Value(breakdown.total());
        const Stockfish::Value  finalScore = rm.score + humanBonus;

        eligible.push_back(Eligible{idx, rm.score, breakdown, finalScore});
        candidates.push_back(
          HumanValidation::Candidate{rm.pv[0], rm.score, breakdown, finalScore, false});
    }

    if (eligible.size() <= 1)
    {
        if (!candidates.empty())
            candidates[0].selected = true;

        HumanValidation::record_decision(pos, stockfishBestMove, rootMoves[0].pv[0], bestScore,
                                         rootMoves[0].score, Stockfish::Value(candidates.empty()
                                                                                ? 0
                                                                                : candidates[0].breakdown.total()),
                                         candidates, debug, testMode, personalityName);
        return;
    }

    // Stable-sort only the eligible subset by finalScore.
    std::stable_sort(eligible.begin(), eligible.end(), [](const Eligible& a, const Eligible& b) {
        return a.finalScore > b.finalScore;
    });

    // Apply reordered eligible subset back into rootMoves positions.
    // We only change the relative ordering among eligible indices.
    // Map eligibleIdx positions to the reordered sequence.
    // Because eligibleIdx are already contiguous at the front (due to break),
    // this results in a stable move reordering within that window.

    // Create a temporary copy of rootMoves for the affected range.
    auto reordered = rootMoves;

    for (Stockfish::usize k = 0; k < eligible.size(); ++k)
    {
        const Stockfish::usize targetPos = eligibleIdx[k];
        reordered[targetPos]             = rootMoves[eligible[k].idx];
    }

    rootMoves.swap(reordered);

    const Stockfish::Move  selectedMove = rootMoves[0].pv[0];
    const Stockfish::Value selectedStockfishScore = rootMoves[0].score;
    Stockfish::Value       selectedHumanBonus = Stockfish::Value(0);

    for (HumanValidation::Candidate& c : candidates)
        if (c.move == selectedMove)
        {
            c.selected         = true;
            selectedHumanBonus = Stockfish::Value(c.breakdown.total());
            break;
        }

    assert(bestScore - selectedStockfishScore <= personality.rerankMargin);
    assert(bestScore - selectedStockfishScore <= personality.maxScoreLoss);

    HumanValidation::record_decision(pos, stockfishBestMove, selectedMove, bestScore,
                                     selectedStockfishScore, selectedHumanBonus, candidates, debug,
                                     testMode, personalityName);
}


}  // namespace HumanMovePreference
