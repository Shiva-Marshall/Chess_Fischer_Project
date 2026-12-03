/*
  HumanFish sacrifice heuristic.
*/

#include "sacrifice.h"

#include <algorithm>

#include "common.h"

namespace HumanSacrifice {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    const Stockfish::Piece     moved = pos.piece_on(move.from_sq());
    const Stockfish::Color     us    = pos.side_to_move();
    const Stockfish::PieceType capturedType =
      move.type_of() == Stockfish::EN_PASSANT ? Stockfish::PAWN
      : pos.capture_stage(move)               ? Stockfish::type_of(pos.piece_on(move.to_sq()))
                                              : Stockfish::NO_PIECE_TYPE;
    const Stockfish::PieceType movedType     = HumanCommon::moved_type_after(pos, move);
    const Stockfish::Bitboard  occupancy     = HumanCommon::post_move_occupancy(pos, move);
    const bool squareAttacked =
      bool(HumanCommon::attacks_by(pos, ~us, occupancy) & Stockfish::square_bb(move.to_sq()));

    // Non-captures only count as sacrifices if the destination is attacked.
    if (!pos.capture_stage(move) && !squareAttacked)
        return 0;

    // A move is only a sacrifice if it actually loses material on the destination
    // square according to Static Exchange Evaluation (e.g. Bxh7+, Nxf7, Rxc3,
    // or a gambit pawn push onto an attacked undefended square).
    if (pos.see_ge(move, -20))
        return 0;

    const int pressureGain =
      HumanCommon::enemy_king_pressure_after(pos, move) - HumanCommon::enemy_king_pressure(pos, us);
    const bool opensKingFile =
      HumanCommon::king_file_pressure_after(pos, move) > HumanCommon::king_file_pressure(pos, us);
    const bool givesCheck = pos.gives_check(move);

    const Stockfish::Bitboard attacks = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);
    const bool                forksOrHitsMajor =
      bool(attacks & pos.pieces(~us, Stockfish::QUEEN, Stockfish::ROOK));

    int       score          = 0;
    const int acceptableLoss = 90 + personality.willingnessToSacrifice * 2;

    if (!pos.see_ge(move, -acceptableLoss))
        score -= 95;
    else if (!pos.see_ge(move, -(acceptableLoss * 2) / 3))
        score -= (givesCheck || pressureGain > 0 || opensKingFile) ? 12 : 45;
    else if (!pos.see_ge(move, -acceptableLoss / 3))
        score -= (givesCheck || pressureGain > 0 || opensKingFile) ? 0 : 18;

    // Classic exchange/piece/pawn sacrifice motifs
    if (Stockfish::type_of(moved) == Stockfish::ROOK
        && (capturedType == Stockfish::KNIGHT || capturedType == Stockfish::BISHOP))
        score += 36;  // Exchange sacrifice
    else if (Stockfish::type_of(moved) == Stockfish::PAWN)
        score += 22;  // Pawn gambit / line-opening sac
    else
        score += 26;

    if (givesCheck)
        score += 36;

    if (pressureGain > 0)
        score += 22 * pressureGain;

    if (opensKingFile)
        score += 22;

    // Reward sacrifices near the enemy king zone directly (e.g. Bxh7+, Nxf7, Nxg5)
    const Stockfish::Square enemyKing = pos.square<Stockfish::KING>(~us);
    if (HumanCommon::king_zone(enemyKing) & Stockfish::square_bb(move.to_sq()))
        score += 24;

    const bool developsMinor =
      (Stockfish::type_of(moved) == Stockfish::KNIGHT || Stockfish::type_of(moved) == Stockfish::BISHOP)
      && (us == Stockfish::WHITE ? Stockfish::rank_of(move.from_sq()) <= 1
                                 : Stockfish::rank_of(move.from_sq()) >= 6);
    if (developsMinor)
        score += 16;

    if (forksOrHitsMajor)
        score += 24;

    score = score * personality.willingnessToSacrifice / 100;
    score = score * (50 + personality.preferredKingAttacks) / 150;

    if (score > 0 && !pos.see_ge(move, -acceptableLoss))
        score = -70;

    return std::clamp(score, -120, 180);
}

}  // namespace HumanSacrifice
