/*
  HumanFish king safety heuristic.
*/

#ifndef HUMAN_KING_SAFETY_H_INCLUDED
#define HUMAN_KING_SAFETY_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanKingSafety {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanKingSafety

#endif  // #ifndef HUMAN_KING_SAFETY_H_INCLUDED
