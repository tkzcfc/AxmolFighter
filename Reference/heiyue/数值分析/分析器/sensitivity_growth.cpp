#include "sensitivity.hpp"

#include "coupling.hpp"
#include "progression.hpp"
#include "threshold.hpp"

#include <algorithm>
#include <limits>
#include <map>
#include <optional>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using Day = std::optional<Count>;
using std::to_string;
constexpr int horizon = 365;
constexpr auto preset = "挂机＋材料";

struct Supply {
    Count xp, stamina;
};

struct Gate {
    Row row;
    std::size_t index;
    Supply need;
};

struct Run {
    std::vector<Day> clearedOn;
    Count level = 0, cleared = 0, discarded = 0;
};

struct Baseline {
    Table main;
    std::vector<Gate> gates;
    Supply supply;
    Run run;
};

struct Bounds {
    Day xp, stamina, combined;
};

std::string text(Day day) {
    return day ? to_string(*day) : "";
}

std::string difference(Day current, Day prior) {
    return current && prior ? to_string(*current - *prior) : "";
}

std::vector<Gate> chapterStarts(const Dataset& thresholds, const Progression& route) {
    std::vector<Gate> result;
    std::size_t index = 0;
    Count previousChapter = 0;
    for (const auto& row : thresholds.rows) {
        if (row.at("场景") != preset) continue;
        const auto& chapter = route.chapters.at(result.size());
        const auto& first = route.main.at(index);
        const auto id = integer(row.at("章"));
        if (row.at("观察天数") != to_string(horizon) || id <= previousChapter || row.at("章") != chapter.at("章") ||
            row.at("章") != first.at("章节键") || row.at("首副本") != chapter.at("首副本") ||
            row.at("首副本") != first.at("原键") || integer(first.at("章内序号")) != 1 ||
            row.at("首关序号") != to_string(index + 1))
            throw std::runtime_error("Inconsistent sensitivity chapter start: " + row.at("章"));
        result.push_back({row, index, {integer(row.at("沿途经验下界")), integer(row.at("累计体力"))}});
        previousChapter = id;
        index += static_cast<std::size_t>(integer(chapter.at("本章关数")));
    }
    if (result.size() != 37 || result.size() != route.chapters.size() || index != route.main.size())
        throw std::runtime_error("Incomplete sensitivity chapter coverage");
    return result;
}

Run observe(const Table& daily, const Table& main, Supply supply, const Table* reference = nullptr) {
    if (daily.size() != horizon || (reference && reference->size() != daily.size()))
        throw std::runtime_error("Expected a full year of sensitivity observations");
    Run result;
    result.clearedOn.resize(main.size());
    for (std::size_t i = 0; i < daily.size(); ++i) {
        const auto& row = daily[i];
        if (row.at("场景") != "自定义" || row.at("天") != to_string(i + 1) || row.at("模拟天数") != to_string(horizon) ||
            integer(row.at("经验合计")) != 0 || integer(row.at("每日额外经验")) != supply.xp ||
            integer(row.at("毛体力")) != supply.stamina || integer(row.at("显式恢复")) != supply.stamina)
            throw std::runtime_error("Inconsistent custom growth supply or observation day");

        // 用等量经验和体力重放预设，逐日确认移除其他收益不会改变主线轨迹。
        if (reference) {
            const auto& base = reference->at(i);
            for (const auto* key : {"天", "等级上限", "面板上限", "期末等级", "期末累计经验", "关卡经验", "任务经验",
                                    "弃置经验", "主线体力支出", "主线后体力", "期末体力", "弃置体力", "当日通关", "累计通关",
                                    "累计交任务", "累计假设自动任务", "当前任务", "当前任务状态", "主线状态", "下关副本", "下关阻塞"}) {
                if (row.at(key) != base.at(key))
                    throw std::runtime_error("Custom growth replay differs from baseline on day " + to_string(i + 1));
            }
        }

        const auto total = integer(row.at("累计通关"));
        if (total < result.cleared || total > static_cast<Count>(main.size()) ||
            total - result.cleared != integer(row.at("当日通关")))
            throw std::runtime_error("Invalid sensitivity route progress");
        const auto next = static_cast<std::size_t>(total);
        if (next == main.size() ? !row.at("下关副本").empty() : row.at("下关副本") != main[next].at("原键"))
            throw std::runtime_error("Sensitivity next copy does not match the normal route");
        for (auto j = static_cast<std::size_t>(result.cleared); j < next; ++j)
            result.clearedOn[j] = static_cast<Count>(i + 1);
        result.cleared = total;
        result.level = integer(row.at("期末等级"));
        const auto discarded = integer(row.at("弃置体力"));
        if (result.level < 1 || result.level > integer(row.at("等级上限")) || discarded < 0 ||
            discarded > std::numeric_limits<Count>::max() - result.discarded)
            throw std::runtime_error("Invalid sensitivity level or discarded stamina");
        result.discarded += discarded;
    }
    return result;
}

