/*
  HumanBias module

  This module is currently a stub for future human-style evaluation terms.
*/

#include "human_bias.h"

#include <algorithm>
#include <sstream>


#include "../attacks.h"
#include "../bitboard.h"
#include "../types.h"
#include "../misc.h"


namespace HumanBias {

Personality balanced_personality() {
    Personality p;
    p.rerankMargin = Stockfish::Value(25);
    p.maxScoreLoss = Stockfish::Value(25);
    return p;
}

Personality aggressive_personality() {
    Personality p;
    p.type              = PersonalityType::Aggressive;
    p.rerankMargin      = Stockfish::Value(140);
    p.maxScoreLoss      = Stockfish::Value(125);
    p.developmentWeight = 110;
    p.attackWeight      = 170;
    p.initiativeWeight  = 155;
    p.sacrificeWeight   = 185;
    p.kingSafetyWeight  = 85;
    p.tempoWeight       = 135;
    p.positionalWeight  = 80;
    p.spaceWeight       = 110;
    p.riskWeight        = 145;
    p.willingnessToSacrifice = 175;
    p.preferredComplexity    = 165;
    p.preferredKingAttacks   = 170;
    p.preferredInitiative    = 155;
    p.positionalTolerance    = 80;
    p.openingPreference      = 125;
    p.endgamePreference      = 85;
    return p;
}

Personality positional_personality() {
    Personality p;
    p.type              = PersonalityType::Positional;
    p.rerankMargin      = Stockfish::Value(20);
    p.maxScoreLoss      = Stockfish::Value(18);
    p.developmentWeight = 105;
    p.positionalWeight  = 130;
    p.spaceWeight       = 120;
    p.kingSafetyWeight  = 110;
    p.attackWeight      = 85;
    p.sacrificeWeight   = 70;
    p.riskWeight        = 80;
    p.willingnessToSacrifice = 65;
    p.preferredComplexity    = 65;
    p.preferredKingAttacks   = 80;
    p.preferredInitiative    = 85;
    p.positionalTolerance    = 140;
    p.openingPreference      = 95;
    p.endgamePreference      = 115;
    return p;
}

Personality romantic_personality() {
    Personality p;
    p.type              = PersonalityType::Romantic;
    p.rerankMargin      = Stockfish::Value(175);
    p.maxScoreLoss      = Stockfish::Value(160);
    p.developmentWeight = 115;
    p.attackWeight      = 185;
    p.initiativeWeight  = 170;
    p.sacrificeWeight   = 215;
    p.kingSafetyWeight  = 70;
    p.tempoWeight       = 145;
    p.positionalWeight  = 65;
    p.spaceWeight       = 100;
    p.riskWeight        = 165;
    p.willingnessToSacrifice = 210;
    p.preferredComplexity    = 185;
    p.preferredKingAttacks   = 190;
    p.preferredInitiative    = 175;
    p.positionalTolerance    = 65;
    p.openingPreference      = 140;
    p.endgamePreference      = 65;
    return p;
}

Personality endgame_specialist_personality() {
    Personality p;
    p.type              = PersonalityType::EndgameSpecialist;
    p.rerankMargin      = Stockfish::Value(20);
    p.maxScoreLoss      = Stockfish::Value(15);
    p.developmentWeight = 75;
    p.attackWeight      = 75;
    p.initiativeWeight  = 80;
    p.sacrificeWeight   = 45;
    p.kingSafetyWeight  = 120;
    p.positionalWeight  = 135;
    p.spaceWeight       = 125;
    p.tempoWeight       = 95;
    p.riskWeight        = 65;
    p.willingnessToSacrifice = 45;
    p.preferredComplexity    = 55;
    p.preferredKingAttacks   = 65;
    p.preferredInitiative    = 80;
    p.positionalTolerance    = 150;
    p.openingPreference      = 60;
    p.endgamePreference      = 170;
    return p;
}

Personality pragmatic_personality() {
    Personality p;
    p.type              = PersonalityType::Pragmatic;
    p.rerankMargin      = Stockfish::Value(15);
    p.maxScoreLoss      = Stockfish::Value(10);
    p.developmentWeight = 95;
    p.attackWeight      = 80;
    p.initiativeWeight  = 90;
    p.sacrificeWeight   = 40;
    p.kingSafetyWeight  = 130;
    p.positionalWeight  = 120;
    p.spaceWeight       = 105;
    p.tempoWeight       = 90;
    p.riskWeight        = 50;
    p.willingnessToSacrifice = 35;
    p.preferredComplexity    = 40;
    p.preferredKingAttacks   = 70;
    p.preferredInitiative    = 85;
    p.positionalTolerance    = 125;
    p.openingPreference      = 90;
    p.endgamePreference      = 130;
    return p;
}

Personality gotham_chess_personality() {
    Personality p;
    p.type                   = PersonalityType::GothamChess;
    p.rerankMargin           = Stockfish::Value(95);
    p.maxScoreLoss           = Stockfish::Value(85);
    p.developmentWeight      = 120;
    p.attackWeight           = 145;
    p.initiativeWeight       = 140;
    p.sacrificeWeight        = 135;
    p.kingSafetyWeight       = 100;
    p.tempoWeight            = 125;
    p.positionalWeight       = 95;
    p.spaceWeight            = 105;
    p.riskWeight             = 125;
    p.willingnessToSacrifice = 140;
    p.preferredComplexity    = 145;
    p.preferredKingAttacks   = 145;
    p.preferredInitiative    = 140;
    p.positionalTolerance    = 95;
    p.openingPreference      = 125;
    p.endgamePreference      = 95;
    return p;
}

Personality magnus_carlsen_personality() {
    Personality p;
    p.type                   = PersonalityType::MagnusCarlsen;
    p.rerankMargin           = Stockfish::Value(35);
    p.maxScoreLoss           = Stockfish::Value(30);
    p.developmentWeight      = 110;
    p.attackWeight           = 95;
    p.initiativeWeight       = 115;
    p.sacrificeWeight        = 80;
    p.kingSafetyWeight       = 120;
    p.positionalWeight       = 145;
    p.spaceWeight            = 135;
    p.tempoWeight            = 105;
    p.riskWeight             = 85;
    p.willingnessToSacrifice = 85;
    p.preferredComplexity    = 95;
    p.preferredKingAttacks   = 95;
    p.preferredInitiative    = 115;
    p.positionalTolerance    = 145;
    p.openingPreference      = 105;
    p.endgamePreference      = 175;
    return p;
}

Personality witty_alien_personality() {
    Personality p;
    p.type                   = PersonalityType::WittyAlien;
    p.rerankMargin           = Stockfish::Value(155);
    p.maxScoreLoss           = Stockfish::Value(140);
    p.developmentWeight      = 130;
    p.attackWeight           = 185;
    p.initiativeWeight       = 175;
    p.sacrificeWeight        = 210;
    p.kingSafetyWeight       = 75;
    p.positionalWeight       = 65;
    p.spaceWeight            = 85;
    p.tempoWeight            = 145;
    p.riskWeight             = 160;
    p.willingnessToSacrifice = 205;
    p.preferredComplexity    = 180;
    p.preferredKingAttacks   = 185;
    p.preferredInitiative    = 175;
    p.positionalTolerance    = 65;
    p.openingPreference      = 145;
    p.endgamePreference      = 75;
    return p;
}

Features extract_features(const Stockfish::Position& pos) {
    // Activity is kept intentionally small (around -50..+50 centipawns).
    // Positive values favor the side to move (same convention as Stockfish::Value).
    Features f{};

    const Stockfish::Color us   = pos.side_to_move();
    const Stockfish::Color them = ~us;

    auto knight_activity = [&](Stockfish::Color c) -> int {
        // Centralization: reward knights closer to the board center.
        // Use fixed squares (d/e files and 4/5 ranks in 0-based internal indexing via helpers).
        int                 score   = 0;
        Stockfish::Bitboard knights = pos.pieces(c, Stockfish::KNIGHT);

        while (knights)
        {
            Stockfish::Square s    = Stockfish::pop_lsb(knights);
            int               file = Stockfish::file_of(s);
            int               rank = Stockfish::rank_of(s);

            // Convert to 0..7 coordinates relative to White for symmetric scoring.
            int rf = rank;
            if (c == Stockfish::BLACK)
                rf = 7 - rf;

            // Knight centralization targets: d/e files (3/4) and 4/5 ranks (3/4 in 0-based rf)
            bool onCenterFile = (file == Stockfish::FILE_D || file == Stockfish::FILE_E);
            bool onCenterRank = (rf == 3 || rf == 4);
            bool onNearCenter =
              (file >= Stockfish::FILE_C && file <= Stockfish::FILE_F) && (rf >= 2 && rf <= 5);

            if (onCenterFile && onCenterRank)
                score += 8;
            else if (onCenterFile || onCenterRank)
                score += 5;
            else if (onNearCenter)
                score += 3;
            else
                score += 1;
        }

        return score;
    };

    auto bishop_mobility = [&](Stockfish::Color c) -> int {
        int                 score   = 0;
        Stockfish::Bitboard bishops = pos.pieces(c, Stockfish::BISHOP);
        while (bishops)
        {
            Stockfish::Square s = Stockfish::pop_lsb(bishops);
            // Mobility = number of squares bishops attack on current occupancy.
            // Keep it small by scaling down.
            Stockfish::Bitboard attacks =
              Stockfish::Attacks::attacks_bb<Stockfish::BISHOP>(s, pos.pieces());


            int mob = Stockfish::popcount(attacks);
            score += mob / 3;  // heuristic scaling
        }
        return score;
    };

    auto queen_activity = [&](Stockfish::Color c) -> int {
        int                 score  = 0;
        Stockfish::Bitboard queens = pos.pieces(c, Stockfish::QUEEN);
        while (queens)
        {
            Stockfish::Square   s = Stockfish::pop_lsb(queens);
            Stockfish::Bitboard attacks =
              Stockfish::Attacks::attacks_bb<Stockfish::QUEEN>(s, pos.pieces());
            int mob = Stockfish::popcount(attacks);
            score += mob / 4;  // smaller scaling than bishops
        }
        return score;
    };

    auto rook_activity = [&](Stockfish::Color c) -> int {
        int score = 0;

        // Determine open/semi-open files for rooks.
        for (Stockfish::Square s = Stockfish::SQ_A1; s <= Stockfish::SQ_H8; ++s)
        {
            // no-op; just to ensure Square iteration is well-formed; will not execute
            (void) s;
            break;
        }

        // Compute file pawn presence.
        for (int file = Stockfish::FILE_A; file <= Stockfish::FILE_H; ++file)
        {
            Stockfish::Bitboard fileMask    = Stockfish::file_bb(Stockfish::File(file));
            bool                hasOwnPawns = bool(pos.pieces(c, Stockfish::PAWN) & fileMask);
            bool                hasOppPawns = bool(pos.pieces(them, Stockfish::PAWN) & fileMask);

            // For each rook on that file, apply file-based bonus.
            Stockfish::Bitboard rooksOnFile = pos.pieces(c, Stockfish::ROOK) & fileMask;
            while (rooksOnFile)
            {
                Stockfish::Square rsq = Stockfish::pop_lsb(rooksOnFile);
                if (!hasOwnPawns && !hasOppPawns)
                    score += 12;  // open file
                else if (!hasOwnPawns && hasOppPawns)
                    score += 7;  // semi-open file
                else
                    score += 3;  // closed file

                // Also add small mobility component.
                Stockfish::Bitboard attacks =
                  Stockfish::Attacks::attacks_bb<Stockfish::ROOK>(rsq, pos.pieces());


                score += Stockfish::popcount(attacks) / 5;
            }
        }

        return score;
    };

    // ---------------------------
    // Piece Activity (already implemented)
    // ---------------------------

    const int n = knight_activity(us) - knight_activity(them);
    const int b = bishop_mobility(us) - bishop_mobility(them);
    const int q = queen_activity(us) - queen_activity(them);
    const int r = rook_activity(us) - rook_activity(them);

    int combined = 0;
    combined += n * 2;
    combined += b * 1;
    combined += r * 2;
    combined += q * 1;
    combined = std::clamp(combined, -50, 50);

    f.pieceActivity = combined;

    // ---------------------------
    // Space (new deterministic heuristic)
    // ---------------------------

    auto space_for = [&](Stockfish::Color c) -> int {
        int score = 0;

        Stockfish::Bitboard allPieces = pos.pieces();
        (void) allPieces;

        // Reward pieces controlling central squares (d4/e4/d5/e5).
        // Count piece occurrences on those squares (fast) rather than attack maps.
        // This keeps it deterministic and lightweight.
        Stockfish::Square d4 = Stockfish::SQ_D4;
        Stockfish::Square e4 = Stockfish::SQ_E4;
        Stockfish::Square d5 = Stockfish::SQ_D5;
        Stockfish::Square e5 = Stockfish::SQ_E5;

        Stockfish::Bitboard center = Stockfish::square_bb(d4) | Stockfish::square_bb(e4)
                                   | Stockfish::square_bb(d5) | Stockfish::square_bb(e5);

        // Pieces on/within the center: count all piece types for color c.
        Stockfish::Bitboard centerPieces = 0;
        for (Stockfish::PieceType pt = Stockfish::PAWN; pt <= Stockfish::KING; ++pt)
        {
            centerPieces |= pos.pieces(c, pt) & center;
        }
        score += 4 * Stockfish::popcount(centerPieces);

        // Reward advanced pawns:
        // - White pawns on 4th rank and beyond (rank index >= 3)
        // - Black pawns on 5th rank and beyond (rank index <= 4)
        Stockfish::Bitboard pawns = pos.pieces(c, Stockfish::PAWN);
        while (pawns)
        {
            Stockfish::Square s  = Stockfish::pop_lsb(pawns);
            int               rk = Stockfish::rank_of(s);  // 0..7 (0 = 1st rank)

            if (c == Stockfish::WHITE)
            {
                if (rk >= 3)
                    score += 6 + 2 * (rk - 3);  // stronger for more advanced pawns
            }
            else
            {
                if (rk <= 4)
                    score += 6 + 2 * (4 - rk);
            }
        }

        // Reward pieces occupying the opponent's half of the board.
        // Define opponent half:
        // - if c==WHITE, ranks 5..8 (indices 4..7)
        // - if c==BLACK, ranks 1..4 (indices 0..3)
        Stockfish::Bitboard half = 0;
        if (c == Stockfish::WHITE)
        {
            for (int rk = 4; rk <= 7; ++rk)
                half |= Stockfish::rank_bb(Stockfish::Rank(rk));
        }
        else
        {
            for (int rk = 0; rk <= 3; ++rk)
                half |= Stockfish::rank_bb(Stockfish::Rank(rk));
        }

        Stockfish::Bitboard occHalf = pos.pieces(c) & half;
        score += 3 * Stockfish::popcount(occHalf);

        // Penalize cramped positions: many own pieces remaining on back rank.
        // Back rank indices: 0 for White (rank 1), 7 for Black (rank 8)
        int                 backRank = (c == Stockfish::WHITE) ? 0 : 7;
        Stockfish::Bitboard back     = Stockfish::rank_bb(Stockfish::Rank(backRank));


        int backCount = Stockfish::popcount(pos.pieces(c) & back);
        score -= 5 * backCount;

        return std::clamp(score, -50, 50);
    };

    // Space sign convention: positive for side to move.
    int space_us   = space_for(us);
    int space_them = space_for(them);
    int spaceScore = std::clamp(space_us - space_them, -50, 50);
    f.space        = spaceScore;

    // ---------------------------
    // King Attack (already computed below)
    // ---------------------------


    // Deterministic heuristic: looks at how strongly the side attacks squares in
    // the enemy king zone, penalizes with a weak pawn shield, and adds bonuses
    // for open/semi-open files adjacent to the enemy king.


    // ---------------------------
    // kingAttack (computed now; initiative/compensation/space not present in this code)
    // ---------------------------

    auto kingAttack_for = [&](Stockfish::Color attacker, Stockfish::Square enemyKing) -> int {
        Stockfish::Color defender = ~attacker;
        (void) defender;

        Stockfish::Square kAtt = pos.square<Stockfish::KING>(attacker);

        // Enemy king zone (3x3)
        int kf = Stockfish::file_of(enemyKing);
        int kr = Stockfish::rank_of(enemyKing);

        Stockfish::Bitboard zone = 0;
        for (int df = -1; df <= 1; ++df)
            for (int dr = -1; dr <= 1; ++dr)
            {
                int nf = kf + df;
                int nr = kr + dr;
                if (nf < 0 || nf > 7 || nr < 0 || nr > 7)
                    continue;
                zone |= Stockfish::square_bb(
                  Stockfish::make_square(Stockfish::File(nf), Stockfish::Rank(nr)));
            }

        // Attacks by attacker into zone
        Stockfish::Bitboard occ     = pos.pieces();
        Stockfish::Bitboard attacks = 0;

        auto add_attacks = [&](Stockfish::PieceType pt) {
            Stockfish::Bitboard bb = pos.pieces(attacker, pt);
            while (bb)
            {
                Stockfish::Square s = Stockfish::pop_lsb(bb);
                switch (pt)
                {
                case Stockfish::KNIGHT :
                    attacks |= Stockfish::Attacks::attacks_bb<Stockfish::KNIGHT>(s, occ);
                    break;
                case Stockfish::BISHOP :
                    attacks |= Stockfish::Attacks::attacks_bb<Stockfish::BISHOP>(s, occ);
                    break;
                case Stockfish::ROOK :
                    attacks |= Stockfish::Attacks::attacks_bb<Stockfish::ROOK>(s, occ);
                    break;
                case Stockfish::QUEEN :
                    attacks |= Stockfish::Attacks::attacks_bb<Stockfish::QUEEN>(s, occ);
                    break;
                case Stockfish::PAWN :
                    attacks |= Stockfish::Attacks::attacks_bb<Stockfish::PAWN>(s, attacker);
                    break;
                default :
                    break;
                }
            }
        };

        add_attacks(Stockfish::KNIGHT);
        add_attacks(Stockfish::BISHOP);
        add_attacks(Stockfish::ROOK);
        add_attacks(Stockfish::QUEEN);
        add_attacks(Stockfish::PAWN);

        const int attackingInZone = Stockfish::popcount(attacks & zone);

        // Open/semi-open adjacent files to enemy king.
        // If attacker has a rook/queen on adjacent file, reward more.
        int ef = Stockfish::file_of(enemyKing);


        Stockfish::Bitboard enemyPawns    = pos.pieces(defender, Stockfish::PAWN);
        Stockfish::Bitboard attackerPawns = pos.pieces(attacker, Stockfish::PAWN);

        int fileBonus = 0;
        for (int df = -1; df <= 1; ++df)
        {
            int adjF = ef + df;
            if (adjF < 0 || adjF > 7)
                continue;

            Stockfish::File     adjFile = Stockfish::File(adjF);
            Stockfish::Bitboard fMask   = Stockfish::file_bb(adjFile);

            bool hasAttP = bool(attackerPawns & fMask);
            bool hasDefP = bool(enemyPawns & fMask);

            int s = 0;
            if (!hasAttP && !hasDefP)
                s = 8;  // open
            else if (!hasAttP && hasDefP)
                s = 4;  // semi-open
            else
                s = 1;

            // If attacker has rook/queen on that file, amplify.
            Stockfish::Bitboard major =
              (pos.pieces(attacker, Stockfish::ROOK) | pos.pieces(attacker, Stockfish::QUEEN))
              & fMask;
            if (major)
                s += 4;

            fileBonus += s;
        }

        // Weak pawn shield: count defender pawns on squares in front of enemy king.
        // Determine direction defender pawns move.
        int                 pawnDir = (defender == Stockfish::WHITE) ? 1 : -1;
        Stockfish::Bitboard shield  = 0;
        for (int df = -1; df <= 1; ++df)
            for (int dr = 1; dr <= 2; ++dr)
            {
                int nf = kf + df;
                int nr = kr + pawnDir * dr;
                if (nf < 0 || nf > 7 || nr < 0 || nr > 7)
                    continue;
                shield |= Stockfish::square_bb(
                  Stockfish::make_square(Stockfish::File(nf), Stockfish::Rank(nr)));
            }

        int covered        = Stockfish::popcount(shield & enemyPawns);
        int shieldWeakness = 6 - covered;  // 0..6 (positive means weaker)

        // King proximity bonus: if attacker's king is close to enemy king, encourage.
        int kf2       = Stockfish::file_of(kAtt);
        int kr2       = Stockfish::rank_of(kAtt);
        int manhattan = std::abs(kf2 - kf) + std::abs(kr2 - kr);
        int proximity = std::clamp(8 - manhattan, 0, 8);

        int score = 0;
        score += attackingInZone * 3;
        score += fileBonus;
        score += shieldWeakness * 2;
        score += proximity;

        return std::clamp(score, -50, 50);
    };

    // Compute from both sides and set sign as us - them.
    Stockfish::Square kUs   = pos.square<Stockfish::KING>(us);
    Stockfish::Square kThem = pos.square<Stockfish::KING>(them);

    int ka       = kingAttack_for(us, kThem) - kingAttack_for(them, kUs);
    ka           = std::clamp(ka, -50, 50);
    f.kingAttack = ka;

    return f;
}

std::string debug_features(const Stockfish::Position& pos) {
    const Features f = extract_features(pos);

    std::ostringstream ss;
    ss << "PieceActivity: " << f.pieceActivity << "\n";
    ss << "KingAttack: " << f.kingAttack << "\n";
    ss << "Initiative: " << f.initiative << "\n";
    ss << "Space: " << f.space << "\n";
    ss << "Compensation: " << f.compensation;
    return ss.str();
}

Value evaluate(const Stockfish::Position& pos, const Personality& personality) {

    const Features f = extract_features(pos);

    // Convert feature ranges roughly [-50,+50] into a weighted centipawn-like score.
    // Keep scaling conservative to avoid affecting search in this phase.
    // Result is clamped to Stockfish's typical evaluation range.
    const int weighted =
      (f.pieceActivity * personality.pieceActivityWeight
       + f.initiative * personality.initiativeWeight + f.kingAttack * personality.kingAttackWeight
       + f.space * personality.spaceWeight + f.compensation * personality.compensationWeight)
      / 100;

    return std::clamp(weighted, Stockfish::VALUE_TB_LOSS_IN_MAX_PLY + 1,
                      Stockfish::VALUE_TB_WIN_IN_MAX_PLY - 1);
}


}  // namespace HumanBias
