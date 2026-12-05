#pragma once

#include <stdint.h>

// List only installed trays in the physical data order from the XIAO.
// Each tray consumes three pixels: left, front, right.
constexpr uint8_t kConnectedHouses[] = {9, 19};
