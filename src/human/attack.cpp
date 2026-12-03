/*
  HumanFish attack heuristic.
*/

#include "attack.h"

#include <algorithm>

#include "../attacks.h"
#include "common.h"

namespace HumanAttack {

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int score = 0;

    const Stockfish::Color     us          = pos.side_to_move();
    const Stockfish::Color     them        = ~us;
    const Stockfish::Square    from        = move.from_sq();
    const Stockfish::Square    to          = move.to_sq();
    const Stockfish::Bitboard  occupancy   = HumanCommon::post_move_occupancy(pos, move);
    const Stockfish::Bitboard  attacks     = HumanCommon::moved_piece_attacks_after(pos, move, occupancy);
    const Stockfish::Bitboard  enemyPieces = attacks & pos.pieces(them);
    const int                  attacked    = Stockfish::popcount(enemyPieces);
    const Stockfish::PieceType movedType   = HumanCommon::moved_type_after(pos, move);

    if (attacked > 0)
        score += 10;
    if (attacked >= 2)
        score += 8 + 4 * (attacked - 2);

    const int pressureGain =
      HumanCommon::enemy_king_pressure_after(pos, move) - HumanCommon::enemy_king_pressure(pos, us);
    if (pressureGain > 0)
        score += 12 * pressureGain;

    const Stockfish::Square enemyKing = pos.square<Stockfish::KING>(them);
    const Stockfish::Square ourKing   = pos.square<Stockfish::KING>(us);
    const Stockfish::File   moveFile  = Stockfish::file_of(to);
    const Stockfish::File   kingFile  = Stockfish::file_of(enemyKing);

    if ((movedType == Stockfish::ROOK || movedType == Stockfish::QUEEN)
        && HumanCommon::same_or_adjacent_file(moveFile, kingFile)
        && HumanCommon::open_or_semi_open_file_for(pos, us, moveFile))
        score += HumanCommon::open_file(pos, moveFile) ? 20 : 12;

    if (HumanCommon::king_file_pressure_after(pos, move) > HumanCommon::king_file_pressure(pos, us))
        score += 14;

    if (movedType == Stockfish::ROOK && Stockfish::relative_rank(us, to) >= 2
        && (attacks & HumanCommon::king_zone(enemyKing)))
        score += 16;

    // Pawn storm toward the enemy king (especially strong on opposite wings or kingside attacks)
    if (movedType == Stockfish::PAWN && HumanCommon::same_or_adjacent_file(moveFile, kingFile))
    {
        const int toRank = HumanCommon::advancement(us, to);
        if (toRank >= 3)
        {
            const bool oppositeWings =
              (Stockfish::file_of(ourKing) <= Stockfish::FILE_D && kingFile >= Stockfish::FILE_E)
              || (Stockfish::file_of(ourKing) >= Stockfish::FILE_E && kingFile <= Stockfish::FILE_D);
            score += 10 + 3 * (toRank - 3) + (oppositeWings ? 10 : 0);
        }
    }

    if ((movedType == Stockfish::BISHOP || movedType == Stockfish::QUEEN)
        && (HumanCommon::attacks_from(Stockfish::BISHOP, us, to, occupancy)
            & Stockfish::square_bb(enemyKing)))
    {
        const Stockfish::PieceType partner =
          movedType == Stockfish::BISHOP ? Stockfish::QUEEN : Stockfish::BISHOP;
        if (pos.pieces(us, partner) & Stockfish::Attacks::line_bb(to, enemyKing))
            score += 18;
    }

    if (pos.blockers_for_king(them) & Stockfish::square_bb(from))
        score += 14;

    Stockfish::Bitboard targets = enemyPieces;
    while (targets)
    {
        const Stockfish::Square target = Stockfish::pop_lsb(targets);
        const int targetValue = HumanCommon::piece_value(Stockfish::type_of(pos.piece_on(target)));
        const int movedValue  = HumanCommon::piece_value(movedType);

        if (targetValue >= movedValue && HumanCommon::defended_by(pos, us, target, occupancy))
            score += 12;

        if ((movedType == Stockfish::BISHOP || movedType == Stockfish::ROOK
             || movedType == Stockfish::QUEEN)
            && (Stockfish::Attacks::line_bb(to, enemyKing) & Stockfish::square_bb(target))
            && !(Stockfish::Attacks::between_bb(target, enemyKing) & occupancy))
        {
            score += targetValue >= 500 ? 18 : 10;
        }
    }

    // Aggressive attackers prefer keeping queens on rather than trading into a dry endgame.
    if (personality.preferredKingAttacks >= 120 && movedType == Stockfish::QUEEN
        && pos.capture_stage(move) && Stockfish::type_of(pos.piece_on(to)) == Stockfish::QUEEN
        && !pos.gives_check(move))
        score -= 16;

    if (attacked == 0 && pressureGain <= 0 && !(attacks & HumanCommon::king_zone(enemyKing))
        && movedType == Stockfish::QUEEN)
        score -= 12;

    score = score * personality.preferredKingAttacks / 100;

    return std::clamp(score, -60, 130);
}

}  // namespace HumanAttack
