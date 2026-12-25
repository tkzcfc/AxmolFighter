#include "coupling.hpp"

#include <algorithm>
#include <array>
#include <optional>
#include <stdexcept>

namespace hy {
namespace {
using Day = std::optional<long long>;
using GrowthKey = std::array<long long, 2>;
using UpgradeKey = std::array<long long, 4>;
using std::to_string;

struct Scenario {
    const Row& row;
    Day day;
};

Day readDay(const std::string& text, bool simulated) {
    if (text.empty()) return std::nullopt;
    const auto day = integer(text);
    if (day <= 0 || (simulated && day > 365))
        throw std::runtime_error("Invalid coupling scenario day: " + text);
    return day;
}

std::map<GrowthKey, Scenario> growthGrid(const Dataset& growth, int chapter) {
    std::map<GrowthKey, Scenario> grid;
    for (const auto& row : growth.rows) {
        if (integer(row.at("章")) != chapter) continue;
        const GrowthKey key{integer(row.at("经验百分数")), integer(row.at("体力百分数"))};
        if (!grid.emplace(key, Scenario{row, readDay(row.at("组合首通日"), true)}).second)
            throw std::runtime_error("Duplicate growth scenario for chapter " + to_string(chapter));
    }
    constexpr auto expected = couplingXpRates.size() * couplingStaminaRates.size();
    if (grid.size() != expected) throw std::runtime_error("Expected " + to_string(expected) + " growth scenarios");
    for (int exp : couplingXpRates)
        for (int stamina : couplingStaminaRates)
            if (!grid.count({exp, stamina})) throw std::runtime_error("Incomplete growth grid");
    return grid;
}

std::map<UpgradeKey, Scenario> upgradeGrid(const Dataset& upgrades, int grade) {
    std::map<UpgradeKey, Scenario> grid;
    for (const auto& row : upgrades.rows) {
        if (integer(row.at("目标级")) != grade) continue;
        const UpgradeKey key{integer(row.at("金币百分数")), integer(row.at("双因子百分数")),
                             integer(row.at("每日突破装置")), integer(row.at("每日强化突破石"))};
        if (!grid.emplace(key, Scenario{row, readDay(row.at("组合覆盖日"), false)}).second)
            throw std::runtime_error("Duplicate upgrade scenario for grade " + to_string(grade));
    }
    constexpr auto expected = couplingGoldFactorRates.size() * couplingGoldFactorRates.size() *
                              couplingDailyDevices.size() * couplingDailyStones.size();
    if (grid.size() != expected) throw std::runtime_error("Expected " + to_string(expected) + " upgrade scenarios");
    for (int gold : couplingGoldFactorRates)
        for (int factors : couplingGoldFactorRates)
            for (int devices : couplingDailyDevices)
                for (int stones : couplingDailyStones)
                    if (!grid.count({gold, factors, devices, stones})) throw std::runtime_error("Incomplete upgrade grid");
    return grid;
}

const char* deadlineStatus(bool cleared, bool covered) {
    if (cleared) return covered ? "均达标" : "仅主线达标";
    return covered ? "仅强化达标" : "均未达标";
}
} // namespace

Dataset couplingJoint(const Dataset& growth, const Dataset& upgrades, int chapter, int grade, int days) {
    if (chapter < 1 || chapter > 37 || grade < 1 || grade > 380 || days < 1 || days > 365)
        throw std::invalid_argument("Expected chapter 1..37, grade 1..380 and days 1..365");
    const auto chapters = growthGrid(growth, chapter);
    const auto grades = upgradeGrid(upgrades, grade);
    Dataset result;
    result.columns = {"经验百分数", "体力百分数", "金币百分数", "双因子百分数", "每日突破装置", "每日强化突破石",
        "章", "首副本", "目标级", "期限天数", "下界限制", "限制资源", "主线首通日", "强化覆盖日", "双目标达到日",
        "强化晚于主线天数", "期限余量", "期限状态", "期末等级", "累计通关", "期末强化"};
    result.rows.reserve(chapters.size() * grades.size());
    for (const auto& growthEntry : chapters) {
        const auto& [main, clear] = growthEntry.second;
        for (const auto& upgradeEntry : grades) {
            const auto& [upgrade, cover] = upgradeEntry.second;
            // 两条轨迹独立。覆盖日可超出模拟期，联合日期只在共同可观察的 365 天内给出。
            Day joint;
            if (clear && cover && *cover <= 365) joint = std::max(*clear, *cover);
            result.rows.push_back({
                {"经验百分数", main.at("经验百分数")}, {"体力百分数", main.at("体力百分数")},
                {"金币百分数", upgrade.at("金币百分数")}, {"双因子百分数", upgrade.at("双因子百分数")},
                {"每日突破装置", upgrade.at("每日突破装置")}, {"每日强化突破石", upgrade.at("每日强化突破石")},
                {"章", main.at("章")}, {"首副本", main.at("首副本")}, {"目标级", upgrade.at("目标级")},
                {"期限天数", to_string(days)}, {"下界限制", main.at("下界限制")}, {"限制资源", upgrade.at("限制资源")},
                {"主线首通日", main.at("组合首通日")}, {"强化覆盖日", upgrade.at("组合覆盖日")},
                {"双目标达到日", joint ? to_string(*joint) : ""}, {"强化晚于主线天数", joint ? to_string(*cover - *clear) : ""},
                {"期限余量", joint ? to_string(days - *joint) : ""},
                {"期限状态", deadlineStatus(clear && *clear <= days, cover && *cover <= days)},
                {"期末等级", main.at("期末等级")}, {"累计通关", main.at("累计通关")}, {"期末强化", upgrade.at("期末强化")}});
        }
    }
    return result;
}
} // namespace hy
