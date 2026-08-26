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

    const Stockfish::Piece     moved    = pos.piece_on(move.from_sq());
    const Stockfish::Color     us       = pos.side_to_move();
    const Stockfish::Piece     captured = pos.capture_stage(move) ? pos.piece_on(move.to_sq())
                                                                  : Stockfish::NO_PIECE;
    const Stockfish::PieceType movedType = HumanCommon::moved_type_after(pos, move);

    const int movedValue    = HumanCommon::piece_value(movedType);
    const int capturedValue = captured == Stockfish::NO_PIECE
                              ? 0
                              : HumanCommon::piece_value(Stockfish::type_of(captured));
    const bool materialInvestment = movedValue > capturedValue + 80;

    const Stockfish::Bitboard occupancy = HumanCommon::post_move_occupancy(pos, move);
    if (!pos.capture_stage(move)
        && !(HumanCommon::attacks_by(pos, ~us, occupancy) & Stockfish::square_bb(move.to_sq())))
        return 0;

    if (!materialInvestment)
        return 0;

    int score = 0;
    const int acceptableLoss = 80 + personality.willingnessToSacrifice * 2;
    if (!pos.see_ge(move, -acceptableLoss))
        score -= 90;
    else if (!pos.see_ge(move, -(acceptableLoss * 2) / 3))
        score -= 45;
    else if (!pos.see_ge(move, -acceptableLoss / 3))
        score -= 18;

    if (Stockfish::type_of(moved) == Stockfish::ROOK
        && Stockfish::type_of(captured) <= Stockfish::BISHOP)
        score += 30;
    else if (Stockfish::type_of(moved) == Stockfish::PAWN)
        score += 18;
    else
        score += 22;

    if (pos.gives_check(move))
        score += 30;

    const int pressureGain =
      HumanCommon::enemy_king_pressure_after(pos, move) - HumanCommon::enemy_king_pressure(pos, us);
    if (pressureGain > 0)
        score += 18 * pressureGain;

    if (HumanCommon::king_file_pressure_after(pos, move) > HumanCommon::king_file_pressure(pos, us))
        score += 18;

    const bool developsMinor =
      (Stockfish::type_of(moved) == Stockfish::KNIGHT || Stockfish::type_of(moved) == Stockfish::BISHOP)
      && (us == Stockfish::WHITE ? Stockfish::rank_of(move.from_sq()) <= 1
                                 : Stockfish::rank_of(move.from_sq()) >= 6);
    if (developsMinor)
        score += 16;

    const Stockfish::Bitboard attacks = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);
    if (attacks & pos.pieces(~us, Stockfish::QUEEN, Stockfish::ROOK))
        score += 22;

    score = score * personality.willingnessToSacrifice / 100;
    score = score * (50 + personality.preferredKingAttacks) / 150;

    if (score > 0 && !pos.see_ge(move, -acceptableLoss))
        score = -70;

    return std::clamp(score, -120, 150);
}

}  // namespace HumanSacrifice
