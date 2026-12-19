/*
  HumanFish ML style model for player-cloned personalities.
*/

#include "style_model.h"

#include <algorithm>
#include <cmath>

namespace HumanStyleModel {
namespace {

constexpr std::array<std::string_view, FeatureCount> Names = {
  "sfDiff",           "development",      "initiative",       "attack",
  "positional",       "sacrifice",        "kingSafety",       "space",
  "tempo",            "risk",             "isCapture",        "givesCheck",
  "isQueenTrade",     "isMinorTrade",     "isPawnPush",       "isCastle",
  "isEndgame",        "isQueenMove",      "isKingMove",       "endgameKingMove",
  "endgameQueenTrade","middlegameAttack", "middlegameSacrifice"};

// Initial priors; replaced automatically after training on 10k+ games via train_personality.py.
// Weight[0] corresponds to sfDiff (in pawns, <= 0). Remaining weights bias style among candidates.
// TRAINED_WEIGHTS_BEGIN
constexpr FeatureVector GothamWeights = {
  1.2946, 1.8445, 1.6729, 0.0461, 0.8466, 0.0987, 0.4514, 1.7049, 0.3940, -1.9106, 0.9666, 0.3982, -0.0256, -0.4124, 0.1167, 1.2923, -0.0000, -0.0777, 0.1675, -0.0199, 0.0000, 0.0854, 0.4093};

constexpr FeatureVector MagnusWeights = {
  1.9759, 2.0835, 1.8404, -0.0961, 0.9542, -0.0814, 0.1192, 2.0164, 0.2880, -1.2565, 0.9116, 0.2224, 0.3069, -0.2061, 0.2870, 1.8079, 0.0000, -0.1327, 0.0848, 0.0625, 0.0000, -0.1681, 0.1004};

constexpr FeatureVector WittyAlienWeights = {
  0.8493, 1.9909, 1.2323, 0.4682, 1.4775, 0.0653, 0.4537, 2.2428, 0.2131, -2.0883, 1.0492, 0.7030, -0.8035, -0.4734, -0.0888, 1.4493, -0.0003, -0.1946, -0.0063, -0.4583, 0.0000, 0.5697, 0.3483};
// TRAINED_WEIGHTS_END

}  // namespace

const std::array<std::string_view, FeatureCount>& feature_names() { return Names; }

FeatureVector extract_features(const Stockfish::Position&                    pos,
                               Stockfish::Move                               move,
                               int                                           sfScoreCp,
                               int                                           bestSfScoreCp,
                               const HumanMovePreference::DecisionBreakdown& breakdown) {
    FeatureVector f{};

    const Stockfish::Square    from      = move.from_sq();
    const Stockfish::Square    to        = move.to_sq();
    const Stockfish::PieceType movedType = Stockfish::type_of(pos.piece_on(from));
    const bool                 capture   = pos.capture_stage(move);
    const Stockfish::PieceType capType =
      move.type_of() == Stockfish::EN_PASSANT ? Stockfish::PAWN
      : capture                               ? Stockfish::type_of(pos.piece_on(to))
                                              : Stockfish::NO_PIECE_TYPE;

    const double isEndgame = pos.non_pawn_material() < 1800 ? 1.0 : 0.0;
    const double isQueenTrade =
      (movedType == Stockfish::QUEEN && capType == Stockfish::QUEEN) ? 1.0 : 0.0;
    const double isMinorTrade =
      ((movedType == Stockfish::KNIGHT || movedType == Stockfish::BISHOP)
       && (capType == Stockfish::KNIGHT || capType == Stockfish::BISHOP))
        ? 1.0
        : 0.0;
    const double isKingMove =
      (movedType == Stockfish::KING && move.type_of() != Stockfish::CASTLING) ? 1.0 : 0.0;

    f[0]  = std::clamp(double(sfScoreCp - bestSfScoreCp) / 100.0, -5.0, 0.0);
    f[1]  = double(breakdown.development) / 100.0;
    f[2]  = double(breakdown.initiative) / 100.0;
    f[3]  = double(breakdown.attack) / 100.0;
    f[4]  = double(breakdown.positional) / 100.0;
    f[5]  = double(breakdown.sacrifices) / 100.0;
    f[6]  = double(breakdown.kingSafety) / 100.0;
    f[7]  = double(breakdown.space) / 100.0;
    f[8]  = double(breakdown.tempo) / 100.0;
    f[9]  = double(breakdown.risk) / 100.0;
    f[10] = capture ? 1.0 : 0.0;
    f[11] = pos.gives_check(move) ? 1.0 : 0.0;
    f[12] = isQueenTrade;
    f[13] = isMinorTrade;
    f[14] = (movedType == Stockfish::PAWN && !capture) ? 1.0 : 0.0;
    f[15] = (move.type_of() == Stockfish::CASTLING) ? 1.0 : 0.0;
    f[16] = isEndgame;
    f[17] = (movedType == Stockfish::QUEEN) ? 1.0 : 0.0;
    f[18] = isKingMove;
    f[19] = isEndgame * isKingMove;
    f[20] = isEndgame * isQueenTrade;
    f[21] = (1.0 - isEndgame) * f[3];
    f[22] = (1.0 - isEndgame) * f[5];

    return f;
}

bool has_trained_model(HumanBias::PersonalityType type) {
    return type == HumanBias::PersonalityType::GothamChess
        || type == HumanBias::PersonalityType::MagnusCarlsen
        || type == HumanBias::PersonalityType::WittyAlien;
}

int style_bonus_cp(HumanBias::PersonalityType type, const FeatureVector& features) {
    if (!has_trained_model(type))
        return 0;

    const FeatureVector& w =
      (type == HumanBias::PersonalityType::GothamChess) ? GothamWeights
      : (type == HumanBias::PersonalityType::WittyAlien) ? WittyAlienWeights
                                                          : MagnusWeights;

    // Convert learned logit style weights (indices 1..N-1) into centipawn-equivalent
    // preference offsets relative to the learned Stockfish-diff weight w[0].
    double styleLogit = 0.0;
    for (Stockfish::usize i = 1; i < FeatureCount; ++i)
        styleLogit += w[i] * features[i];

    const double sfScale = std::max(0.75, w[0]);
    double       cpD     = 100.0 * styleLogit / sfScale;
    if (type == HumanBias::PersonalityType::WittyAlien)
    {
        // Amplify middlegame sacrificial & king-attack compensation and relieve
        // part of the generic blitz risk penalty when making genuine SEE sacrifices.
        const double isMg    = 1.0 - features[16];
        const double sacComp = std::max(0.0, features[5]) * 95.0
                             + std::max(0.0, features[22]) * 75.0
                             + std::max(0.0, features[21]) * 35.0;
        const double riskRelief =
          (features[5] > 0.05 && w[9] < 0.0) ? (-w[9] * features[9] * 65.0 / sfScale) : 0.0;
        cpD += isMg * sacComp + riskRelief;
        return int(std::lround(std::clamp(cpD, -140.0, 240.0)));
    }
    const int cp = int(std::lround(cpD));
    return std::clamp(cp, -160, 180);
}

}  // namespace HumanStyleModel
