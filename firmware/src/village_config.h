#pragma once

#include <stdint.h>

// Houses on each base board output, in data order from the base board.
// Chain A = D0, B = D1, C = D2, D = D3. Each house consumes three pixels:
// left, front, right. End a chain early with 0 and leave the rest at 0 to
// skip houses that are not installed yet. A chain may hold up to 24 houses.
constexpr uint8_t kMaxChainHouses = 24;
constexpr uint8_t kChains[4][kMaxChainHouses] = {
    {13, 14, 15, 16, 17, 18},      // A, D0
    {1, 2, 6, 3, 4, 5},            // B, D1
    {7, 19, 20, 21, 22, 23, 24},   // C, D2
    {8, 9, 10, 11, 12},            // D, D3
};

// Bench example: only House 13 on chain A, the other outputs idle.
// constexpr uint8_t kChains[4][kMaxChainHouses] = {{13}, {}, {}, {}};
