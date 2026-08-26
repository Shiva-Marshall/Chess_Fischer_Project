/*
  HumanFish feature extraction.
*/

#include "features.h"

namespace HumanFeatureExtraction {

HumanFeatures extract_features(const HumanMovePreference::DecisionBreakdown& breakdown) {
    HumanFeatures features;

    features.development = float(breakdown.development);
    features.initiative  = float(breakdown.initiative);
    features.attack      = float(breakdown.attack);
    features.positional  = float(breakdown.positional);
    features.sacrifice   = float(breakdown.sacrifices);
    features.kingSafety  = float(breakdown.kingSafety);
    features.space       = float(breakdown.space);
    features.tempo       = float(breakdown.tempo);
    features.risk        = float(breakdown.risk);

    return features;
}

}  // namespace HumanFeatureExtraction