Run simulateGrowth(const fs::path& root, const Table& main, Supply supply, const Table* reference = nullptr) {
    const auto daily = simulation(root, false, {"regen=" + to_string(supply.stamina), "extraexp=" + to_string(supply.xp),
                                                "days=" + to_string(horizon)});
    return observe(daily.rows, main, supply, reference);
}

Bounds lowerBounds(const Gate& gate, Supply supply, Day clear) {
    const auto xp = supplyBound(gate.need.xp, supply.xp, horizon).coverageDays;
    const auto stamina = supplyBound(gate.need.stamina, supply.stamina, horizon).coverageDays;
    Day combined;
    if (xp && stamina) combined = std::max({1LL, *xp, *stamina});
    if (clear && (!combined || *clear < *combined))
        throw std::runtime_error("Sensitivity cleared before supply bound for chapter " + gate.row.at("章"));
    return {xp, stamina, combined};
}

const char* limitingSupply(const Bounds& bounds) {
    if (bounds.xp == bounds.stamina) return "经验|体力";
    if (!bounds.xp || (bounds.stamina && *bounds.xp > *bounds.stamina)) return "经验";
    return "体力";
}

Baseline growthBaseline(const fs::path& root) {
    auto daily = simulation(root, false, {"days=" + to_string(horizon)});
    const auto thresholds = thresholdGates(root, daily, horizon);
    auto route = loadProgression(root);
    auto gates = chapterStarts(thresholds, route);
    const auto& anchor = gates.front().row;
    const Supply supply{integer(anchor.at("每日固定经验")), integer(anchor.at("每日毛体力"))};
    Table reference;
    for (auto& row : daily.rows)
        if (row.at("场景") == preset) reference.push_back(std::move(row));
    auto base = simulateGrowth(root, route.main, supply, &reference);
    for (const auto& gate : gates) {
        const auto clear = base.clearedOn.at(gate.index);
        if (integer(gate.row.at("每日固定经验")) != supply.xp || integer(gate.row.at("每日毛体力")) != supply.stamina ||
            gate.row.at("模拟首通日") != text(clear) ||
            gate.row.at("合并最早日") != text(lowerBounds(gate, supply, clear).combined))
            throw std::runtime_error("Inconsistent baseline threshold for chapter " + gate.row.at("章"));
    }
    return {std::move(route.main), std::move(gates), supply, std::move(base)};
}
} // namespace

