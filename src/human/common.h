/*
  HumanFish shared static board helpers.
*/

#ifndef HUMAN_COMMON_H_INCLUDED
#define HUMAN_COMMON_H_INCLUDED

#include "../position.h"
#include "../types.h"

namespace HumanCommon {

bool valid_move(const Stockfish::Position& pos, Stockfish::Move move);

int piece_value(Stockfish::PieceType pt);

bool is_center(Stockfish::Square square);
bool is_extended_center(Stockfish::Square square);
int advancement(Stockfish::Color color, Stockfish::Square square);

Stockfish::Bitboard king_zone(Stockfish::Square king);
Stockfish::Bitboard post_move_occupancy(const Stockfish::Position& pos, Stockfish::Move move);

Stockfish::PieceType moved_type_after(const Stockfish::Position& pos, Stockfish::Move move);

Stockfish::Bitboard attacks_from(Stockfish::PieceType pt,
                                 Stockfish::Color     color,
                                 Stockfish::Square    square,
                                 Stockfish::Bitboard  occupancy);

Stockfish::Bitboard attacks_by(const Stockfish::Position& pos,
                               Stockfish::Color           color,
                               Stockfish::Bitboard        occupancy);

Stockfish::Bitboard attacks_by_after_move(const Stockfish::Position& pos,
                                          Stockfish::Move            move,
                                          Stockfish::Bitboard        occupancy);

Stockfish::Bitboard moved_piece_attacks_after(const Stockfish::Position& pos,
                                              Stockfish::Move            move,
                                              Stockfish::Bitboard        occupancy);

bool file_has_pawn(const Stockfish::Position& pos, Stockfish::Color color, Stockfish::File file);
bool open_file(const Stockfish::Position& pos, Stockfish::File file);
bool semi_open_file_for(const Stockfish::Position& pos, Stockfish::Color color, Stockfish::File file);
bool open_or_semi_open_file_for(const Stockfish::Position& pos,
                                Stockfish::Color           color,
                                Stockfish::File            file);

int enemy_king_pressure(const Stockfish::Position& pos, Stockfish::Color color);
int enemy_king_pressure_after(const Stockfish::Position& pos, Stockfish::Move move);
int king_file_pressure(const Stockfish::Position& pos, Stockfish::Color attacker);
int king_file_pressure_after(const Stockfish::Position& pos, Stockfish::Move move);

bool safe_capture(const Stockfish::Position& pos, Stockfish::Move move);
bool same_or_adjacent_file(Stockfish::File a, Stockfish::File b);
bool defended_by(const Stockfish::Position& pos,
                 Stockfish::Color           color,
                 Stockfish::Square          square,
                 Stockfish::Bitboard        occupancy);

}  // namespace HumanCommon

#endif  // #ifndef HUMAN_COMMON_H_INCLUDED
