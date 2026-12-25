#pragma once

#include "threshold.hpp"

#include <array>
#include <cstddef>

namespace hy {
inline constexpr int architectureDefaultDays = 186;
inline constexpr int architectureHorizon = 365;
inline constexpr std::array<int, 4> architecturePeriods{90, 120, architectureDefaultDays, architectureHorizon};

struct ArchitectureResource {
    const char* name;
    const char* demand;
};

// 前两项对应经验与体力，后续强化资源顺序与 UpgradeSupply 和回放的结构化绑定一致。
inline constexpr std::size_t architectureUpgradeOffset = 2;
inline constexpr std::array<ArchitectureResource, 7> architectureResources{{
    {"经验", "沿途经验下界"}, {"体力", "累计体力"}, {"金币", "累计金币"}, {"攻击因子", "累计攻击因子"},
    {"防御因子", "累计防御因子"}, {"突破装置", "累计突破装置"}, {"强化突破石", "累计强化突破石"}
}};

struct ArchitectureBase {
    Dataset anchors;
    Table upgrades;
};

struct ArchitecturePlan {
    Dataset budgets, replay;
};

ArchitectureBase architectureBase(const fs::path& root);
ArchitecturePlan architecturePlan(const fs::path& root, const ArchitectureBase& base, int days);
void architectureCommand(const fs::path& root, const Args& args);
void architectureReport(const fs::path& root);
} // namespace hy
