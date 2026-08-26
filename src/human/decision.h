/*
  HumanFish decision breakdown.

  This keeps each human-style root move preference term visible for tuning
  and debugging while computing the total on demand.
*/

#ifndef HUMAN_DECISION_H_INCLUDED
#define HUMAN_DECISION_H_INCLUDED

#include "human_bias.h"

namespace HumanMovePreference {

struct DecisionBreakdown {
    int development = 0;
    int initiative  = 0;
    int attack      = 0;
    int positional  = 0;
    int sacrifices  = 0;
    int kingSafety  = 0;
    int space       = 0;
    int tempo       = 0;
    int risk        = 0;

    void use_personality(const HumanBias::Personality& p) {
        developmentWeight = p.developmentWeight;
        initiativeWeight  = p.initiativeWeight;
        attackWeight      = p.attackWeight;
        positionalWeight  = p.positionalWeight;
        sacrificeWeight   = p.sacrificeWeight;
        kingSafetyWeight  = p.kingSafetyWeight;
        spaceWeight       = p.spaceWeight;
        tempoWeight       = p.tempoWeight;
        riskWeight        = p.riskWeight;
    }

    [[nodiscard]] int total() const {
        return (development * developmentWeight + initiative * initiativeWeight
                + attack * attackWeight + positional * positionalWeight
                + sacrifices * sacrificeWeight + kingSafety * kingSafetyWeight
                + space * spaceWeight + tempo * tempoWeight + risk * riskWeight)
             / 100;
    }

   private:
    int developmentWeight = 100;
    int initiativeWeight  = 100;
    int attackWeight      = 100;
    int positionalWeight  = 100;
    int sacrificeWeight   = 100;
    int kingSafetyWeight  = 100;
    int spaceWeight       = 100;
    int tempoWeight       = 100;
    int riskWeight        = 100;
};

}  // namespace HumanMovePreference

#endif  // #ifndef HUMAN_DECISION_H_INCLUDED
