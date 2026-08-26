/*
  Wrapper to integrate HumanBias into the Stockfish build system.

  This file exists because the upstream Makefile only compiles sources listed
  in its SRCS variable.
*/

#include "human_bias.h"

namespace HumanBias {

// Provide the symbol expected by the wrapper TU.
// This forces the linker to include human/human_bias.o in the final binary.
Value evaluate(const Stockfish::Position& pos);

}  // namespace HumanBias
