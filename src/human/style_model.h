/*
  HumanFish ML style model for player-cloned personalities (GothamChess, MagnusCarlsen, WittyAlien).

  Computes a shared 23-feature vector used identically during offline batch
  extraction (`humanextract`) and online root move reranking.
*/

#ifndef HUMAN_STYLE_MODEL_H_INCLUDED
#define HUMAN_STYLE_MODEL_H_INCLUDED

#include "../position.h"
#include "../types.h"
#include "decision.h"
#include "human_bias.h"

#include <array>
#include <string_view>

namespace HumanStyleModel {

constexpr Stockfish::usize FeatureCount = 23;

using FeatureVector = std::array<double, FeatureCount>;

const std::array<std::string_view, FeatureCount>& feature_names();

FeatureVector extract_features(const Stockfish::Position&                pos,
                               Stockfish::Move                           move,
                               int                                       sfScoreCp,
                               int                                       bestSfScoreCp,
                               const HumanMovePreference::DecisionBreakdown& breakdown);

bool has_trained_model(HumanBias::PersonalityType type);

// Returns an additive centipawn-equivalent human preference bonus derived from
// the conditional softmax model weights trained on player games.
int style_bonus_cp(HumanBias::PersonalityType type, const FeatureVector& features);

// Returns an additive centipawn human-tendency baseline learned across real
// human games at 1200, 1300, 1500, 1800, 2000, and 2100 Elo (piecewise interpolated).
int elo_baseline_bonus_cp(int humanElo, const FeatureVector& features);

}  // namespace HumanStyleModel

#endif  // #ifndef HUMAN_STYLE_MODEL_H_INCLUDED
