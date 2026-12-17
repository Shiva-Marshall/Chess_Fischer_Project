#ifndef READER_HPP
#define READER_HPP

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>

namespace Reader {

class underlying {
   public:
    static uint16_t endian_swap_u16(uint16_t x) { return (x >> 8) | (x << 8); }

    static uint32_t endian_swap_u32(uint32_t x) {
        return (x >> 24) | ((x << 8) & 0x00FF0000) | ((x >> 8) & 0x0000FF00) | (x << 24);
    }

    static uint64_t endian_swap_u64(uint64_t x) {
        return (x >> 56) | ((x << 40) & 0x00FF000000000000ULL)
             | ((x << 24) & 0x0000FF0000000000ULL) | ((x << 8) & 0x000000FF00000000ULL)
             | ((x >> 8) & 0x00000000FF000000ULL) | ((x >> 24) & 0x0000000000FF0000ULL)
             | ((x >> 40) & 0x000000000000FF00ULL) | (x << 56);
    }
};

struct EntryStruct {
    uint64_t key;
    uint16_t move;
    uint16_t weight;
    uint32_t learn;
};

struct BookMove {
    uint8_t toFile    = 0;
    uint8_t toRow     = 0;
    uint8_t fromFile  = 0;
    uint8_t fromRow   = 0;
    uint8_t promotion = 0;
};

typedef std::vector<BookMove> BookMoves;

static std::string Files[8] = {"a", "b", "c", "d", "e", "f", "g", "h"};
static std::string Rows[8]  = {"1", "2", "3", "4", "5", "6", "7", "8"};

static std::string ConvertBookMoveToUci(BookMove move) {
    std::string move_string;
    move_string += Files[move.fromFile];
    move_string += Rows[move.fromRow];
    move_string += Files[move.toFile];
    move_string += Rows[move.toRow];
    if (move.promotion != 0)
        move_string += "nbrq"[move.promotion - 1];
    return move_string;
}

struct BookEntry {
    BookMove move;
    uint16_t weight;
    uint32_t learn;
};

typedef std::vector<BookEntry> BookEntries;

class Book {
   public:
    Book() = default;
    ~Book() { Clear(); }

    Book(const Book&)            = delete;
    Book& operator=(const Book&) = delete;

    size_t size() const { return entries_.size(); }

    void Load(const char* path) {
        Clear();
        FILE* file = std::fopen(path, "rb");
        if (file == nullptr)
            return;

        std::fseek(file, 0, SEEK_END);
        long position = std::ftell(file);
        if (position < long(sizeof(EntryStruct)))
        {
            std::fclose(file);
            return;
        }

        size_t count = size_t(position) / sizeof(EntryStruct);
        entries_.resize(count);
        std::rewind(file);
        size_t readCount = std::fread(entries_.data(), sizeof(EntryStruct), count, file);
        entries_.resize(readCount);
        std::fclose(file);
    }

    BookEntries SearchBook(uint64_t key, uint16_t minimum_weight = 0) const {
        BookEntries result;
        if (entries_.empty())
            return result;

        // Polyglot books are sorted by big-endian 64-bit key ascending; binary search the first match.
        auto it = std::lower_bound(entries_.begin(), entries_.end(), key,
                                   [](const EntryStruct& e, uint64_t target) {
                                       return underlying::endian_swap_u64(e.key) < target;
                                   });

        for (; it != entries_.end() && underlying::endian_swap_u64(it->key) == key; ++it)
        {
            uint16_t w = underlying::endian_swap_u16(it->weight);
            if (w < minimum_weight)
                continue;

            uint16_t  rawMove = underlying::endian_swap_u16(it->move);
            BookMove  bm;
            bm.fromFile  = (rawMove >> 6) & 7;
            bm.fromRow   = (rawMove >> 9) & 7;
            bm.toFile    = (rawMove >> 0) & 7;
            bm.toRow     = (rawMove >> 3) & 7;
            bm.promotion = (rawMove >> 12) & 7;
            result.push_back(BookEntry{bm, w, underlying::endian_swap_u32(it->learn)});
        }

        return result;
    }

    void Clear() { entries_.clear(); }

   private:
    std::vector<EntryStruct> entries_;
};

}  // namespace Reader

#endif
