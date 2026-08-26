/*
  HumanFish Polyglot opening-book interface.

  The book is only a root move source for Human Style openings. It does not
  alter search, NNUE, evaluation, move generation, or the transposition table.
*/

#ifndef HUMAN_BOOK_H_INCLUDED
#define HUMAN_BOOK_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanBook {

bool probe(const Stockfish::Position&    pos,
           const HumanBias::Personality& personality,
           Stockfish::Move&              result);

int last_weight();

}  // namespace HumanBook

#endif  // #ifndef HUMAN_BOOK_H_INCLUDED
