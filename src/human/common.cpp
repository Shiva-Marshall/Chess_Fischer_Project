/*
  HumanFish shared static board helpers.
*/

#include "common.h"

#include "../attacks.h"
#include "../bitboard.h"

namespace HumanCommon {

bool valid_move(const Stockfish::Position& pos, Stockfish::Move move) {
    return move.is_ok() && move != Stockfish::Move::none() && pos.piece_on(move.from_sq()) != Stockfish::NO_PIECE;
}

int piece_value(Stockfish::PieceType pt) {
    switch (pt)
    {
    case Stockfish::PAWN :
        return 100;
    case Stockfish::KNIGHT :
    case Stockfish::BISHOP :
        return 320;
    case Stockfish::ROOK :
        return 500;
    case Stockfish::QUEEN :
        return 900;
    default :
        return 0;
    }
}

bool is_center(Stockfish::Square square) {
    return square == Stockfish::SQ_D4 || square == Stockfish::SQ_E4 || square == Stockfish::SQ_D5
        || square == Stockfish::SQ_E5;
}

bool is_extended_center(Stockfish::Square square) {
    const int file = Stockfish::file_of(square);
    const int rank = Stockfish::rank_of(square);
    return file >= Stockfish::FILE_C && file <= Stockfish::FILE_F && rank >= 2 && rank <= 5;
}

int advancement(Stockfish::Color color, Stockfish::Square square) {
    return Stockfish::relative_rank(color, square);
}

Stockfish::Bitboard king_zone(Stockfish::Square king) {
    Stockfish::Bitboard zone = 0;
    const int           kf   = Stockfish::file_of(king);
    const int           kr   = Stockfish::rank_of(king);

    for (int df = -1; df <= 1; ++df)
        for (int dr = -1; dr <= 1; ++dr)
        {
            const int file = kf + df;
            const int rank = kr + dr;
            if (file < 0 || file > 7 || rank < 0 || rank > 7)
                continue;
            zone |= Stockfish::square_bb(
              Stockfish::make_square(Stockfish::File(file), Stockfish::Rank(rank)));
        }

    return zone;
}

Stockfish::Bitboard post_move_occupancy(const Stockfish::Position& pos, Stockfish::Move move) {
    const Stockfish::Square from = move.from_sq();
    const Stockfish::Square to   = move.to_sq();

    Stockfish::Bitboard occupancy = pos.pieces();
    occupancy &= ~Stockfish::square_bb(from);
    occupancy &= ~Stockfish::square_bb(to);

    if (move.type_of() == Stockfish::EN_PASSANT)
    {
        const Stockfish::Square captured =
          Stockfish::make_square(Stockfish::file_of(to), Stockfish::rank_of(from));
        occupancy &= ~Stockfish::square_bb(captured);
    }

    occupancy |= Stockfish::square_bb(to);

    return occupancy;
}

Stockfish::PieceType moved_type_after(const Stockfish::Position& pos, Stockfish::Move move) {
    if (move.type_of() == Stockfish::PROMOTION)
        return move.promotion_type();
    return Stockfish::type_of(pos.piece_on(move.from_sq()));
}

Stockfish::Bitboard attacks_from(Stockfish::PieceType pt,
                                 Stockfish::Color     color,
                                 Stockfish::Square    square,
                                 Stockfish::Bitboard  occupancy) {
    switch (pt)
    {
    case Stockfish::PAWN :
        return color == Stockfish::WHITE
               ? Stockfish::pawn_attacks_bb<Stockfish::WHITE>(Stockfish::square_bb(square))
               : Stockfish::pawn_attacks_bb<Stockfish::BLACK>(Stockfish::square_bb(square));
    case Stockfish::KNIGHT :
        return Stockfish::Attacks::attacks_bb<Stockfish::KNIGHT>(square, occupancy);
    case Stockfish::BISHOP :
        return Stockfish::Attacks::attacks_bb<Stockfish::BISHOP>(square, occupancy);
    case Stockfish::ROOK :
        return Stockfish::Attacks::attacks_bb<Stockfish::ROOK>(square, occupancy);
    case Stockfish::QUEEN :
        return Stockfish::Attacks::attacks_bb<Stockfish::QUEEN>(square, occupancy);
    case Stockfish::KING :
        return Stockfish::Attacks::attacks_bb<Stockfish::KING>(square, occupancy);
    default :
        return 0;
    }
}

Stockfish::Bitboard attacks_by(const Stockfish::Position& pos,
                               Stockfish::Color           color,
                               Stockfish::Bitboard        occupancy) {
    Stockfish::Bitboard attacks = 0;

    for (Stockfish::PieceType pt = Stockfish::PAWN; pt <= Stockfish::KING; ++pt)
    {
        Stockfish::Bitboard pieces = pos.pieces(color, pt);
        while (pieces)
        {
            const Stockfish::Square square = Stockfish::pop_lsb(pieces);
            attacks |= attacks_from(pt, color, square, occupancy);
        }
    }

    return attacks;
}

Stockfish::Bitboard attacks_by_after_move(const Stockfish::Position& pos,
                                          Stockfish::Move            move,
                                          Stockfish::Bitboard        occupancy) {
    const Stockfish::Color     us        = pos.side_to_move();
    const Stockfish::Square    from      = move.from_sq();
    const Stockfish::Square    to        = move.to_sq();
    const Stockfish::PieceType movedType = moved_type_after(pos, move);

    Stockfish::Bitboard attacks = 0;
    for (Stockfish::PieceType pt = Stockfish::PAWN; pt <= Stockfish::KING; ++pt)
    {
        Stockfish::Bitboard pieces = pos.pieces(us, pt) & ~Stockfish::square_bb(from);
        while (pieces)
        {
            const Stockfish::Square square = Stockfish::pop_lsb(pieces);
            attacks |= attacks_from(pt, us, square, occupancy);
        }
    }

    attacks |= attacks_from(movedType, us, to, occupancy);
    return attacks;
}

Stockfish::Bitboard moved_piece_attacks_after(const Stockfish::Position& pos,
                                              Stockfish::Move            move,
                                              Stockfish::Bitboard        occupancy) {
    return attacks_from(moved_type_after(pos, move), pos.side_to_move(), move.to_sq(), occupancy);
}

bool file_has_pawn(const Stockfish::Position& pos, Stockfish::Color color, Stockfish::File file) {
    return bool(pos.pieces(color, Stockfish::PAWN) & Stockfish::file_bb(file));
}

bool open_file(const Stockfish::Position& pos, Stockfish::File file) {
    return !bool(pos.pieces(Stockfish::PAWN) & Stockfish::file_bb(file));
}

bool semi_open_file_for(const Stockfish::Position& pos, Stockfish::Color color, Stockfish::File file) {
    return !file_has_pawn(pos, color, file) && file_has_pawn(pos, ~color, file);
}

bool open_or_semi_open_file_for(const Stockfish::Position& pos,
                                Stockfish::Color           color,
                                Stockfish::File            file) {
    return open_file(pos, file) || semi_open_file_for(pos, color, file);
}

int enemy_king_pressure(const Stockfish::Position& pos, Stockfish::Color color) {
    const Stockfish::Square enemyKing = pos.square<Stockfish::KING>(~color);
    return Stockfish::popcount(attacks_by(pos, color, pos.pieces()) & king_zone(enemyKing));
}

int enemy_king_pressure_after(const Stockfish::Position& pos, Stockfish::Move move) {
    const Stockfish::Square   enemyKing = pos.square<Stockfish::KING>(~pos.side_to_move());
    const Stockfish::Bitboard occupancy = post_move_occupancy(pos, move);
    return Stockfish::popcount(attacks_by_after_move(pos, move, occupancy) & king_zone(enemyKing));
}

int king_file_pressure(const Stockfish::Position& pos, Stockfish::Color attacker) {
    const Stockfish::Square enemyKing = pos.square<Stockfish::KING>(~attacker);
    const Stockfish::File   kingFile  = Stockfish::file_of(enemyKing);
    int                     pressure  = 0;

    for (int df = -1; df <= 1; ++df)
    {
        const int file = int(kingFile) + df;
        if (file < Stockfish::FILE_A || file > Stockfish::FILE_H)
            continue;

        const Stockfish::File f = Stockfish::File(file);
        if (open_file(pos, f))
            pressure += 2;
        else if (semi_open_file_for(pos, attacker, f))
            pressure += 1;
    }

    return pressure;
}

int king_file_pressure_after(const Stockfish::Position& pos, Stockfish::Move move) {
    const Stockfish::Color   us        = pos.side_to_move();
    const Stockfish::Square  from      = move.from_sq();
    const Stockfish::Square  to        = move.to_sq();
    Stockfish::Bitboard      ourPawns  = pos.pieces(us, Stockfish::PAWN);
    Stockfish::Bitboard      oppPawns  = pos.pieces(~us, Stockfish::PAWN);
    const Stockfish::Square  enemyKing = pos.square<Stockfish::KING>(~us);
    const Stockfish::File    kingFile  = Stockfish::file_of(enemyKing);
    int                      pressure  = 0;

    if (Stockfish::type_of(pos.piece_on(from)) == Stockfish::PAWN)
    {
        ourPawns &= ~Stockfish::square_bb(from);
        ourPawns |= Stockfish::square_bb(to);
    }

    if (move.type_of() == Stockfish::EN_PASSANT)
    {
        const Stockfish::Square captured =
          Stockfish::make_square(Stockfish::file_of(to), Stockfish::rank_of(from));
        oppPawns &= ~Stockfish::square_bb(captured);
    }
    else if (pos.piece_on(to) != Stockfish::NO_PIECE
             && Stockfish::type_of(pos.piece_on(to)) == Stockfish::PAWN)
        oppPawns &= ~Stockfish::square_bb(to);

    for (int df = -1; df <= 1; ++df)
    {
        const int file = int(kingFile) + df;
        if (file < Stockfish::FILE_A || file > Stockfish::FILE_H)
            continue;

        const Stockfish::Bitboard mask = Stockfish::file_bb(Stockfish::File(file));
        const bool                our  = bool(ourPawns & mask);
        const bool                opp  = bool(oppPawns & mask);
        if (!our && !opp)
            pressure += 2;
        else if (!our && opp)
            pressure += 1;
    }

    return pressure;
}

bool safe_capture(const Stockfish::Position& pos, Stockfish::Move move) {
    return pos.capture_stage(move) && pos.see_ge(move, 0);
}

bool same_or_adjacent_file(Stockfish::File a, Stockfish::File b) {
    const int distance = int(a) > int(b) ? int(a) - int(b) : int(b) - int(a);
    return distance <= 1;
}

bool defended_by(const Stockfish::Position& pos,
                 Stockfish::Color           color,
                 Stockfish::Square          square,
                 Stockfish::Bitboard        occupancy) {
    return bool(attacks_by(pos, color, occupancy) & Stockfish::square_bb(square));
}

}  // namespace HumanCommon
