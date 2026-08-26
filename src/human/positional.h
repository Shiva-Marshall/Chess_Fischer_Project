/*
  HumanFish positional heuristic.
*/

#ifndef HUMAN_POSITIONAL_H_INCLUDED
#define HUMAN_POSITIONAL_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanPositional {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanPositional

#endif  // #ifndef HUMAN_POSITIONAL_H_INCLUDED
