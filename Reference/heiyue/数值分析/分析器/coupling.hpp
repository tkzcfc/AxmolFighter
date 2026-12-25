#pragma once

#include "models.hpp"

#include <array>

namespace hy {
inline constexpr std::array<int, 4> couplingXpRates{50, 100, 110, 150};
inline constexpr std::array<int, 4> couplingStaminaRates{5, 10, 50, 100};
inline constexpr std::array<int, 3> couplingGoldFactorRates{50, 100, 150};
inline constexpr std::array<int, 2> couplingDailyDevices{1, 8};
inline constexpr std::array<int, 2> couplingDailyStones{0, 1};

Dataset couplingGrowth(const fs::path& root);
Dataset couplingUpgrades(const fs::path& root);
Dataset couplingJoint(const Dataset& growth, const Dataset& upgrades, int chapter, int grade, int days);
void couplingReport(const fs::path& root);
void couplingCommand(const fs::path& root, const Args& args);
} // namespace hy
