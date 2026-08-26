/*
  HumanFish feature extraction.
*/

#ifndef HUMAN_FEATURES_H_INCLUDED
#define HUMAN_FEATURES_H_INCLUDED

#include "decision.h"

namespace HumanFeatureExtraction {

struct HumanFeatures {
    float development = 0.0F;
    float initiative  = 0.0F;
    float attack      = 0.0F;
    float positional  = 0.0F;
    float sacrifice   = 0.0F;
    float kingSafety  = 0.0F;
    float space       = 0.0F;
    float tempo       = 0.0F;
    float risk        = 0.0F;
};

HumanFeatures extract_features(const HumanMovePreference::DecisionBreakdown& breakdown);

}  // namespace HumanFeatureExtraction

#endif  // #ifndef HUMAN_FEATURES_H_INCLUDED
