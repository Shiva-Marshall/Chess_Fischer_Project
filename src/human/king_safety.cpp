/*
  HumanFish king safety heuristic.
*/

#include "king_safety.h"

#include <algorithm>

#include "common.h"

namespace HumanKingSafety {

namespace {

int shelter_pawns(const Stockfish::Position& pos, Stockfish::Color color, Stockfish::Square king) {
    int score = 0;

    const int file = Stockfish::file_of(king);
    const int rank = Stockfish::rank_of(king);
    const int dir  = color == Stockfish::WHITE ? 1 : -1;

    for (int df = -1; df <= 1; ++df)
        for (int dr = 1; dr <= 2; ++dr)
        {
            const int f = file + df;
            const int r = rank + dir * dr;
            if (f < 0 || f > 7 || r < 0 || r > 7)
                continue;

            const Stockfish::Square square =
              Stockfish::make_square(Stockfish::File(f), Stockfish::Rank(r));
            if (pos.pieces(color, Stockfish::PAWN) & Stockfish::square_bb(square))
                ++score;
        }

    return score;
}

int shelter_pawns_after(const Stockfish::Position& pos,
                        Stockfish::Move            move,
                        Stockfish::Color           color,
                        Stockfish::Square          king) {
    Stockfish::Bitboard pawns = pos.pieces(color, Stockfish::PAWN);
    if (Stockfish::type_of(pos.piece_on(move.from_sq())) == Stockfish::PAWN)
    {
        pawns &= ~Stockfish::square_bb(move.from_sq());
        pawns |= Stockfish::square_bb(move.to_sq());
    }

    int score = 0;
    const int file = Stockfish::file_of(king);
    const int rank = Stockfish::rank_of(king);
    const int dir  = color == Stockfish::WHITE ? 1 : -1;

    for (int df = -1; df <= 1; ++df)
        for (int dr = 1; dr <= 2; ++dr)
        {
            const int f = file + df;
            const int r = rank + dir * dr;
            if (f < 0 || f > 7 || r < 0 || r > 7)
                continue;
            const Stockfish::Square square =
              Stockfish::make_square(Stockfish::File(f), Stockfish::Rank(r));
            if (pawns & Stockfish::square_bb(square))
                ++score;
        }

    return score;
}

int open_files_near_king(const Stockfish::Position& pos,
                         Stockfish::Color           color,
                         Stockfish::Square          king) {
    int files = 0;
    const int kingFile = Stockfish::file_of(king);
    for (int df = -1; df <= 1; ++df)
    {
        const int file = kingFile + df;
        if (file < Stockfish::FILE_A || file > Stockfish::FILE_H)
            continue;
        if (HumanCommon::open_or_semi_open_file_for(pos, ~color, Stockfish::File(file)))
            ++files;
    }
    return files;
}

}  // namespace

int evaluate(const Stockfish::Position&    pos,
             Stockfish::Move               move,
             const HumanBias::Personality& personality) {
    if (!HumanCommon::valid_move(pos, move))
        return 0;

    int score = 0;

    const Stockfish::Color us = pos.side_to_move();

    if (move.type_of() == Stockfish::CASTLING)
        score += 42;

    const Stockfish::PieceType movedType = Stockfish::type_of(pos.piece_on(move.from_sq()));
    const Stockfish::Square    kingBefore = pos.square<Stockfish::KING>(us);
    const Stockfish::Square    kingAfter  = movedType == Stockfish::KING ? move.to_sq() : kingBefore;
    const int shelterBefore = shelter_pawns(pos, us, kingBefore);
    const int shelterAfter  = shelter_pawns_after(pos, move, us, kingAfter);

    if (shelterAfter > shelterBefore)
        score += 12 * (shelterAfter - shelterBefore);
    else if (shelterAfter < shelterBefore)
        score -= 18 * (shelterBefore - shelterAfter);

    if (movedType == Stockfish::PAWN
        && HumanCommon::same_or_adjacent_file(Stockfish::file_of(move.from_sq()),
                                              Stockfish::file_of(kingBefore))
        && HumanCommon::advancement(us, move.from_sq()) <= 2)
    {
        // Aggressive attackers don't over-penalize pawn storms when pushing toward the enemy king.
        const bool stormingEnemyKing = HumanCommon::same_or_adjacent_file(
          Stockfish::file_of(move.to_sq()), Stockfish::file_of(pos.square<Stockfish::KING>(~us)));
        if (!(personality.preferredKingAttacks >= 130 && stormingEnemyKing))
            score -= 18;
        else
            score -= 6;
    }

    const int openBefore = open_files_near_king(pos, us, kingBefore);
    const int openAfter  = open_files_near_king(pos, us, kingAfter);
    if (openAfter > openBefore)
        score -= 16 * (openAfter - openBefore);

    const Stockfish::Bitboard occupancy = HumanCommon::post_move_occupancy(pos, move);
    const int enemyPressure =
      Stockfish::popcount(HumanCommon::attacks_by(pos, ~us, occupancy) & HumanCommon::king_zone(kingAfter));
    if (enemyPressure >= 4)
        score -= 8 * (enemyPressure - 3);

    if (HumanCommon::enemy_king_pressure_after(pos, move) > HumanCommon::enemy_king_pressure(pos, us))
        score += 8;

    if (personality.preferredComplexity < 100)
        score = score * (200 - personality.preferredComplexity) / 100;
    if (pos.non_pawn_material() < 1800)
        score = score * personality.endgamePreference / 100;

    return std::clamp(score, -80, 100);
}

}  // namespace HumanKingSafety
