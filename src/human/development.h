/*
  HumanFish development heuristic.

  This module scores only development-related root move preferences.
*/

#ifndef HUMAN_DEVELOPMENT_H_INCLUDED
#define HUMAN_DEVELOPMENT_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanDevelopment {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanDevelopment

#endif  // #ifndef HUMAN_DEVELOPMENT_H_INCLUDED
