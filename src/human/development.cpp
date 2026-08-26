/*
  HumanFish development heuristic.
*/

#include "development.h"

#include <algorithm>

#include "common.h"

namespace HumanDevelopment {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    int score = 0;

    if (!HumanCommon::valid_move(pos, move))
        return 0;

    const Stockfish::Square from = move.from_sq();
    const Stockfish::Square to   = move.to_sq();

    const Stockfish::Piece movedPiece = pos.piece_on(from);

    auto is_minor = [](Stockfish::Piece pc) {
        return Stockfish::type_of(pc) == Stockfish::KNIGHT
            || Stockfish::type_of(pc) == Stockfish::BISHOP;
    };

    const bool movedIsMinor = is_minor(movedPiece);
    const bool whitePiece   = pos.side_to_move() == Stockfish::WHITE;
    const int  fromRank     = Stockfish::rank_of(from);

    if (movedIsMinor)
    {
        const bool fromIsOriginal =
          whitePiece ? (fromRank == 0 || fromRank == 1) : (fromRank == 6 || fromRank == 7);
        if (fromIsOriginal)
            score += 16;
        else if (HumanCommon::advancement(pos.side_to_move(), from) >= 2
                 && !HumanCommon::is_extended_center(to))
            score -= 8;
    }

    if (move.type_of() == Stockfish::CASTLING)
        score += 18;

    if (to == Stockfish::SQ_D4 || to == Stockfish::SQ_E4 || to == Stockfish::SQ_D5
        || to == Stockfish::SQ_E5)
        score += 8;

    if (movedIsMinor && (Stockfish::file_of(to) == Stockfish::FILE_A
                         || Stockfish::file_of(to) == Stockfish::FILE_H))
        score -= 6;

    if (Stockfish::type_of(movedPiece) == Stockfish::QUEEN
        && pos.non_pawn_material(pos.side_to_move()) > 2500
        && !pos.gives_check(move))
        score -= 10;

    if (Stockfish::type_of(movedPiece) == Stockfish::ROOK)
    {
        Stockfish::Bitboard rooks = pos.pieces(pos.side_to_move(), Stockfish::ROOK);
        rooks &= ~(Stockfish::square_bb(from));
        rooks |= Stockfish::square_bb(to);

        for (Stockfish::File f = Stockfish::FILE_A; f <= Stockfish::FILE_H; ++f)
        {
            Stockfish::Bitboard mask = Stockfish::file_bb(f);
            if (Stockfish::popcount(rooks & mask) >= 2)
                score += 8;
        }
    }

    if (pos.non_pawn_material() > 5000)
        score = score * personality.openingPreference / 100;
    else if (pos.non_pawn_material() < 1800)
        score = score * (200 - personality.endgamePreference) / 100;

    return std::clamp(score, -20, 30);
}

}  // namespace HumanDevelopment
