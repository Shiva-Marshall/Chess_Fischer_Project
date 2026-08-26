/*
  HumanFish initiative heuristic.

  This module scores only move-level initiative signals.
*/

#ifndef HUMAN_INITIATIVE_H_INCLUDED
#define HUMAN_INITIATIVE_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanInitiative {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanInitiative

#endif  // #ifndef HUMAN_INITIATIVE_H_INCLUDED
