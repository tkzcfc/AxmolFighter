#include "threshold.hpp"

#include <algorithm>
#include <array>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using std::to_string;

struct Resource {
    const char* name;
    const char* income;
    Count UpgradeSupply::*field;
};
constexpr std::array<Resource, 5> resources{{
    {"金币", "基础金币合计", &UpgradeSupply::gold},
    {"攻击因子", "攻击因子", &UpgradeSupply::attackFactor},
    {"防御因子", "防御因子", &UpgradeSupply::defenseFactor},
    {"突破装置", "每日突破装置", &UpgradeSupply::devices},
    {"强化突破石", "每日强化突破石", &UpgradeSupply::stones}
}};

Table upgradeTargets(const fs::path& root) {
    Table targets;
    for (auto& row : investment(root).rows) {
        if (row.at("系统") != "八件同步") continue;
        if (integer(row.at("目标级")) != static_cast<Count>(targets.size()))
            throw std::runtime_error("Discontinuous synchronized upgrade targets");
        const bool last = row.at("边界") == "当前突破界面上限";
        targets.push_back(std::move(row));
        if (last) break;
    }
    if (targets.size() != synchronizedUpgradeCap + 1 || targets.back().at("边界") != "当前突破界面上限")
        throw std::runtime_error("Expected synchronized upgrade limit at +380");
    return targets;
}

struct Scene {
    std::string name;
    UpgradeSupply supply{};
    std::array<int, synchronizedUpgradeCap + 1> reached{};
};

Scene readScene(const Table& rows, std::size_t start, int days) {
    Scene scene;
    scene.name = rows.at(start).at("场景");
    int level = 0;
    for (int day = 1; day <= days; ++day) {
        const auto& row = rows.at(start + day - 1);
        if (row.at("场景") != scene.name || integer(row.at("天")) != day || integer(row.at("模拟天数")) != days)
            throw std::runtime_error("Incomplete daily upgrade trajectory: " + scene.name);
        if (integer(row.at("关卡金币")) != 0)
            throw std::runtime_error("Upgrade thresholds exclude stage gold: " + scene.name);
        for (const auto& resource : resources) {
            const auto income = integer(row.at(resource.income));
            auto& supply = scene.supply.*resource.field;
            if (day == 1) {
                if (integer(row.at(std::string("期初") + resource.name)) != 0)
                    throw std::runtime_error("Expected zero initial upgrade inventory: " + scene.name);
                supply = income;
            }
            if (income < 0 || income != supply)
                throw std::runtime_error("Expected constant nonnegative upgrade supply: " + scene.name);
        }
        const auto current = integer(row.at("八件同步强化级"));
        if (current < level || current > synchronizedUpgradeCap)
            throw std::runtime_error("Invalid synchronized upgrade progression: " + scene.name);
        while (level < current) scene.reached[++level] = day;
    }
    return scene;
}

void appendTarget(Row& row, const Row& target, const Scene& scene, int level, int days) {
    row["场景"] = scene.name;
    row["观察天数"] = to_string(days);
    row["目标级"] = to_string(level);
    row["强化增攻"] = target.at("目标攻击");
    row["强化增防"] = target.at("目标防御");
    row["强化增生命"] = target.at("目标生命");

    const auto coverage = upgradeCoverage(target, scene.supply, days);
    for (std::size_t i = 0; i < resources.size(); ++i) {
        const std::string name = resources[i].name;
        const auto& bound = coverage.bounds[i];
        row["累计" + name] = target.at("累计" + name);
        row["每日" + name] = to_string(scene.supply.*resources[i].field);
        row["日均下界" + name] = to_string(bound.dailyMinimum);
        row["需日补" + name] = to_string(bound.dailyShortfall);
        row["覆盖天数" + name] = bound.coverageDays ? to_string(*bound.coverageDays) : "";
    }
    const auto group = coverage.coverageDays;
    row["整组覆盖天数"] = group ? to_string(*group) : "";
    row["限制资源"] = coverage.limits;

    const int reached = scene.reached[level];
    const auto expected = group && *group <= days ? *group : 0;
    if (reached != expected)
        throw std::runtime_error("Upgrade coverage disagrees with simulation: " + scene.name + " +" + to_string(level));
    row["模拟达到日"] = reached ? to_string(reached) : "";
    row["期末状态"] = reached ? "已达到" : "未达到";
}
} // namespace

UpgradeCoverage upgradeCoverage(const Row& target, const UpgradeSupply& supply, int days) {
    UpgradeCoverage result;
    auto& group = result.coverageDays;
    for (std::size_t i = 0; i < resources.size(); ++i) {
        const auto& resource = resources[i];
        const auto cost = integer(target.at(std::string("累计") + resource.name));
        auto& bound = result.bounds[i];
        bound = supplyBound(cost, supply.*resource.field, days);
        if (!bound.coverageDays) group.reset();
        else if (group) group = std::max(*group, *bound.coverageDays);
    }
    // 空值表示有需求但无供给；它比任意有限天数更优先成为限制条件。
    for (std::size_t i = 0; i < resources.size(); ++i) {
        if (result.bounds[i].coverageDays != group || group == 0) continue;
        if (!result.limits.empty()) result.limits += '|';
        result.limits += resources[i].name;
    }
    return result;
}

Dataset thresholdUpgrades(const fs::path& root, const Dataset& daily, int days) {
    if (days < 1 || days > 365 || daily.rows.size() != 4 * static_cast<std::size_t>(days))
        throw std::invalid_argument("Expected four complete daily simulation scenarios");
    Dataset result{{"场景", "观察天数", "目标级", "强化增攻", "强化增防", "强化增生命"}, {}};
    for (const auto& resource : resources)
        for (const auto* prefix : {"累计", "每日", "日均下界", "需日补", "覆盖天数"})
            result.columns.push_back(std::string(prefix) + resource.name);
    result.columns.insert(result.columns.end(), {"整组覆盖天数", "限制资源", "模拟达到日", "期末状态"});

    const auto targets = upgradeTargets(root);
    std::set<std::string> seen;
    for (std::size_t start = 0; start < daily.rows.size(); start += days) {
        const auto scene = readScene(daily.rows, start, days);
        if (!seen.insert(scene.name).second) throw std::runtime_error("Duplicate upgrade scenario: " + scene.name);
        for (int level = 1; level <= synchronizedUpgradeCap; ++level)
            appendTarget(result.rows.emplace_back(), targets[level], scene, level, days);
    }
    return result;
}
} // namespace hy
