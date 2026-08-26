/*
  HumanFish validation and decision statistics.
*/

#include "validation.h"

#include <array>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string_view>

#include "../misc.h"
#include "../uci.h"
#include "features.h"

namespace HumanValidation {

namespace {

enum Heuristic : Stockfish::usize {
    Development,
    Initiative,
    Attack,
    Positional,
    Sacrifice,
    KingSafety,
    Space,
    Tempo,
    Risk,
    HeuristicNb
};

struct Statistics {
    Stockfish::u64 totalPositions = 0;
    Stockfish::u64 positionsReranked = 0;
    Stockfish::i64 totalHumanBonus = 0;
    Stockfish::i64 totalScoreLoss = 0;
    std::array<Stockfish::u64, HeuristicNb> frequency{};
    std::array<Stockfish::u64, HeuristicNb> influence{};
    bool registered = false;
    bool testModeUsed = false;
};

Statistics stats;

constexpr std::array<std::string_view, HeuristicNb> Names = {
  "Development", "Initiative", "Attack", "Positional", "Sacrifice",
  "KingSafety", "Space", "Tempo", "Risk"};

std::array<int, HeuristicNb> values(const HumanMovePreference::DecisionBreakdown& b) {
    return {b.development, b.initiative, b.attack, b.positional, b.sacrifices,
            b.kingSafety, b.space, b.tempo, b.risk};
}

void ensure_registered() {
    if (stats.registered)
        return;

    std::atexit(print_statistics);
    stats.registered = true;
}

void print_candidate(const Stockfish::Position& pos, const Candidate& c) {
    std::cout << "info string HumanFish "
              << (c.selected ? "SELECTED " : "         ")
              << Stockfish::UCIEngine::move(c.move, pos.is_chess960())
              << " Development " << c.breakdown.development
              << " Initiative " << c.breakdown.initiative
              << " Attack " << c.breakdown.attack
              << " Positional " << c.breakdown.positional
              << " Sacrifice " << c.breakdown.sacrifices
              << " KingSafety " << c.breakdown.kingSafety
              << " Space " << c.breakdown.space
              << " Tempo " << c.breakdown.tempo
              << " Risk " << c.breakdown.risk
              << " HumanBonus " << c.breakdown.total()
              << " FinalScore " << c.finalScore << '\n';
}

std::string csv_escape(const std::string& value) {
    bool needsQuotes = false;
    for (char c : value)
        if (c == '"' || c == ',' || c == '\n' || c == '\r')
        {
            needsQuotes = true;
            break;
        }

    if (!needsQuotes)
        return value;

    std::string escaped = "\"";
    for (char c : value)
    {
        if (c == '"')
            escaped += "\"\"";
        else
            escaped += c;
    }
    escaped += '"';
    return escaped;
}

bool file_has_content(const char* path) {
    std::ifstream in(path, std::ios::binary | std::ios::ate);
    return in && in.tellg() > 0;
}

void write_csv_row(const Stockfish::Position& pos,
                   Stockfish::Move            stockfishBest,
                   Stockfish::Move            selected,
                   Stockfish::Value           stockfishBestScore,
                   Stockfish::Value           selectedStockfishScore,
                   Stockfish::Value           selectedHumanBonus,
                   const Candidate&           selectedCandidate,
                   const char*                personalityName) {
    constexpr const char* Path = "humanfish_results.csv";
    const bool           writeHeader = !file_has_content(Path);

    std::ofstream out(Path, std::ios::app);
    if (!out)
        return;

    if (writeHeader)
        out << "FEN,BestStockfishMove,HumanFishMove,StockfishScore,HumanScore,HumanBonus,"
               "ScoreLoss,Development,Initiative,Attack,Positional,Sacrifice,KingSafety,"
               "Space,Tempo,Risk,Personality,Feature_Development,Feature_Initiative,"
               "Feature_Attack,Feature_Positional,Feature_Sacrifice,Feature_KingSafety,"
               "Feature_Space,Feature_Tempo,Feature_Risk\n";

    const auto& b = selectedCandidate.breakdown;
    const HumanFeatureExtraction::HumanFeatures features =
      HumanFeatureExtraction::extract_features(b);

    out << csv_escape(pos.fen()) << ','
        << Stockfish::UCIEngine::move(stockfishBest, pos.is_chess960()) << ','
        << Stockfish::UCIEngine::move(selected, pos.is_chess960()) << ','
        << stockfishBestScore << ','
        << selectedCandidate.finalScore << ','
        << selectedHumanBonus << ','
        << stockfishBestScore - selectedStockfishScore << ','
        << b.development << ','
        << b.initiative << ','
        << b.attack << ','
        << b.positional << ','
        << b.sacrifices << ','
        << b.kingSafety << ','
        << b.space << ','
        << b.tempo << ','
        << b.risk << ','
        << personalityName << ','
        << features.development << ','
        << features.initiative << ','
        << features.attack << ','
        << features.positional << ','
        << features.sacrifice << ','
        << features.kingSafety << ','
        << features.space << ','
        << features.tempo << ','
        << features.risk << '\n';
}

}  // namespace

void record_decision(const Stockfish::Position&      pos,
                     Stockfish::Move                 stockfishBest,
                     Stockfish::Move                 selected,
                     Stockfish::Value                stockfishBestScore,
                     Stockfish::Value                selectedStockfishScore,
                     Stockfish::Value                selectedHumanBonus,
                     const std::vector<Candidate>&   candidates,
                     bool                            debug,
                     bool                            testMode,
                     const char*                     personalityName) {
    ensure_registered();

    if (testMode)
        stats.testModeUsed = true;

    ++stats.totalPositions;
    if (selected != stockfishBest)
        ++stats.positionsReranked;

    stats.totalHumanBonus += selectedHumanBonus;
    stats.totalScoreLoss += stockfishBestScore - selectedStockfishScore;

    const Candidate* selectedCandidate = nullptr;
    for (const Candidate& c : candidates)
        if (c.selected)
        {
            selectedCandidate = &c;
            const auto terms = values(c.breakdown);
            for (Stockfish::usize i = 0; i < terms.size(); ++i)
            {
                const int magnitude = terms[i] < 0 ? -terms[i] : terms[i];
                if (magnitude != 0)
                    ++stats.frequency[i];
                stats.influence[i] += Stockfish::u64(magnitude);
            }
            break;
        }

    if (testMode && selectedCandidate != nullptr)
        write_csv_row(pos, stockfishBest, selected, stockfishBestScore, selectedStockfishScore,
                      selectedHumanBonus, *selectedCandidate, personalityName);

    if (testMode)
        return;

    if (!debug)
        return;

    Stockfish::sync_cout_start();

    std::cout << "info string HumanFish Position FEN " << pos.fen() << '\n';
    std::cout << "info string HumanFish Top Stockfish root moves\n";
    for (const Candidate& c : candidates)
        std::cout << "info string HumanFish " << Stockfish::UCIEngine::move(c.move, pos.is_chess960())
                  << " StockfishScore " << c.stockfishScore << '\n';

    std::cout << "info string HumanFish reranking\n";
    for (const Candidate& c : candidates)
        print_candidate(pos, c);

    std::cout << "info string HumanFish StockfishBest "
              << Stockfish::UCIEngine::move(stockfishBest, pos.is_chess960())
              << " Selected " << Stockfish::UCIEngine::move(selected, pos.is_chess960())
              << " StockfishScoreLoss " << stockfishBestScore - selectedStockfishScore << std::endl;

    Stockfish::sync_cout_end();
}

void print_statistics() {
    if (stats.totalPositions == 0 || stats.testModeUsed)
        return;

    const double avgBonus = double(stats.totalHumanBonus) / double(stats.totalPositions);
    const double avgLoss  = double(stats.totalScoreLoss) / double(stats.totalPositions);

    Stockfish::usize most = 0;
    for (Stockfish::usize i = 1; i < stats.influence.size(); ++i)
        if (stats.influence[i] > stats.influence[most])
            most = i;

    Stockfish::sync_cout_start();
    std::cout << "info string HumanFish Statistics\n"
              << "info string HumanFish Total positions " << stats.totalPositions << '\n'
              << "info string HumanFish Positions reranked " << stats.positionsReranked << '\n'
              << "info string HumanFish Average human bonus " << avgBonus << '\n'
              << "info string HumanFish Average Stockfish score loss " << avgLoss << '\n'
              << "info string HumanFish Most influential heuristic " << Names[most] << '\n';

    for (Stockfish::usize i = 0; i < stats.frequency.size(); ++i)
        std::cout << "info string HumanFish Frequency " << Names[i] << ' ' << stats.frequency[i]
                  << '\n';

    std::cout << std::flush;
    Stockfish::sync_cout_end();
}

}  // namespace HumanValidation
