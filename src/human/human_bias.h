
/*
  HumanBias module

  This module is currently a stub for future human-style evaluation terms.
*/

#ifndef HUMAN_BIAS_H_INCLUDED
#define HUMAN_BIAS_H_INCLUDED

#include "../position.h"
#include "../types.h"

using Stockfish::Value;

namespace HumanBias {

enum class PersonalityType {
    Balanced,
    Aggressive,
    Positional,
    Romantic,
    EndgameSpecialist,
    Pragmatic,
    GothamChess,
    MagnusCarlsen,
    WittyAlien
};

struct Personality {
    PersonalityType type = PersonalityType::Balanced;

    Stockfish::Value rerankMargin = Stockfish::Value(25);
    Stockfish::Value maxScoreLoss = Stockfish::Value(25);

    // Behavioral preferences as percentages; 100 means neutral.
    int willingnessToSacrifice = 100;
    int preferredComplexity    = 100;
    int preferredKingAttacks   = 100;
    int preferredInitiative    = 100;
    int positionalTolerance    = 100;
    int openingPreference      = 100;
    int endgamePreference      = 100;

    // Weights as percentages; 100 means "as-is".
    int developmentWeight   = 100;
    int attackWeight        = 100;
    int positionalWeight    = 100;
    int sacrificeWeight     = 100;
    int kingSafetyWeight    = 100;
    int tempoWeight         = 100;
    int riskWeight          = 100;
    int pieceActivityWeight = 100;
    int initiativeWeight    = 100;
    int kingAttackWeight    = 100;
    int spaceWeight         = 100;
    int compensationWeight  = 100;
};

Personality balanced_personality();
Personality aggressive_personality();
Personality positional_personality();
Personality romantic_personality();
Personality endgame_specialist_personality();
Personality pragmatic_personality();
Personality gotham_chess_personality();
Personality magnus_carlsen_personality();
Personality witty_alien_personality();

struct Features {
    int initiative    = 0;
    int kingAttack    = 0;
    int pieceActivity = 0;
    int compensation  = 0;
    int space         = 0;
};

Features extract_features(const Stockfish::Position& pos);

Value evaluate(const Stockfish::Position& pos, const Personality& personality);

inline Value evaluate(const Stockfish::Position& pos) {
    Personality p;
    return evaluate(pos, p);
}

std::string debug_features(const Stockfish::Position& pos);


}  // namespace HumanBias


#endif  // #ifndef HUMAN_BIAS_H_INCLUDED
