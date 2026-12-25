#include "coupling.hpp"
#include "sensitivity.hpp"
#include "threshold.hpp"

#include <algorithm>
#include <map>
#include <stdexcept>
#include <tuple>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using std::to_string;

constexpr int horizon = 365;
constexpr const char* scenario = "挂机＋材料";

struct Baseline {
    UpgradeSupply supply{};
    int endGrade = 0;
    // +0 是未强化基线，不作为试算目标输出。
    Table targets{{{"强化增攻", "0"}, {"强化增防", "0"}, {"强化增生命", "0"}}};
};

Baseline loadBaseline(const fs::path& root) {
    const auto daily = simulation(root, false, {"days=" + to_string(horizon)});
    Baseline base;
    for (auto& row : thresholdUpgrades(root, daily, horizon).rows) {
        if (row.at("场景") != scenario) continue;
        const auto grade = integer(row.at("目标级"));
        if (grade != static_cast<Count>(base.targets.size()) || grade > synchronizedUpgradeCap)
            throw std::runtime_error("Unexpected upgrade sensitivity target sequence");
        const auto& days = row.at("整组覆盖天数");
        if (!days.empty() && integer(days) <= horizon) base.endGrade = static_cast<int>(grade);
        base.targets.push_back(std::move(row));
    }
    if (base.targets.size() != synchronizedUpgradeCap + 1)
        throw std::runtime_error("Incomplete upgrade sensitivity baseline");

    const auto& first = base.targets[1];
    base.supply = {integer(first.at("每日金币")), integer(first.at("每日攻击因子")),
                   integer(first.at("每日防御因子")), integer(first.at("每日突破装置")),
                   integer(first.at("每日强化突破石"))};
    if (base.supply.attackFactor != base.supply.defenseFactor || base.supply.stones != 0)
        throw std::runtime_error("Upgrade sensitivity requires equal factor supplies and zero daily stones");

    const auto last = std::find_if(daily.rows.begin(), daily.rows.end(), [](const Row& row) {
        return row.at("场景") == scenario && integer(row.at("天")) == horizon;
    });
    if (last == daily.rows.end() || integer(last->at("八件同步强化级")) != base.endGrade)
        throw std::runtime_error("Upgrade sensitivity baseline disagrees with final simulated grade");
    for (const auto* stat : {"强化增攻", "强化增防", "强化增生命"})
        if (last->at(stat) != base.targets[base.endGrade].at(stat))
            throw std::runtime_error("Upgrade sensitivity baseline disagrees with final simulated gains");
    return base;
}

struct Trial {
    UpgradeSupply supply;
    int endGrade = 0;
    std::vector<UpgradeCoverage> targets;
};

Trial evaluateTrial(const Baseline& base, const UpgradeSupply& supply) {
    Trial trial{supply, 0, {}};
    trial.targets.resize(synchronizedUpgradeCap + 1);
    for (int grade = 1; grade <= synchronizedUpgradeCap; ++grade) {
        trial.targets[grade] = upgradeCoverage(base.targets[grade], supply, horizon);
        const auto days = trial.targets[grade].coverageDays;
        const auto previous = trial.targets[grade - 1].coverageDays;
        if (days && (!previous || *days < *previous))
            throw std::runtime_error("Upgrade coverage must be nondecreasing across grades");
        if (days && *days <= horizon) trial.endGrade = grade;
    }
    return trial;
}

// 属性取各自期末档相对 +0 的增量，与当前要观察的目标级无关。
void appendGains(Row& summary, const Baseline& base, int grade, const std::string& prefix) {
    for (const std::string stat : {"增攻", "增防", "增生命"})
        summary[prefix + stat] = base.targets[grade].at("强化" + stat);
}

std::string dayText(std::optional<Count> days) {
    return days ? to_string(*days) : "";
}

struct Axis {
    const char* name;
    Count UpgradeSupply::*field;
    bool bothFactors = false;
};

void appendTrial(Table& rows, const Baseline& base, Axis axis, Count value, const std::string& percent) {
    auto supply = base.supply;
    supply.*axis.field = value;
    if (axis.bothFactors) supply.defenseFactor = value;

    const auto trial = evaluateTrial(base, supply);
    Row summary{{"参数", axis.name}, {"比例百分数", percent},
                {"基准值", to_string(base.supply.*axis.field)}, {"试算值", to_string(value)},
                {"基准期末强化", to_string(base.endGrade)}, {"试算期末强化", to_string(trial.endGrade)},
                {"强化级差", to_string(trial.endGrade - base.endGrade)}};
    appendGains(summary, base, base.endGrade, "基准");
    appendGains(summary, base, trial.endGrade, "试算");
    for (int grade = 1; grade <= synchronizedUpgradeCap; ++grade) {
        const auto& target = base.targets[grade];
        const auto& original = target.at("整组覆盖天数");
        const auto days = trial.targets[grade].coverageDays;
        auto& row = rows.emplace_back(summary);
        row["目标级"] = to_string(grade);
        row["基准覆盖天数"] = original;
        row["试算覆盖天数"] = dayText(days);
        row["覆盖天数差"] = days && !original.empty() ? to_string(*days - integer(original)) : "";
        row["基准限制资源"] = target.at("限制资源");
        row["试算限制资源"] = trial.targets[grade].limits;
    }
}

using GridKey = std::tuple<int, int, int, int>;
using Grid = std::map<GridKey, Trial>;

