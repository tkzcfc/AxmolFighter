#pragma once

#include "models.hpp"

#include <array>

namespace hy {
inline constexpr std::array<int, 4> sensitivityRates{50, 90, 110, 150};
long long sensitivityScale(long long base, int percent);
Dataset sensitivityGrowth(const fs::path& root);
Dataset sensitivityUpgrades(const fs::path& root);
Dataset sensitivityCombat(const fs::path& root);
void sensitivityReport(const fs::path& root);
void sensitivityCommand(const fs::path& root, const Args& args);
} // namespace hy