Dataset sensitivityGrowth(const fs::path& root) {
    const auto baseline = growthBaseline(root);
    const auto& base = baseline.run;
    const auto& supply = baseline.supply;
    Dataset result;
    result.columns = {"参数", "比例百分数", "基准值", "试算值", "章", "首副本", "首关序号", "基准首通日", "试算首通日",
                      "首通日差", "试算最早日", "晚于下界天数", "基准期末等级", "试算期末等级", "基准累计通关",
                      "试算累计通关", "通关数差", "试算弃置体力"};
    const auto vary = [&](const char* name, Count Supply::*field) {
        const auto trial = [&](int rate) {
            auto adjusted = supply;
            adjusted.*field = sensitivityScale(supply.*field, rate);
            const auto run = simulateGrowth(root, baseline.main, adjusted);
            for (const auto& gate : baseline.gates) {
                const auto prior = base.clearedOn.at(gate.index), clear = run.clearedOn.at(gate.index);
                const auto earliest = lowerBounds(gate, adjusted, clear).combined;
                result.rows.push_back({
                    {"参数", name}, {"比例百分数", to_string(rate)}, {"基准值", to_string(supply.*field)},
                    {"试算值", to_string(adjusted.*field)}, {"章", gate.row.at("章")}, {"首副本", gate.row.at("首副本")},
                    {"首关序号", gate.row.at("首关序号")}, {"基准首通日", text(prior)}, {"试算首通日", text(clear)},
                    {"首通日差", difference(clear, prior)}, {"试算最早日", text(earliest)},
                    {"晚于下界天数", difference(clear, earliest)}, {"基准期末等级", to_string(base.level)},
                    {"试算期末等级", to_string(run.level)}, {"基准累计通关", to_string(base.cleared)},
                    {"试算累计通关", to_string(run.cleared)}, {"通关数差", to_string(run.cleared - base.cleared)},
                    {"试算弃置体力", to_string(run.discarded)}});
            }
        };
        trial(10);
        for (const auto rate : sensitivityRates) trial(rate);
    };
    vary("每日经验", &Supply::xp);
    vary("每日体力", &Supply::stamina);
    return result;
}

Dataset couplingGrowth(const fs::path& root) {
    const auto [main, gates, supply, base] = growthBaseline(root);
    struct Trial {
        Supply daily;
        Run run;
    };
    // 两条单因素对照轴也在网格内；100% × 100% 直接使用已逐日核对的重放。
    std::map<std::pair<int, int>, Trial> trials;
    for (const int xp : couplingXpRates) {
        for (const int stamina : couplingStaminaRates) {
            const Supply adjusted{sensitivityScale(supply.xp, xp), sensitivityScale(supply.stamina, stamina)};
            const auto rates = std::make_pair(xp, stamina);
            trials.emplace(rates, Trial{adjusted, xp == 100 && stamina == 100 ? base : simulateGrowth(root, main, adjusted)});
        }
    }

    Dataset result;
    result.columns = {"经验百分数", "体力百分数", "每日经验", "每日体力", "章", "首副本", "首关序号", "经验最早日",
                      "体力最早日", "合并最早日", "下界限制", "基准首通日", "仅改经验日", "仅改体力日", "组合首通日",
                      "首通日差", "交互天数", "晚于下界天数", "期末等级", "累计通关", "累计弃置体力"};
    for (const auto& [rates, trial] : trials) {
        const auto [xp, stamina] = rates;
        const auto& xpOnly = trials.at({xp, 100}).run;
        const auto& staminaOnly = trials.at({100, stamina}).run;
        for (const auto& gate : gates) {
            const auto prior = base.clearedOn.at(gate.index), clear = trial.run.clearedOn.at(gate.index);
            const auto xpDay = xpOnly.clearedOn.at(gate.index), staminaDay = staminaOnly.clearedOn.at(gate.index);
            const auto bounds = lowerBounds(gate, trial.daily, clear);
            const auto interaction = clear && xpDay && staminaDay && prior
                ? to_string(*clear - *xpDay - *staminaDay + *prior) : "";
            result.rows.push_back({
                {"经验百分数", to_string(xp)}, {"体力百分数", to_string(stamina)}, {"每日经验", to_string(trial.daily.xp)},
                {"每日体力", to_string(trial.daily.stamina)}, {"章", gate.row.at("章")}, {"首副本", gate.row.at("首副本")},
                {"首关序号", gate.row.at("首关序号")}, {"经验最早日", text(bounds.xp)}, {"体力最早日", text(bounds.stamina)},
                {"合并最早日", text(bounds.combined)}, {"下界限制", limitingSupply(bounds)}, {"基准首通日", text(prior)},
                {"仅改经验日", text(xpDay)}, {"仅改体力日", text(staminaDay)}, {"组合首通日", text(clear)},
                {"首通日差", difference(clear, prior)}, {"交互天数", interaction}, {"晚于下界天数", difference(clear, bounds.combined)},
                {"期末等级", to_string(trial.run.level)}, {"累计通关", to_string(trial.run.cleared)},
                {"累计弃置体力", to_string(trial.run.discarded)}});
        }
    }
    return result;
}
} // namespace hy
