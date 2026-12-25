#pragma once

#include "models.hpp"

#include <array>
#include <optional>

namespace hy {
struct SupplyBound {
    long long dailyMinimum, dailyShortfall;
    std::optional<long long> coverageDays;
};

SupplyBound supplyBound(long long need, long long dailySupply, int days);

inline constexpr int synchronizedUpgradeCap = 380;
struct UpgradeSupply {
    long long gold, attackFactor, defenseFactor, devices, stones;
};

struct UpgradeCoverage {
    std::array<SupplyBound, 5> bounds{};
    std::optional<long long> coverageDays = 0;
    std::string limits;
};

UpgradeCoverage upgradeCoverage(const Row& target, const UpgradeSupply& supply, int days);
Dataset thresholdGates(const fs::path& root, const Dataset& daily, int days);
Dataset thresholdUpgrades(const fs::path& root, const Dataset& daily, int days);
Dataset thresholdCombat(const fs::path& root);
void thresholdReport(const fs::path& root);
void thresholdCommand(const fs::path& root, const Args& args);
} // namespace hy
