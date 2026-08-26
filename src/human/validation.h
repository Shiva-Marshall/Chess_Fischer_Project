/*
  HumanFish validation and decision statistics.
*/

#ifndef HUMAN_VALIDATION_H_INCLUDED
#define HUMAN_VALIDATION_H_INCLUDED

#include <vector>

#include "../position.h"
#include "../types.h"
#include "decision.h"

namespace HumanValidation {

struct Candidate {
    Stockfish::Move                         move = Stockfish::Move::none();
    Stockfish::Value                        stockfishScore = Stockfish::Value(0);
    HumanMovePreference::DecisionBreakdown  breakdown;
    Stockfish::Value                        finalScore = Stockfish::Value(0);
    bool                                    selected = false;
};

void record_decision(const Stockfish::Position&      pos,
                     Stockfish::Move                 stockfishBest,
                     Stockfish::Move                 selected,
                     Stockfish::Value                stockfishBestScore,
                     Stockfish::Value                selectedStockfishScore,
                     Stockfish::Value                selectedHumanBonus,
                     const std::vector<Candidate>&   candidates,
                     bool                            debug,
                     bool                            testMode,
                     const char*                     personalityName);

void print_statistics();

}  // namespace HumanValidation

#endif  // #ifndef HUMAN_VALIDATION_H_INCLUDED
