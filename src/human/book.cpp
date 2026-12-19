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
#include "../misc.h"
#include "../movegen.h"
#include "../uci.h"

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <fstream>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <vector>

#ifdef __linux__
    #include <unistd.h>
#endif

namespace HumanBook {
namespace {

constexpr int MaxBookPly = 12;

int max_book_ply_for_elo(int humanElo, bool limitStrength, HumanBias::PersonalityType type) {
    const bool isPlayerClone =
      (type == HumanBias::PersonalityType::GothamChess
       || type == HumanBias::PersonalityType::MagnusCarlsen
       || type == HumanBias::PersonalityType::WittyAlien);
    const int cap = isPlayerClone ? 14 : MaxBookPly;

    if (!limitStrength || humanElo >= 2600)
        return cap;
    if (humanElo >= 2300)
        return isPlayerClone ? 12 : 10;
    if (humanElo >= 2050)
        return isPlayerClone ? 10 : 8;
    if (humanElo >= 1800)
        return 6;
    if (humanElo >= 1500)
        return 4;
    return 2;
}

struct Candidate {
    Stockfish::Move move           = Stockfish::Move::none();
    int             weight         = 0;
    int             adjustedWeight = 0;
};

std::mutex& book_mutex() {
    static std::mutex mtx;
    return mtx;
}
checkmate
std::string& configured_binary_dir() {
    static std::string dir;
    return dir;
}

std::string& configured_book_path() {
    static std::string path;
    return path;
}

struct BookSlot {
    bool                          attempted = false;
    bool                          loaded    = false;
    std::unique_ptr<Reader::Book> book;
};

std::map<std::string, BookSlot>& book_cache() {
    static std::map<std::string, BookSlot> cache;
    return cache;
}

bool file_exists(const std::string& path) {
    if (path.empty())
        return false;
    std::ifstream file(path, std::ios::binary);
    return file.good();
}

std::string self_exe_dir() {
#ifdef __linux__
    char          buf[4096];
    const ssize_t len = ::readlink("/proc/self/exe", buf, sizeof(buf) - 1);
    if (len > 0)
    {
        buf[len] = '\0';
        std::string full(buf);
        const auto  pos = full.find_last_of('/');
        if (pos != std::string::npos)
            return full.substr(0, pos);
    }
#endif
    return {};
}

std::string resolve_book_file(const std::string& filename) {
    std::vector<std::string> candidates;
    const auto               add_dir = [&](const std::string& dir) {
        if (dir.empty())
            return;
        candidates.push_back(dir + "/books/" + filename);
        candidates.push_back(dir + "/../books/" + filename);
    };

    add_dir(configured_binary_dir());
    add_dir(self_exe_dir());
    candidates.emplace_back("../books/" + filename);
    candidates.emplace_back("books/" + filename);
    candidates.emplace_back("Stockfish/books/" + filename);

    for (const std::string& candidate : candidates)
        if (file_exists(candidate))
            return candidate;

    return {};
}

Reader::Book* get_or_load_book(const std::string& keyOrFilename, bool isDirectPath = false) {
    auto& slot = book_cache()[keyOrFilename];
    if (slot.attempted)
        return slot.loaded ? slot.book.get() : nullptr;

    slot.attempted = true;
    const std::string path =
      isDirectPath ? (file_exists(keyOrFilename) ? keyOrFilename : std::string())
                   : resolve_book_file(keyOrFilename);
    if (path.empty())
        return nullptr;

    auto b = std::make_unique<Reader::Book>();
    b->Load(path.c_str());
    if (b->size() == 0)
        return nullptr;

    slot.loaded = true;
    slot.book   = std::move(b);
    return slot.book.get();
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
    case HumanBias::PersonalityType::GothamChess:
        return sharp * 4 + b.total();
    case HumanBias::PersonalityType::Romantic:
    case HumanBias::PersonalityType::WittyAlien:
        return sharp * 6 + std::max(0, b.sacrifices) * 3 + b.total();
    case HumanBias::PersonalityType::Positional:
    case HumanBias::PersonalityType::MagnusCarlsen:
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

int weighted_pick(const std::vector<Candidate>& candidates, std::uint64_t seed) {
    int total = 0;
    for (const Candidate& c : candidates)
        total += c.adjustedWeight;

    if (total <= 0)
        return -1;

    std::uint64_t z = seed + 0x9e3779b97f4a7c15ULL;
    z               = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z               = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    z ^= (z >> 31);

    int cursor = int(z % std::uint64_t(total));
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

void set_binary_directory(const std::string& dir) {
    std::lock_guard<std::mutex> lock(book_mutex());
    configured_binary_dir() = dir;
}

void set_book_path(const std::string& path) {
    std::lock_guard<std::mutex> lock(book_mutex());
    if (configured_book_path() != path)
    {
        configured_book_path() = path;
        book_cache().clear();
    }
}

bool probe(const Stockfish::Position&    pos,
           const HumanBias::Personality& personality,
           bool                          variety,
           int                           humanElo,
           bool                          limitStrength,
           Stockfish::Move&              result) {
    std::lock_guard<std::mutex> lock(book_mutex());
    selectedWeight = 0;
    result         = Stockfish::Move::none();

    const int maxPly = max_book_ply_for_elo(humanElo, limitStrength, personality.type);
    if (pos.game_ply() > maxPly)
        return false;

    const std::uint64_t key = polyglot_key(pos);
    Reader::BookEntries entries;
    bool                fromPersonalBook = false;

    if (!configured_book_path().empty())
    {
        if (Reader::Book* custom = get_or_load_book(configured_book_path(), true))
            entries = custom->SearchBook(key);
    }
    else
    {
        if (personality.type == HumanBias::PersonalityType::GothamChess)
        {
            if (Reader::Book* gBook = get_or_load_book("gotham.bin"))
            {
                entries          = gBook->SearchBook(key);
                fromPersonalBook = !entries.empty();
            }
        }
        else if (personality.type == HumanBias::PersonalityType::MagnusCarlsen)
        {
            if (Reader::Book* mBook = get_or_load_book("magnus.bin"))
            {
                entries          = mBook->SearchBook(key);
                fromPersonalBook = !entries.empty();
            }
        }
        else if (personality.type == HumanBias::PersonalityType::WittyAlien)
        {
            if (Reader::Book* wBook = get_or_load_book("witty_alien.bin"))
            {
                entries          = wBook->SearchBook(key);
                fromPersonalBook = !entries.empty();
            }
        }

        if (entries.empty())
        {
            if (Reader::Book* baseBook = get_or_load_book("humanfish.bin"))
                entries = baseBook->SearchBook(key);
        }
    }

    if (entries.empty())
        return false;

    std::vector<Candidate> candidates;
    candidates.reserve(entries.size());

    for (const Reader::BookEntry& entry : entries)
    {
        if (entry.weight == 0)
            continue;

        const Stockfish::Move move =
          Stockfish::UCIEngine::to_move(pos, normalize_uci(pos, entry.move));
        if (move == Stockfish::Move::none())
            continue;

        // Player-specific books already encode exact player frequencies; keep pure weights there.
        const int adj = fromPersonalBook
                        ? int(entry.weight)
                        : std::max(1, int(entry.weight) + personality_adjustment(pos, move, personality));
        candidates.push_back(Candidate{move, int(entry.weight), adj});
    }

    if (candidates.empty())
        return false;

    static std::atomic<std::uint64_t> varietyCounter{0};
    std::uint64_t                     seed = key ^ std::uint64_t(personality.type);
    if (variety)
    {
        const std::uint64_t seq = ++varietyCounter;
        seed ^= std::uint64_t(Stockfish::now()) ^ (seq * 0x9e3779b97f4a7c15ULL);
    }

    const int idx = weighted_pick(candidates, seed);
    if (idx < 0)
        return false;

    result         = candidates[Stockfish::usize(idx)].move;
    selectedWeight = candidates[Stockfish::usize(idx)].weight;
    return true;
}

int last_weight() {
    std::lock_guard<std::mutex> lock(book_mutex());
    return selectedWeight;
}

}  // namespace HumanBook
