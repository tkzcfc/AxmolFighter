#include "threshold.hpp"
#include "progression.hpp"

#include <algorithm>
#include <limits>
#include <optional>
#include <set>
#include <stdexcept>

namespace hy {
namespace {
using Count = long long;
using Day = std::optional<Count>;
using std::to_string;

Count amount(const Row& row, const char* field) {
    const auto value = integer(row.at(field));
    if (value < 0) throw std::runtime_error(std::string("Negative gate threshold input: ") + field);
    return value;
}

Count add(Count a, Count b) {
    if (b > std::numeric_limits<Count>::max() - a)
        throw std::overflow_error("Gate threshold amount overflow");
    return a + b;
}

std::string dayText(Day day) {
    return day ? to_string(*day) : "";
}

struct Gate {
    const Row& chapter;
    std::size_t index;
    Count xp, stamina;
};

std::vector<Gate> gates(const Progression& route) {
    std::vector<Gate> result;
    Count xp = 0, stamina = 0;
    for (std::size_t i = 0; i < route.main.size(); ++i) {
        const auto& copy = route.main[i];
        // 首通需先支付首关体力，但不能用首关奖励满足自身的入场门槛。
        stamina = add(stamina, amount(copy, "cost_strength"));
        if (integer(copy.at("章内序号")) != 1) continue;
        const auto& chapter = route.chapters.at(result.size());
        if (copy.at("章节键") != chapter.at("章") || copy.at("原键") != chapter.at("首副本") ||
            copy.at("任务开放等级") != chapter.at("任务开放级") || copy.at("开放等级") != chapter.at("首关条件2等级"))
            throw std::runtime_error("Inconsistent chapter threshold join for chapter " + chapter.at("章"));
        // 后续章节的账面盈余不能抵消此前必须跨过的经验门槛。
        xp = std::max(xp, integer(chapter.at("到任务级账面差额")));
        result.push_back({chapter, i, xp, stamina});
    }
    if (result.size() != 37 || result.size() != route.chapters.size())
        throw std::runtime_error("Expected 37 normal main chapter thresholds");
    return result;
}

struct Scenario {
    std::string name;
    Count xp, stamina;
    std::vector<Day> firstClear;
};

Scenario scenario(const Table& rows, std::size_t start, std::size_t days, const Table& main) {
    const auto& first = rows.at(start);
    const auto base = amount(first, "经验合计"), extra = amount(first, "每日额外经验");
    Scenario result{first.at("场景"), add(base, extra), amount(first, "毛体力"), std::vector<Day>(main.size())};
    std::size_t cleared = 0;
    for (std::size_t i = 0; i < days; ++i) {
        const auto& row = rows.at(start + i);
        if (row.at("场景") != result.name || row.at("天") != to_string(i + 1) || row.at("模拟天数") != to_string(days))
            throw std::runtime_error("Inconsistent gate threshold scenario or observation day");
        if (amount(row, "经验合计") != base || amount(row, "每日额外经验") != extra || amount(row, "毛体力") != result.stamina)
            throw std::runtime_error("Gate threshold supplies must be constant throughout the observation period");

        const auto total = amount(row, "累计通关");
        if (total < static_cast<Count>(cleared) || total > static_cast<Count>(main.size()) ||
            total - static_cast<Count>(cleared) != amount(row, "当日通关"))
            throw std::runtime_error("Inconsistent cumulative main route progress");
        while (cleared < static_cast<std::size_t>(total)) result.firstClear[cleared++] = static_cast<Count>(i + 1);
        const auto& next = row.at("下关副本");
        if (cleared == main.size() ? !next.empty() : next != main[cleared].at("原键"))
            throw std::runtime_error("Simulation next copy does not match the normal main route");
    }
    return result;
}

Row threshold(const Gate& gate, const Scenario& profile, int days) {
    const auto& chapter = gate.chapter;
    const auto [dailyXp, xpShortfall, xpDay] = supplyBound(gate.xp, profile.xp, days);
    const auto [dailyStamina, staminaShortfall, staminaDay] = supplyBound(gate.stamina, profile.stamina, days);
    Day combined;
    if (xpDay && staminaDay) combined = std::max({1LL, *xpDay, *staminaDay});
    const auto clear = profile.firstClear.at(gate.index);
    if (clear && (!combined || *clear < *combined))
        throw std::runtime_error("Simulation cleared chapter start before its lower bound: " + chapter.at("章"));

    return {{"场景", profile.name}, {"观察天数", to_string(days)}, {"章", chapter.at("章")},
            {"首副本", chapter.at("首副本")}, {"首关序号", to_string(gate.index + 1)},
            {"任务开放级", chapter.at("任务开放级")}, {"直接等级", chapter.at("首关条件2等级")},
            {"账面差额", chapter.at("到任务级账面差额")}, {"沿途经验下界", to_string(gate.xp)},
            {"累计体力", to_string(gate.stamina)}, {"日均经验下界", to_string(dailyXp)},
            {"日均体力下界", to_string(dailyStamina)}, {"每日固定经验", to_string(profile.xp)},
            {"每日毛体力", to_string(profile.stamina)}, {"需日补经验", to_string(xpShortfall)},
            {"需日补体力", to_string(staminaShortfall)},
            {"经验最早日", dayText(xpDay)}, {"体力最早日", dayText(staminaDay)}, {"合并最早日", dayText(combined)},
            {"模拟首通日", dayText(clear)}, {"晚于下界天数", clear ? to_string(*clear - *combined) : ""},
            {"期末状态", clear ? "已首通" : "未首通"}};
}
} // namespace

Dataset thresholdGates(const fs::path& root, const Dataset& daily, int days) {
    if (days < 1 || days > 365) throw std::invalid_argument("Expected days in 1..365");
    const auto count = static_cast<std::size_t>(days);
    if (daily.rows.size() != 4 * count)
        throw std::runtime_error("Expected four complete daily simulation scenarios for gate thresholds");
    const auto route = loadProgression(root);
    const auto starts = gates(route);
    Dataset result;
    result.columns = {"场景", "观察天数", "章", "首副本", "首关序号", "任务开放级", "直接等级", "账面差额", "沿途经验下界",
                      "累计体力", "日均经验下界", "日均体力下界", "每日固定经验", "每日毛体力", "需日补经验", "需日补体力",
                      "经验最早日", "体力最早日", "合并最早日", "模拟首通日", "晚于下界天数", "期末状态"};
    std::set<std::string> profiles;
    for (std::size_t start = 0; start < daily.rows.size(); start += count) {
        const auto profile = scenario(daily.rows, start, count, route.main);
        if (profile.name.empty() || !profiles.insert(profile.name).second)
            throw std::runtime_error("Missing or duplicate gate threshold scenario");
        for (const auto& gate : starts) result.rows.push_back(threshold(gate, profile, days));
    }
    return result;
}
} // namespace hy
