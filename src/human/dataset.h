/*
  HumanFish training dataset exporter.

  Export-only support for learning human move preferences from game data.
  This module does not search and does not modify engine behavior.
*/

#ifndef HUMAN_DATASET_H_INCLUDED
#define HUMAN_DATASET_H_INCLUDED

#include <string>
#include <vector>

#include "../position.h"
#include "../types.h"
#include "human_bias.h"

namespace HumanDataset {

void set_output_path(const std::string& path);
void set_personality_name(const std::string& name);

void export_position(const Stockfish::Position&    pos,
                     const std::vector<Stockfish::Move>& legalMoves,
                     Stockfish::Move               humanMove,
                     const HumanBias::Personality& personality);

}  // namespace HumanDataset

#endif  // #ifndef HUMAN_DATASET_H_INCLUDED
