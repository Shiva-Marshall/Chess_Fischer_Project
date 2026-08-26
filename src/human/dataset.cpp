/*
  HumanFish training dataset exporter.
*/

#include "dataset.h"

#include "attack.h"
#include "decision.h"
#include "development.h"
#include "features.h"
#include "initiative.h"
#include "king_safety.h"
#include "positional.h"
#include "risk.h"
#include "sacrifice.h"
#include "space.h"
#include "tempo.h"

#include "../uci.h"

#include <fstream>
#include <string>

namespace HumanDataset {
namespace {

std::string outputPath      = "humanfish_training.csv";
std::string personalityName = "Balanced";

bool file_has_content(const std::string& path) {
    std::ifstream in(path, std::ios::binary | std::ios::ate);
    return in && in.tellg() > 0;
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

HumanMovePreference::DecisionBreakdown evaluate(const Stockfish::Position&    pos,
                                                Stockfish::Move               move,
                                                const HumanBias::Personality& personality) {
    HumanMovePreference::DecisionBreakdown row;
    row.use_personality(personality);
    row.development = HumanDevelopment::evaluate(pos, move, personality);
    row.initiative  = HumanInitiative::evaluate(pos, move, personality);
    row.attack      = HumanAttack::evaluate(pos, move, personality);
    row.positional  = HumanPositional::evaluate(pos, move, personality);
    row.sacrifices  = HumanSacrifice::evaluate(pos, move, personality);
    row.kingSafety  = HumanKingSafety::evaluate(pos, move, personality);
    row.space       = HumanSpace::evaluate(pos, move, personality);
    row.tempo       = HumanTempo::evaluate(pos, move, personality);
    row.risk        = HumanRisk::evaluate(pos, move, personality);
    return row;
}

void write_header(std::ofstream& out) {
    out << "FEN,Move,PlayedByHuman,Development,Initiative,Attack,Positional,Sacrifice,"
           "KingSafety,Space,Tempo,Risk,HumanBonus,StockfishScore,Personality,"
           "Feature_Development,Feature_Initiative,Feature_Attack,Feature_Positional,"
           "Feature_Sacrifice,Feature_KingSafety,Feature_Space,Feature_Tempo,Feature_Risk\n";
}

}  // namespace

void set_output_path(const std::string& path) {
    if (!path.empty())
        outputPath = path;
}

void set_personality_name(const std::string& name) {
    if (!name.empty())
        personalityName = name;
}

void export_position(const Stockfish::Position&          pos,
                     const std::vector<Stockfish::Move>& legalMoves,
                     Stockfish::Move                     humanMove,
                     const HumanBias::Personality&       personality) {
    const bool writeHeader = !file_has_content(outputPath);

    std::ofstream out(outputPath, std::ios::app);
    if (!out)
        return;

    if (writeHeader)
        write_header(out);

    const std::string fen = csv_escape(pos.fen());

    for (Stockfish::Move move : legalMoves)
    {
        const HumanMovePreference::DecisionBreakdown row = evaluate(pos, move, personality);
        const HumanFeatureExtraction::HumanFeatures  features =
          HumanFeatureExtraction::extract_features(row);

        out << fen << ','
            << Stockfish::UCIEngine::move(move, pos.is_chess960()) << ','
            << (move == humanMove ? 1 : 0) << ','
            << row.development << ','
            << row.initiative << ','
            << row.attack << ','
            << row.positional << ','
            << row.sacrifices << ','
            << row.kingSafety << ','
            << row.space << ','
            << row.tempo << ','
            << row.risk << ','
            << row.total() << ','
            << 0 << ','
            << csv_escape(personalityName) << ','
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
}

}  // namespace HumanDataset
