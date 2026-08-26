/*
  HumanFish risk heuristic.
*/

#ifndef HUMAN_RISK_H_INCLUDED
#define HUMAN_RISK_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanRisk {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanRisk

#endif  // #ifndef HUMAN_RISK_H_INCLUDED
