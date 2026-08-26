/*
  HumanFish space heuristic.
*/

#ifndef HUMAN_SPACE_H_INCLUDED
#define HUMAN_SPACE_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanSpace {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanSpace

#endif  // #ifndef HUMAN_SPACE_H_INCLUDED
