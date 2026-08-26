/*
  HumanFish Polyglot opening-book integration.

  Uses a vendored lightweight Polyglot reader for binary book lookup and the
  official Polyglot Zobrist table for compatible position keys.
*/

#include "book.h"

#include "move_preference.h"
#include "polyglot/random.h"
#include "polyglot/reader.hpp"

#include "../bitboard.h"
#include "../movegen.h"
#include "../uci.h"

#include <algorithm>
#include <cstdint>
#include <fstream>
#include <string>
#include <vector>

namespace HumanBook {
namespace {

constexpr int MaxBookPly = 12;

struct Candidate {
    Stockfish::Move move = Stockfish::Move::none();
    int             weight = 0;
    int             adjustedWeight = 0;
};

Reader::Book& book() {
    static Reader::Book book;
    return book;
}

bool file_exists(const char* path) {
    std::ifstream file(path, std::ios::binary);
    return file.good();
}

const char* book_path() {
    if (file_exists("../books/humanfish.bin"))
        return "../books/humanfish.bin";

    if (file_exists("books/humanfish.bin"))
        return "books/humanfish.bin";

    return nullptr;
}

bool ensure_loaded() {
    static bool attempted = false;
    static bool loaded    = false;

    if (attempted)
        return loaded;

    attempted = true;

    const char* path = book_path();
    if (!path)
        return false;

    book().Load(path);
    loaded = Reader::num_entries > 0;
    return loaded;
}

int polyglot_piece_index(Stockfish::Piece pc) {
    const int color = Stockfish::color_of(pc) == Stockfish::WHITE ? 1 : 0;
    return (int(Stockfish::type_of(pc)) - 1) * 2 + color;
}

std::uint64_t polyglot_key(const Stockfish::Position& pos) {
    std::uint64_t key = 0;

    for (Stockfish::Square s = Stockfish::SQ_A1; s <= Stockfish::SQ_H8; ++s)
    {
        const Stockfish::Piece pc = pos.piece_on(s);
        if (pc != Stockfish::NO_PIECE)
            key ^= HumanPolyglot::Random64[64 * polyglot_piece_index(pc) + int(s)];
    }

    if (pos.can_castle(Stockfish::WHITE_OO))
        key ^= HumanPolyglot::Random64[768];
    if (pos.can_castle(Stockfish::WHITE_OOO))
        key ^= HumanPolyglot::Random64[769];
    if (pos.can_castle(Stockfish::BLACK_OO))
        key ^= HumanPolyglot::Random64[770];
    if (pos.can_castle(Stockfish::BLACK_OOO))
        key ^= HumanPolyglot::Random64[771];

    const Stockfish::Square ep = pos.ep_square();
    if (ep != Stockfish::SQ_NONE)
    {
        const Stockfish::Color us = pos.side_to_move();
        const Stockfish::Rank  pawnRank =
          us == Stockfish::WHITE ? Stockfish::RANK_5 : Stockfish::RANK_4;
        const Stockfish::File epFile = Stockfish::file_of(ep);

        bool capturer = false;
        if (epFile > Stockfish::FILE_A)
        {
            const Stockfish::File left = Stockfish::File(epFile - 1);
            capturer = pos.piece_on(Stockfish::make_square(left, pawnRank))
                    == Stockfish::make_piece(us, Stockfish::PAWN);
        }
        if (!capturer && epFile < Stockfish::FILE_H)
        {
            const Stockfish::File right = Stockfish::File(epFile + 1);
            capturer = pos.piece_on(Stockfish::make_square(right, pawnRank))
                    == Stockfish::make_piece(us, Stockfish::PAWN);
        }

        if (capturer)
            key ^= HumanPolyglot::Random64[772 + int(epFile)];
    }

    if (pos.side_to_move() == Stockfish::WHITE)
        key ^= HumanPolyglot::Random64[780];

    return key;
}

std::string normalize_uci(const Stockfish::Position& pos, Reader::BookMove move) {
    std::string uci = Reader::ConvertBookMoveToUci(move);

    if (!pos.is_chess960())
    {
        if (uci == "e1h1" && pos.piece_on(Stockfish::SQ_E1) == Stockfish::W_KING)
            return "e1g1";
        if (uci == "e1a1" && pos.piece_on(Stockfish::SQ_E1) == Stockfish::W_KING)
            return "e1c1";
        if (uci == "e8h8" && pos.piece_on(Stockfish::SQ_E8) == Stockfish::B_KING)
            return "e8g8";
        if (uci == "e8a8" && pos.piece_on(Stockfish::SQ_E8) == Stockfish::B_KING)
            return "e8c8";
    }

    return uci;
}

int personality_adjustment(const Stockfish::Position&    pos,
                           Stockfish::Move               move,
                           const HumanBias::Personality& personality) {
    const HumanMovePreference::DecisionBreakdown b =
      HumanMovePreference::evaluate_move(pos, move, personality);

    const int sharp = std::max(0, b.initiative) + std::max(0, b.attack)
                    + std::max(0, b.sacrifices) + std::max(0, b.tempo)
                    + std::max(0, b.risk);
    const int solid = std::max(0, b.positional) + std::max(0, b.kingSafety)
                    + std::max(0, b.space) + std::max(0, b.development)
                    - std::max(0, b.risk);

    switch (personality.type)
    {
    case HumanBias::PersonalityType::Aggressive:
        return sharp * 2 + b.total() / 2;
    case HumanBias::PersonalityType::Romantic:
        return sharp * 3 + std::max(0, b.sacrifices) * 2 + b.total() / 2;
    case HumanBias::PersonalityType::Positional:
        return solid * 2 - std::max(0, b.sacrifices) - std::max(0, b.risk);
    case HumanBias::PersonalityType::Pragmatic:
        return solid + std::max(0, b.kingSafety) - std::max(0, b.risk) * 2;
    case HumanBias::PersonalityType::EndgameSpecialist:
        return solid + std::max(0, b.kingSafety) + std::max(0, b.positional)
             - std::max(0, b.sacrifices) * 2;
    case HumanBias::PersonalityType::Balanced:
        return b.total() / 2;
    }

    return 0;
}

int deterministic_pick(const std::vector<Candidate>& candidates, std::uint64_t key) {
    int total = 0;
    for (const Candidate& c : candidates)
        total += c.adjustedWeight;

    if (total <= 0)
        return -1;

    int cursor = int(key % std::uint64_t(total));
    for (Stockfish::usize i = 0; i < candidates.size(); ++i)
    {
        cursor -= candidates[i].adjustedWeight;
        if (cursor < 0)
            return int(i);
    }

    return int(candidates.size() - 1);
}

int selectedWeight = 0;

}  // namespace

bool probe(const Stockfish::Position&    pos,
           const HumanBias::Personality& personality,
           Stockfish::Move&              result) {
    selectedWeight = 0;
    result         = Stockfish::Move::none();

    if (pos.game_ply() > MaxBookPly || !ensure_loaded())
        return false;

    const std::uint64_t key     = polyglot_key(pos);
    const auto          entries = book().SearchBook(key);

    std::vector<Candidate> candidates;
    candidates.reserve(entries.size());

    for (const Reader::BookEntry& entry : entries)
    {
        if (entry.weight == 0)
            continue;

        const Stockfish::Move move = Stockfish::UCIEngine::to_move(pos, normalize_uci(pos, entry.move));
        if (move == Stockfish::Move::none())
            continue;

        const int adjusted =
          std::max(1, int(entry.weight) + personality_adjustment(pos, move, personality));
        candidates.push_back(Candidate{move, int(entry.weight), adjusted});
    }

    if (candidates.empty())
        return false;

    const int idx = deterministic_pick(candidates, key ^ std::uint64_t(personality.type));
    if (idx < 0)
        return false;

    result         = candidates[Stockfish::usize(idx)].move;
    selectedWeight = candidates[Stockfish::usize(idx)].weight;
    return true;
}

int last_weight() { return selectedWeight; }

}  // namespace HumanBook
