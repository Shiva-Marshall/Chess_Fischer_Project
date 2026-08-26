/*
  HumanFish initiative heuristic.
*/

#include "initiative.h"

#include <algorithm>

#include "common.h"

namespace HumanInitiative {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int score = 0;

    const Stockfish::Color us   = pos.side_to_move();
    const Stockfish::Color them = ~us;
    if (pos.gives_check(move))
        score += 22;

    const Stockfish::Bitboard occupancy    = HumanCommon::post_move_occupancy(pos, move);
    const Stockfish::Bitboard movedAttacks = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);
    const Stockfish::Bitboard enemyTargets  = movedAttacks & pos.pieces(them);
    const Stockfish::Bitboard enemyDefense  = HumanCommon::attacks_by(pos, them, occupancy);
    const int                 attacked      = Stockfish::popcount(enemyTargets);

    if (attacked > 0)
        score += 8 + 4 * attacked;

    if (enemyTargets & pos.pieces(them, Stockfish::QUEEN))
        score += 18;
    else if (enemyTargets & pos.pieces(them, Stockfish::ROOK))
        score += 12;

    Stockfish::Bitboard hanging = enemyTargets & ~enemyDefense;
    if (hanging)
        score += 14 + 4 * Stockfish::popcount(hanging);

    const int pressureGain =
      HumanCommon::enemy_king_pressure_after(pos, move) - HumanCommon::enemy_king_pressure(pos, us);
    if (pressureGain > 0)
        score += 7 * pressureGain;

    if (HumanCommon::safe_capture(pos, move))
        score += 12;
    else if (pos.capture_stage(move) && pos.see_ge(move, -50))
        score += 5;
    else if (pos.capture_stage(move))
        score -= 12;

    if (score == 0 && !HumanCommon::is_extended_center(move.to_sq()))
        score -= 6;

    score = score * personality.preferredInitiative / 100;

    return std::clamp(score, -40, 60);
}

}  // namespace HumanInitiative
