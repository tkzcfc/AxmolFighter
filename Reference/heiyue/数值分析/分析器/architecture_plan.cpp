#include "architecture.hpp"

#include <algorithm>
#include <stdexcept>

namespace hy {
namespace {
using Count = long long;
using Day = std::optional<Count>;
using std::to_string;
using Amounts = std::array<Count, architectureResources.size()>;

struct Target {
    Count chapter, first, baseline, grade;
    int day;
    Amounts demand{}, minimum{}, running{};
};

void require(bool valid, const std::string& message) {
    if (!valid) throw std::runtime_error("Architecture plan: " + message);
}

std::vector<Target> schedule(const ArchitectureBase& base, int days) {
    const auto& anchors = base.anchors.rows;
    require(anchors.size() == 37 && base.upgrades.size() == synchronizedUpgradeCap, "incomplete baseline");
    const auto end = integer(anchors.back().at("首通日"));
    require(end >= 1 && end <= architectureHorizon, "invalid final chapter day");
    std::vector<Target> targets;
    Amounts running{};
    for (const auto& row : anchors) {
        const auto chapter = integer(row.at("章")), first = integer(row.at("首关序号"));
        const auto baseline = integer(row.at("首通日")), grade = integer(row.at("日末强化"));
        require(chapter == static_cast<Count>(targets.size()) + 1 && first > 0 && baseline >= 1 && baseline <= end &&
                grade > 0 && grade <= synchronizedUpgradeCap, "invalid anchor for chapter " + to_string(chapter));
        if (!targets.empty()) {
            const auto& previous = targets.back();
            require(first > previous.first && baseline >= previous.baseline && grade >= previous.grade,
                    "nonmonotonic baseline");
        }
        // 同一天抵达的多个章首仍共用目标日，不人为拆分到下一天。
        const int day = static_cast<int>((baseline * days + end - 1) / end);
        auto& target = targets.emplace_back(Target{chapter, first, baseline, grade, day});
        for (std::size_t i = 0; i < architectureResources.size(); ++i) {
            const auto* field = architectureResources[i].demand;
            target.demand[i] = integer(row.at(field));
            if (i >= architectureUpgradeOffset)
                require(target.demand[i] == integer(base.upgrades.at(grade - 1).at(field)), "upgrade demand mismatch");
            target.minimum[i] = supplyBound(target.demand[i], 0, day).dailyMinimum;
            running[i] = std::max(running[i], target.minimum[i]);
        }
        target.running = running;
    }
    return targets;
}

Dataset budgets(const std::vector<Target>& targets, int days) {
    const auto& endpoint = targets.back().minimum;
    const auto& all = targets.back().running;
    std::array<std::string, architectureResources.size()> binding;
    for (const auto& target : targets) {
        for (std::size_t i = 0; i < architectureResources.size(); ++i) {
            if (!all[i] || target.minimum[i] != all[i]) continue;
            if (!binding[i].empty()) binding[i] += '|';
            binding[i] += to_string(target.chapter);
        }
    }

    Dataset result;
    result.columns = {"周期天数", "章", "基准日", "目标日", "目标强化", "资源", "累计需求", "本章日供下界",
        "截至本章日供下界", "仅终点日供", "逐章日供", "日供差", "约束章", "仅终点累计缺口"};
    result.rows.reserve(targets.size() * architectureResources.size());
    for (const auto& target : targets) {
        for (std::size_t i = 0; i < architectureResources.size(); ++i) {
            // 仅在未覆盖时计算乘积，此时日供乘天数必小于需求。
            const auto deficit = endpoint[i] < target.minimum[i] ? target.demand[i] - endpoint[i] * target.day : 0;
            result.rows.push_back({
                {"周期天数", to_string(days)}, {"章", to_string(target.chapter)}, {"基准日", to_string(target.baseline)},
                {"目标日", to_string(target.day)}, {"目标强化", to_string(target.grade)}, {"资源", architectureResources[i].name},
                {"累计需求", to_string(target.demand[i])}, {"本章日供下界", to_string(target.minimum[i])},
                {"截至本章日供下界", to_string(target.running[i])}, {"仅终点日供", to_string(endpoint[i])},
                {"逐章日供", to_string(all[i])}, {"日供差", to_string(all[i] - endpoint[i])},
                {"约束章", binding[i]}, {"仅终点累计缺口", to_string(deficit)}});
        }
    }
    return result;
}

using Timeline = std::array<Count, architectureHorizon + 1>;

Timeline growthReplay(const fs::path& root, Count xp, Count stamina) {
    const auto daily = simulation(root, false, {"days=" + to_string(architectureHorizon), "extraexp=" + to_string(xp),
                                                "regen=" + to_string(stamina)});
    require(daily.rows.size() == architectureHorizon, "incomplete growth replay");
    Timeline cleared{};
    for (int day = 1; day <= architectureHorizon; ++day) {
        const auto& row = daily.rows.at(day - 1);
        require(row.at("场景") == "自定义" && integer(row.at("天")) == day && integer(row.at("经验合计")) == 0 &&
                integer(row.at("每日额外经验")) == xp && integer(row.at("毛体力")) == stamina &&
                integer(row.at("显式恢复")) == stamina, "unexpected growth replay supply");
        cleared[day] = integer(row.at("累计通关"));
        require(cleared[day] >= cleared[day - 1] && cleared[day] - cleared[day - 1] == integer(row.at("当日通关")),
                "invalid growth replay progress");
    }
    return cleared;
}

struct UpgradeReplay {
    std::array<Day, synchronizedUpgradeCap + 1> covered{};
    Timeline grade{};
};

UpgradeReplay upgradeReplay(const Table& upgrades, const UpgradeSupply& supply) {
    UpgradeReplay result;
    for (int grade = 1; grade <= synchronizedUpgradeCap; ++grade) {
        const auto& target = upgrades.at(grade - 1);
        require(integer(target.at("目标级")) == grade && target.at("场景") == "挂机＋材料", "invalid upgrade target");
        const auto day = upgradeCoverage(target, supply, architectureHorizon).coverageDays;
        result.covered[grade] = day;
        if (!day || *day > architectureHorizon) continue;
        require(*day >= 0, "invalid upgrade coverage day");
        result.grade[*day] = grade;
    }
    for (int day = 1; day <= architectureHorizon; ++day)
        result.grade[day] = std::max(result.grade[day], result.grade[day - 1]);
    return result;
}

const char* status(bool cleared, bool covered) {
    if (cleared) return covered ? "均达标" : "仅主线达标";
    return covered ? "仅强化达标" : "均未达标";
}

void replay(const fs::path& root, const Table& upgrades, const std::vector<Target>& targets,
            const char* name, const Amounts& supply, Table& rows) {
    const auto& [xp, stamina, gold, attack, defense, devices, stones] = supply;
    const auto cleared = growthReplay(root, xp, stamina);
    const auto levels = upgradeReplay(upgrades, {gold, attack, defense, devices, stones});
    for (const auto& target : targets) {
        const auto it = std::lower_bound(cleared.begin() + 1, cleared.end(), target.first);
        Day clear, joint;
        if (it != cleared.end()) clear = it - cleared.begin();
        const auto cover = levels.covered.at(target.grade);
        if (clear && cover && *cover <= architectureHorizon) joint = std::max(*clear, *cover);
        const auto day = target.day;
        rows.push_back({
            {"周期天数", to_string(targets.back().day)}, {"方案", name}, {"章", to_string(target.chapter)},
            {"目标日", to_string(day)}, {"目标强化", to_string(target.grade)},
            {"主线首通日", clear ? to_string(*clear) : ""}, {"强化覆盖日", cover ? to_string(*cover) : ""},
            {"联合达成日", joint ? to_string(*joint) : ""}, {"期限余量", joint ? to_string(day - *joint) : ""},
            {"期限状态", status(clear && *clear <= day, cover && *cover <= day)},
            {"目标日通关", to_string(cleared[day])}, {"目标日强化", to_string(levels.grade[day])}});
    }
}
} // namespace

ArchitecturePlan architecturePlan(const fs::path& root, const ArchitectureBase& base, int days) {
    if (days < 1 || days > architectureHorizon)
        throw std::invalid_argument("Expected architecture period in 1.." + to_string(architectureHorizon));
    const auto targets = schedule(base, days);
    ArchitecturePlan result;
    result.budgets = budgets(targets, days);
    result.replay.columns = {"周期天数", "方案", "章", "目标日", "目标强化", "主线首通日", "强化覆盖日", "联合达成日",
                             "期限余量", "期限状态", "目标日通关", "目标日强化"};
    result.replay.rows.reserve(2 * targets.size());
    replay(root, base.upgrades, targets, "仅终点", targets.back().minimum, result.replay.rows);
    replay(root, base.upgrades, targets, "逐章", targets.back().running, result.replay.rows);
    return result;
}
} // namespace hy
