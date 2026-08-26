/*
  HumanFish tempo heuristic.
*/

#ifndef HUMAN_TEMPO_H_INCLUDED
#define HUMAN_TEMPO_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanTempo {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanTempo

#endif  // #ifndef HUMAN_TEMPO_H_INCLUDED
