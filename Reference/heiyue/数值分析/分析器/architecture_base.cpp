#include "architecture.hpp"

#include "bottleneck.hpp"

#include <array>
#include <limits>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using std::to_string;
using Count = long long;
constexpr auto preset = "挂机＋材料";

Table presetRows(Dataset thresholds, std::size_t expected) {
    Table rows;
    for (auto& row : thresholds.rows) {
        if (row.at("场景") != preset) continue;
        if (integer(row.at("观察天数")) != architectureHorizon)
            throw std::runtime_error("Inconsistent architecture threshold horizon");
        rows.push_back(std::move(row));
    }
    if (rows.size() != expected) throw std::runtime_error("Incomplete architecture thresholds");
    return rows;
}

void checkTargets(const Table& upgrades) {
    for (std::size_t i = 0; i < upgrades.size(); ++i) {
        const auto& row = upgrades[i];
        if (row.at("目标级") != to_string(i + 1) || row.at("限制资源").empty())
            throw std::runtime_error("Invalid architecture upgrade target +" + to_string(i + 1));
        for (const auto* key : {"强化增攻", "强化增防", "强化增生命"}) {
            if (integer(row.at(key)) < 0) throw std::runtime_error("Negative synchronized upgrade gain");
        }
        for (std::size_t j = architectureUpgradeOffset; j < architectureResources.size(); ++j) {
            const auto* key = architectureResources[j].demand;
            if (integer(row.at(key)) < (i ? integer(upgrades[i - 1].at(key)) : 0))
                throw std::runtime_error("Decreasing synchronized upgrade cost");
        }
    }
}

std::vector<const Row*> snapshots(const Dataset& daily, const Table& upgrades) {
    std::vector<const Row*> days;
    std::array<Count, architectureResources.size() - architectureUpgradeOffset> spent{};
    std::size_t level = 0;
    for (const auto& row : daily.rows) {
        if (row.at("场景") != preset) continue;
        const auto day = to_string(days.size() + 1);
        if (row.at("VIP") != "0" || row.at("天") != day || integer(row.at("模拟天数")) != architectureHorizon)
            throw std::runtime_error("Invalid architecture baseline day " + day);

        const auto opening = level;
        while (level < upgrades.size() && upgrades[level].at("模拟达到日") == day) ++level;
        const auto next = level < upgrades.size() ? upgrades[level].at("目标级") : "";
        if (row.at("八件同步强化级") != to_string(level) || row.at("当日同步强化步数") != to_string(level - opening) ||
            row.at("下步强化目标") != next)
            throw std::runtime_error("Upgrade threshold and snapshot disagree on day " + day);
        for (const auto* key : {"强化增攻", "强化增防", "强化增生命"}) {
            if (row.at(key) != (level ? upgrades[level - 1].at(key) : "0"))
                throw std::runtime_error("Upgrade gain mismatch on day " + day);
        }
        for (std::size_t i = 0; i < spent.size(); ++i) {
            const auto& [name, demand] = architectureResources[architectureUpgradeOffset + i];
            const auto cost = integer(row.at(std::string("强化支出") + name));
            if (cost < 0 || cost > std::numeric_limits<Count>::max() - spent[i])
                throw std::runtime_error("Invalid upgrade spending on day " + day);
            spent[i] += cost;
            if (spent[i] != (level ? integer(upgrades[level - 1].at(demand)) : 0))
                throw std::runtime_error("Cumulative upgrade cost mismatch on day " + day);
        }
        days.push_back(&row);
    }
    if (days.size() != architectureHorizon) throw std::runtime_error("Incomplete architecture baseline");
    return days;
}

void checkChapter(const Row& gate, const Row& growth, const Row& combat) {
    for (const auto* key : {"章", "首副本", "首关序号", "任务开放级", "直接等级", "账面差额"}) {
        if (gate.at(key) != growth.at(key))
            throw std::runtime_error("Growth threshold mismatch for chapter " + gate.at("章"));
    }
    for (const auto* key : {"章", "首副本", "stage_id", "任务开放级", "推荐键", "首房规则", "生存秒", "推荐整轮",
                            "任务级整轮", "推荐可承探针", "任务级可承探针", "任务级峰值探针"}) {
        if (gate.at(key) != combat.at(key))
            throw std::runtime_error("Combat threshold mismatch for chapter " + gate.at("章"));
    }
    const bool survival = !combat.at("生存秒").empty();
    if (survival != combat.at("轮伤差额").empty() || survival != combat.at("推荐整轮").empty() ||
        survival != combat.at("任务级整轮").empty() || combat.at("生命差额").empty())
        throw std::runtime_error("Invalid combat threshold scope for chapter " + gate.at("章"));
}

