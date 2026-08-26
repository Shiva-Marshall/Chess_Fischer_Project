/*
  HumanFish sacrifice heuristic.
*/

#ifndef HUMAN_SACRIFICE_H_INCLUDED
#define HUMAN_SACRIFICE_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanSacrifice {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanSacrifice

#endif  // #ifndef HUMAN_SACRIFICE_H_INCLUDED
