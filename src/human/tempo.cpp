/*
  HumanFish tempo heuristic.
*/

#include "tempo.h"

#include <algorithm>

#include "common.h"

namespace HumanTempo {

namespace {

bool develops_piece(const Stockfish::Position& pos, Stockfish::Move move) {
    const Stockfish::PieceType movedType = Stockfish::type_of(pos.piece_on(move.from_sq()));
    if (movedType != Stockfish::KNIGHT && movedType != Stockfish::BISHOP)
        return false;

    const int fromRank = Stockfish::rank_of(move.from_sq());
    return pos.side_to_move() == Stockfish::WHITE ? (fromRank == 0 || fromRank == 1)
                                                  : (fromRank == 6 || fromRank == 7);
}

}  // namespace

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int score = 0;

    const Stockfish::Color    them      = ~pos.side_to_move();
    const Stockfish::Bitboard occupancy = HumanCommon::post_move_occupancy(pos, move);
    const Stockfish::Bitboard attacks   = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);

    if (pos.gives_check(move))
        score += 18;

    if (attacks & pos.pieces(them, Stockfish::QUEEN, Stockfish::ROOK))
        score += (attacks & pos.pieces(them, Stockfish::QUEEN)) ? 18 : 12;

    if (develops_piece(pos, move) && (pos.gives_check(move) || (attacks & pos.pieces(them))))
        score += 14;

    if (HumanCommon::safe_capture(pos, move))
        score += 10;
    else if (pos.capture_stage(move) && !pos.see_ge(move, -50))
        score -= 16;

    if (Stockfish::popcount(attacks & pos.pieces(them)) >= 2)
        score += 8;

    if (score == 0 && Stockfish::type_of(pos.piece_on(move.from_sq())) == Stockfish::QUEEN
        && !HumanCommon::is_extended_center(move.to_sq()))
        score -= 8;

    score = score * personality.preferredInitiative / 100;

    return std::clamp(score, -30, 50);
}

}  // namespace HumanTempo
