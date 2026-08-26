/*
  HumanFish positional heuristic.
*/

#include "positional.h"

#include <algorithm>

#include "../attacks.h"
#include "common.h"

namespace HumanPositional {

namespace {

bool enemy_pawn_attacks_square(const Stockfish::Position& pos,
                               Stockfish::Color           enemy,
                               Stockfish::Square          square) {
    return bool(pos.attackers_to(square) & pos.pieces(enemy, Stockfish::PAWN));
}

}  // namespace

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int score = 0;

    const Stockfish::Color     us        = pos.side_to_move();
    const Stockfish::Color     them      = ~us;
    const Stockfish::Square    to        = move.to_sq();
    const Stockfish::PieceType movedType = HumanCommon::moved_type_after(pos, move);
    const Stockfish::File      file      = Stockfish::file_of(to);
    const Stockfish::Bitboard  occupancy = HumanCommon::post_move_occupancy(pos, move);

    if ((movedType == Stockfish::KNIGHT || movedType == Stockfish::BISHOP)
        && HumanCommon::is_extended_center(to) && !enemy_pawn_attacks_square(pos, them, to))
        score += movedType == Stockfish::KNIGHT ? 14 : 10;

    if (movedType == Stockfish::BISHOP && HumanCommon::is_extended_center(to))
        score += 8;

    if (pos.count<Stockfish::BISHOP>(us) >= 2
        && (movedType == Stockfish::BISHOP || movedType == Stockfish::KNIGHT))
        score += 6;

    if (movedType == Stockfish::ROOK)
    {
        if (HumanCommon::open_file(pos, file))
            score += 12;
        else if (HumanCommon::semi_open_file_for(pos, us, file))
            score += 7;

        if (Stockfish::relative_rank(us, to) == 6)
            score += 14;

        Stockfish::Bitboard rooks = pos.pieces(us, Stockfish::ROOK);
        rooks &= ~Stockfish::square_bb(move.from_sq());
        rooks |= Stockfish::square_bb(to);
        Stockfish::Bitboard otherRooks = rooks & ~Stockfish::square_bb(to);
        while (otherRooks)
        {
            const Stockfish::Square r = Stockfish::pop_lsb(otherRooks);
            if ((Stockfish::file_of(r) == file || Stockfish::rank_of(r) == Stockfish::rank_of(to))
                && !(Stockfish::Attacks::between_bb(r, to) & occupancy))
            {
                score += 8;
                break;
            }
        }
    }

    if (HumanCommon::is_center(to))
        score += 8;

    const Stockfish::Bitboard defended =
      HumanCommon::attacks_by(pos, us, occupancy) & Stockfish::square_bb(to);
    if (defended)
        score += 6;

    const Stockfish::Bitboard center = Stockfish::square_bb(Stockfish::SQ_D4)
                                     | Stockfish::square_bb(Stockfish::SQ_E4)
                                     | Stockfish::square_bb(Stockfish::SQ_D5)
                                     | Stockfish::square_bb(Stockfish::SQ_E5);
    const int beforeControl = Stockfish::popcount(HumanCommon::attacks_by(pos, us, pos.pieces()) & center);
    const int afterControl  = Stockfish::popcount(HumanCommon::attacks_by_after_move(pos, move, occupancy) & center);
    if (afterControl > beforeControl)
        score += 4 * (afterControl - beforeControl);

    if (Stockfish::relative_rank(us, to) >= 4 && !defended
        && (movedType == Stockfish::KNIGHT || movedType == Stockfish::BISHOP
            || movedType == Stockfish::ROOK))
        score -= 12;

    score = score * personality.positionalTolerance / 100;
    if (pos.non_pawn_material() < 1800)
        score = score * personality.endgamePreference / 100;

    return std::clamp(score, -40, 50);
}

}  // namespace HumanPositional
