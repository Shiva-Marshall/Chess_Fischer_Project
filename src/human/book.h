/*
  HumanFish Polyglot opening-book interface.

  The book is only a root move source for Human Style openings. It does not
  alter search, NNUE, evaluation, move generation, or the transposition table.
*/

#ifndef HUMAN_BOOK_H_INCLUDED
#define HUMAN_BOOK_H_INCLUDED

#include <string>

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanBook {

void set_binary_directory(const std::string& dir);
void set_book_path(const std::string& path);

bool probe(const Stockfish::Position&    pos,
           const HumanBias::Personality& personality,
           bool                          variety,
           int                           humanElo,
           bool                          limitStrength,
           Stockfish::Move&              result);

inline bool probe(const Stockfish::Position&    pos,
                  const HumanBias::Personality& personality,
                  Stockfish::Move&              result) {
    return probe(pos, personality, false, 3000, false, result);
}

int last_weight();

}  // namespace HumanBook

#endif  // #ifndef HUMAN_BOOK_H_INCLUDED
