/*
  HumanFish risk heuristic.
*/

#include "risk.h"

#include <algorithm>

#include "common.h"

namespace HumanRisk {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int complexity = 0;

    const Stockfish::Color     us        = pos.side_to_move();
    const Stockfish::Color     them      = ~us;
    const Stockfish::Square    to        = move.to_sq();
    const Stockfish::PieceType movedType = HumanCommon::moved_type_after(pos, move);
    const Stockfish::Bitboard  occupancy = HumanCommon::post_move_occupancy(pos, move);
    const Stockfish::Bitboard  attacks   = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);

    if (pos.gives_check(move))
        complexity += 12;
    if (Stockfish::popcount(attacks & pos.pieces(them)) >= 2)
        complexity += 12;

    if (HumanCommon::enemy_king_pressure_after(pos, move) > HumanCommon::enemy_king_pressure(pos, us))
        complexity += 10;

    if (pos.capture_stage(move) && !pos.see_ge(move, 0) && pos.see_ge(move, -100))
        complexity += 14;
    else if (pos.capture_stage(move) && !pos.see_ge(move, -100))
        complexity += 20;

    const bool ourKingSide   = Stockfish::file_of(pos.square<Stockfish::KING>(us)) >= Stockfish::FILE_E;
    const bool enemyKingSide = Stockfish::file_of(pos.square<Stockfish::KING>(them)) >= Stockfish::FILE_E;
    if (ourKingSide != enemyKingSide && HumanCommon::same_or_adjacent_file(Stockfish::file_of(to),
                                                                           Stockfish::file_of(pos.square<Stockfish::KING>(them))))
        complexity += 10;

    if (pos.non_pawn_material(us) != pos.non_pawn_material(them))
        complexity += 6;

    int score = complexity;
    if (pos.non_pawn_material(us) < pos.non_pawn_material(them)
        && HumanCommon::safe_capture(pos, move) && movedType >= Stockfish::ROOK)
        score -= 8;

    if (personality.preferredComplexity >= 100)
        score = complexity * personality.preferredComplexity / 100;
    else
        score = (100 - personality.preferredComplexity) / 3 - complexity;

    return std::clamp(score, -40, 60);
}

}  // namespace HumanRisk
