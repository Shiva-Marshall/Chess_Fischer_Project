/*
  HumanFish space heuristic.
*/

#include "space.h"

#include <algorithm>

#include "common.h"

namespace HumanSpace {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int score = 0;

    const Stockfish::Color     us        = pos.side_to_move();
    const Stockfish::Color     them      = ~us;
    const Stockfish::Square    from      = move.from_sq();
    const Stockfish::Square    to        = move.to_sq();
    const Stockfish::PieceType movedType = HumanCommon::moved_type_after(pos, move);

    if (movedType == Stockfish::PAWN)
    {
        const int fromRank = Stockfish::relative_rank(us, from);
        const int toRank   = Stockfish::relative_rank(us, to);
        if (toRank > fromRank && toRank >= 3)
            score += 6 + 3 * (toRank - 3);
        if (HumanCommon::is_center(to))
            score += 10;
        else if (HumanCommon::is_extended_center(to))
            score += 6;
    }

    if (HumanCommon::is_extended_center(to))
        score += 5;

    const Stockfish::Bitboard occupancy = HumanCommon::post_move_occupancy(pos, move);
    const Stockfish::Bitboard attacks   = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);
    const Stockfish::Bitboard enemyMinorPieces =
      pos.pieces(them, Stockfish::KNIGHT) | pos.pieces(them, Stockfish::BISHOP);
    if (attacks & enemyMinorPieces)
        score += 8;

    const Stockfish::Bitboard center = Stockfish::square_bb(Stockfish::SQ_D4)
                                     | Stockfish::square_bb(Stockfish::SQ_E4)
                                     | Stockfish::square_bb(Stockfish::SQ_D5)
                                     | Stockfish::square_bb(Stockfish::SQ_E5);
    const int beforeControl = Stockfish::popcount(HumanCommon::attacks_by(pos, us, pos.pieces()) & center);
    const int afterControl  = Stockfish::popcount(HumanCommon::attacks_by_after_move(pos, move, occupancy) & center);
    if (afterControl > beforeControl)
        score += 3 * (afterControl - beforeControl);

    if (movedType == Stockfish::PAWN && Stockfish::file_of(to) >= Stockfish::FILE_C
        && Stockfish::file_of(to) <= Stockfish::FILE_F
        && HumanCommon::advancement(us, to) <= HumanCommon::advancement(us, from))
        score -= 8;

    score = score * personality.positionalTolerance / 100;
    if (pos.non_pawn_material() < 1800)
        score = score * personality.endgamePreference / 100;

    return std::clamp(score, -30, 40);
}

}  // namespace HumanSpace