Row anchor(const Row& gate, const Row& growth, const Row& combat, const Row& close, const Table& upgrades,
           Count previousDay) {
    Row row;
    for (const auto* key : {"章", "首副本", "首关序号", "任务开放级", "直接等级", "推荐键", "任务级标准战力", "推荐战力",
                            "推荐除任务级标准", "首房规则", "推荐整轮", "任务级整轮", "推荐可承探针", "任务级可承探针"})
        row[key] = gate.at(key);
    for (const auto* key : {"轮伤差额", "生命差额"}) row[key] = combat.at(key);
    for (std::size_t i = 0; i < architectureUpgradeOffset; ++i) {
        const auto* key = architectureResources[i].demand;
        row[key] = growth.at(key);
    }

    // 同一天首通的各章共享日末结算，不能把强化后的增量视为入场前的面板。
    row["首通日"] = close.at("天");
    row["距前章天数"] = previousDay ? to_string(integer(close.at("天")) - previousDay) : "";
    row["日末等级"] = close.at("期末等级");
    row["日末通关"] = close.at("累计通关");
    row["日末强化"] = close.at("八件同步强化级");
    for (const auto* key : {"强化增攻", "强化增防", "强化增生命"}) row[key] = close.at(key);
    const auto level = static_cast<std::size_t>(integer(close.at("八件同步强化级")));
    // 累计消耗对应当前档，限制资源取下一档的恒定供给覆盖瓶颈，而非当天的库存缺项。
    row["下步限制"] = level < upgrades.size() ? upgrades[level].at("限制资源") : "";
    for (std::size_t i = architectureUpgradeOffset; i < architectureResources.size(); ++i) {
        const auto* key = architectureResources[i].demand;
        row[key] = level ? upgrades.at(level - 1).at(key) : "0";
    }
    return row;
}
} // namespace

ArchitectureBase architectureBase(const fs::path& root) {
    const auto daily = simulation(root, false, {"days=" + to_string(architectureHorizon)});
    const auto growth = presetRows(thresholdGates(root, daily, architectureHorizon), 37);
    ArchitectureBase result;
    result.upgrades = presetRows(thresholdUpgrades(root, daily, architectureHorizon), synchronizedUpgradeCap);
    checkTargets(result.upgrades);
    const auto days = snapshots(daily, result.upgrades);
    const auto gates = bottleneckGates(root);
    const auto combat = thresholdCombat(root);
    if (gates.rows.size() != growth.size() || combat.rows.size() != growth.size())
        throw std::runtime_error("Incomplete architecture chapter joins");

    auto& columns = result.anchors.columns;
    columns = {"章", "首副本", "首关序号", "任务开放级", "直接等级", "推荐键", "任务级标准战力", "推荐战力",
        "推荐除任务级标准", "首房规则", "推荐整轮", "任务级整轮", "推荐可承探针", "任务级可承探针", "轮伤差额", "生命差额"};
    for (std::size_t i = 0; i < architectureUpgradeOffset; ++i)
        columns.emplace_back(architectureResources[i].demand);
    columns.insert(columns.end(), {"首通日", "距前章天数", "日末等级", "日末通关", "日末强化", "强化增攻", "强化增防",
                                   "强化增生命", "下步限制"});
    for (std::size_t i = architectureUpgradeOffset; i < architectureResources.size(); ++i)
        columns.emplace_back(architectureResources[i].demand);
    Count previousDay = 0, previousChapter = 0;
    for (std::size_t i = 0; i < growth.size(); ++i) {
        const auto& gate = gates.rows[i];
        checkChapter(gate, growth[i], combat.rows[i]);
        const auto chapter = integer(gate.at("章"));
        if (chapter <= previousChapter || growth[i].at("模拟首通日").empty())
            throw std::runtime_error("Missing or unordered architecture chapter " + gate.at("章"));
        const auto day = integer(growth[i].at("模拟首通日"));
        if (day < 1 || day > architectureHorizon || day < previousDay)
            throw std::runtime_error("Invalid first clear day for chapter " + gate.at("章"));
        const auto index = static_cast<std::size_t>(day - 1);
        const auto& close = *days[index];
        const auto position = integer(gate.at("首关序号"));
        if (position <= (index ? integer(days[index - 1]->at("累计通关")) : 0) || position > integer(close.at("累计通关")))
            throw std::runtime_error("First clear snapshot mismatch for chapter " + gate.at("章"));
        result.anchors.rows.push_back(anchor(gate, growth[i], combat.rows[i], close, result.upgrades, previousDay));
        previousDay = day;
        previousChapter = chapter;
    }
    return result;
}
} // namespace hy
