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

// Empirical conditional softmax weights trained on ~25k positions per Elo band (168k total)
struct EloBandModel {
    int           elo;
    FeatureVector weights;
};

constexpr std::array<EloBandModel, 6> EloModels = {{
  {1200, {0.7899, 2.3784, 1.5815, 0.2575, 0.9397, 0.3375, 0.1314, 1.8501, 0.7630, -2.9593, 1.3984, 0.5699, 0.0226, -0.2304, 0.0018, 1.6318, 0.0000, -0.1001, -0.0487, 0.0498, 0.0000, -0.0363, 0.5134}},
  {1300, {0.7632, 2.3762, 1.7997, 0.1297, 0.8598, 0.2359, 0.1810, 1.8733, 0.7050, -2.7480, 1.4763, 0.4316, 0.2130, -0.2228, -0.0473, 1.5693, 0.0000, -0.1609, -0.1879, 0.3445, 0.0000, -0.1890, 0.4093}},
  {1500, {0.8405, 2.4990, 1.4797, 0.4062, 0.9256, 0.3984, 0.2267, 2.0332, 0.8601, -2.9290, 1.3769, 0.5415, -0.0575, -0.3377, -0.0627, 1.5867, 0.0000, -0.1074, -0.0222, 0.0490, 0.0000, -0.2030, 0.3951}},
  {1800, {0.9873, 2.4841, 1.5809, 0.0986, 1.1070, 0.2802, -0.2159, 2.1039, 0.4983, -2.7245, 1.3114, 0.4979, -0.4147, -0.3792, -0.0738, 1.7650, -0.0013, -0.0573, -0.0004, 0.1398, 0.0000, -0.1382, 0.5290}},
  {2000, {1.0152, 2.6052, 1.3842, 0.3081, 1.0813, 0.3086, -0.0449, 1.9895, 0.4416, -2.5877, 1.2732, 0.4992, -0.0479, -0.2752, 0.0040, 1.8047, 0.0000, -0.1175, -0.0059, 0.1093, 0.0000, -0.1503, 0.5935}},
  {2100, {1.0316, 2.4820, 1.2771, -0.0054, 1.2349, 0.3446, -0.0447, 1.9790, 0.8456, -2.4889, 1.2448, 0.4467, -0.3506, -0.4852, -0.0351, 1.8624, 0.0000, -0.0354, -0.0860, 0.0568, 0.0000, -0.0364, 0.4901}},
}};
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

int elo_baseline_bonus_cp(int humanElo, const FeatureVector& features) {
    if (humanElo >= 2900)
        return 0;

    const int clampedElo = std::clamp(humanElo, EloModels.front().elo, EloModels.back().elo);
    Stockfish::usize lo = 0;
    Stockfish::usize hi = 0;
    double           t  = 0.0;

    for (Stockfish::usize i = 0; i + 1 < EloModels.size(); ++i)
    {
        if (clampedElo >= EloModels[i].elo && clampedElo <= EloModels[i + 1].elo)
        {
            lo       = i;
            hi       = i + 1;
            const int span = std::max(1, EloModels[hi].elo - EloModels[lo].elo);
            t              = double(clampedElo - EloModels[lo].elo) / double(span);
            break;
        }
    }

    const FeatureVector& wLo = EloModels[lo].weights;
    const FeatureVector& wHi = EloModels[hi].weights;

    const double w0         = wLo[0] + t * (wHi[0] - wLo[0]);
    double       styleLogit = 0.0;
    for (Stockfish::usize i = 1; i < FeatureCount; ++i)
    {
        const double wi = wLo[i] + t * (wHi[i] - wLo[i]);
        styleLogit += wi * features[i];
    }

    const double sfScale = std::max(0.70, w0);
    // Taper above 2100 smoothly toward 0 at 2900
    double ratingScale = 1.0;
    if (humanElo > 2100)
        ratingScale = std::clamp(double(2900 - humanElo) / 800.0, 0.0, 1.0);

    const int cp = int(std::lround((100.0 * styleLogit / sfScale) * ratingScale));
    return std::clamp(cp, -135, 155);
}

}  // namespace HumanStyleModel
