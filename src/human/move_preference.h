/*
  HumanFish move preference module.

  This module reranks root moves inside a Stockfish score margin using
  human-style preference terms. It does not modify search, NNUE, or evaluation.
*/

#ifndef HUMAN_MOVE_PREFERENCE_H_INCLUDED
#define HUMAN_MOVE_PREFERENCE_H_INCLUDED

#include "../position.h"
#include "../search.h"
#include "../types.h"
#include "decision.h"
#include "human_bias.h"

namespace HumanMovePreference {

struct MovePreference {
    Stockfish::Move   move           = Stockfish::Move::none();
    Stockfish::Value  stockfishScore = Stockfish::Value(0);
    DecisionBreakdown breakdown;
    Stockfish::Value  finalScore     = Stockfish::Value(0);
};

// Evaluate a single candidate move with human preference terms.
DecisionBreakdown evaluate_move(const Stockfish::Position&    pos,
                                Stockfish::Move               move,
                                const HumanBias::Personality& personality);

// Rerank only root moves within the personality's Stockfish score margin.
void rerank_root_moves(std::vector<Stockfish::Search::RootMove>& rootMoves,
                       const Stockfish::Position&                pos,
                       const HumanBias::Personality&             personality,
                       bool                                      debug,
                       bool                                      testMode,
                       const char*                               personalityName,
                       int                                       humanElo      = 3000,
                       bool                                      limitStrength = false,
                       bool                                      variety       = false);

}  // namespace HumanMovePreference

#endif  // #ifndef HUMAN_MOVE_PREFERENCE_H_INCLUDED
