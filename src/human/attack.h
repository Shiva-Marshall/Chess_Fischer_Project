/*
  HumanFish attack heuristic.
*/

#ifndef HUMAN_ATTACK_H_INCLUDED
#define HUMAN_ATTACK_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanAttack {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality);

}  // namespace HumanAttack

#endif  // #ifndef HUMAN_ATTACK_H_INCLUDED