Grid upgradeGrid(const Baseline& base) {
    if (base.supply.gold <= 0 || base.supply.attackFactor <= 0 || base.supply.devices != 8)
        throw std::runtime_error("Unexpected daily supply for upgrade coupling baseline");
    Grid grid;
    for (const int gold : couplingGoldFactorRates) {
        for (const int factors : couplingGoldFactorRates) {
            UpgradeSupply supply{sensitivityScale(base.supply.gold, gold),
                                 sensitivityScale(base.supply.attackFactor, factors),
                                 sensitivityScale(base.supply.defenseFactor, factors), 0, 0};
            for (const int devices : couplingDailyDevices) {
                supply.devices = devices;
                for (const int stones : couplingDailyStones) {
                    supply.stones = stones;
                    grid.emplace(GridKey{gold, factors, devices, stones}, evaluateTrial(base, supply));
                }
            }
        }
    }
    const auto& original = grid.at({100, 100, 8, 0});
    if (original.endGrade != base.endGrade)
        throw std::runtime_error("Upgrade coupling baseline disagrees with simulated end grade");
    for (int grade = 1; grade <= synchronizedUpgradeCap; ++grade) {
        const auto& target = original.targets[grade];
        if (dayText(target.coverageDays) != base.targets[grade].at("整组覆盖天数") ||
            target.limits != base.targets[grade].at("限制资源"))
            throw std::runtime_error("Upgrade coupling baseline disagrees with threshold coverage");
    }
    return grid;
}

void appendCombination(Table& rows, const Baseline& base, const Grid& grid, const GridKey& key, const Trial& combo) {
    const auto [gold, factors, devices, stones] = key;
    // 四个角固定同样的装置和石头日供，只改变金币与双因子。
    const auto& reference = grid.at({100, 100, devices, stones});
    const auto& goldOnly = grid.at({gold, 100, devices, stones});
    const auto& factorsOnly = grid.at({100, factors, devices, stones});
    Row summary{{"金币百分数", to_string(gold)}, {"双因子百分数", to_string(factors)},
                {"每日突破装置", to_string(devices)}, {"每日强化突破石", to_string(stones)},
                {"每日金币", to_string(combo.supply.gold)}, {"每日攻击因子", to_string(combo.supply.attackFactor)},
                {"每日防御因子", to_string(combo.supply.defenseFactor)}, {"期末强化", to_string(combo.endGrade)}};
    appendGains(summary, base, combo.endGrade, "期末");
    constexpr std::array<const char*, 5> columns{
        "金币覆盖日", "攻击因子覆盖日", "防御因子覆盖日", "装置覆盖日", "石头覆盖日"};
    for (int grade = 1; grade <= synchronizedUpgradeCap; ++grade) {
        const auto& target = combo.targets[grade];
        const auto baseline = reference.targets[grade].coverageDays;
        const auto g = goldOnly.targets[grade].coverageDays;
        const auto f = factorsOnly.targets[grade].coverageDays;
        const auto days = target.coverageDays;
        auto& row = rows.emplace_back(summary);
        row["目标级"] = to_string(grade);
        for (std::size_t i = 0; i < columns.size(); ++i)
            row[columns[i]] = dayText(target.bounds[i].coverageDays);
        row["同材料基准日"] = dayText(baseline);
        row["仅改金币日"] = dayText(g);
        row["仅改双因子日"] = dayText(f);
        row["组合覆盖日"] = dayText(days);
        row["覆盖日差"] = days && baseline ? to_string(*days - *baseline) : "";
        row["交互天数"] = days && g && f && baseline ? to_string((*days - *g) - (*f - *baseline)) : "";
        row["限制资源"] = target.limits;
    }
}
} // namespace

Dataset sensitivityUpgrades(const fs::path& root) {
    const auto base = loadBaseline(root);
    Dataset result{{"参数", "比例百分数", "基准值", "试算值", "目标级", "基准覆盖天数", "试算覆盖天数",
                    "覆盖天数差", "基准限制资源", "试算限制资源", "基准期末强化", "试算期末强化", "强化级差",
                    "基准增攻", "试算增攻", "基准增防", "试算增防", "基准增生命", "试算增生命"}, {}};
    constexpr std::array<Axis, 5> axes{{
        {"每日金币", &UpgradeSupply::gold}, {"攻击因子", &UpgradeSupply::attackFactor},
        {"防御因子", &UpgradeSupply::defenseFactor}, {"双因子", &UpgradeSupply::attackFactor, true},
        {"突破装置", &UpgradeSupply::devices}
    }};
    constexpr std::array<int, 4> stones{1, 2, 4, 8};
    result.rows.reserve((axes.size() * sensitivityRates.size() + stones.size()) * synchronizedUpgradeCap);
    for (const auto& axis : axes) {
        const auto original = base.supply.*axis.field;
        if (original <= 0) throw std::runtime_error("Expected a positive baseline for percentage scaling");
        for (const int rate : sensitivityRates)
            appendTrial(result.rows, base, axis, sensitivityScale(original, rate), to_string(rate));
    }
    for (const int value : stones)
        appendTrial(result.rows, base, {"强化突破石", &UpgradeSupply::stones}, value, "");
    return result;
}

Dataset couplingUpgrades(const fs::path& root) {
    const auto base = loadBaseline(root);
    const auto grid = upgradeGrid(base);
    Dataset result{{"金币百分数", "双因子百分数", "每日突破装置", "每日强化突破石", "每日金币", "每日攻击因子",
                    "每日防御因子", "目标级", "金币覆盖日", "攻击因子覆盖日", "防御因子覆盖日", "装置覆盖日",
                    "石头覆盖日", "同材料基准日", "仅改金币日", "仅改双因子日", "组合覆盖日", "覆盖日差",
                    "交互天数", "限制资源", "期末强化", "期末增攻", "期末增防", "期末增生命"}, {}};
    result.rows.reserve(grid.size() * synchronizedUpgradeCap);
    for (const auto& [key, trial] : grid) appendCombination(result.rows, base, grid, key, trial);
    return result;
}
} // namespace hy
