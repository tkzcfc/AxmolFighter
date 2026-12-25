#include "sensitivity.hpp"

#include "dungeon.hpp"

#include <limits>
#include <stdexcept>

namespace hy {
namespace {
using Int = long long;
using Starts = std::map<Int, const Row*>;
using std::to_string;

struct Axis {
    DungeonAxis kind;
    const char* label;
    const char* panelField;
};

constexpr Axis axes[] = {
    {DungeonAxis::Attack, "参照攻", "参照攻"},
    {DungeonAxis::Defense, "参照防", "参照防"},
    {DungeonAxis::Health, "参照生命", "参照HP"},
    {DungeonAxis::EnemyHealth, "敌方血量", nullptr},
    {DungeonAxis::ProbeRate, "探针倍率", nullptr},
};

void require(bool valid, const std::string& message) {
    if (!valid) throw std::runtime_error("Combat sensitivity: " + message);
}

Starts chapterStarts(const Table& entries) {
    Starts starts;
    for (const auto& entry : entries) {
        if (!isDungeonChapterStart(entry)) continue;
        const auto chapter = integer(entry.at("章节键"));
        require(chapter > 0 && entry.at("stage状态") == "已关联" && !entry.at("任务开放等级").empty() &&
                entry.at("参照键") == entry.at("任务开放等级"), "invalid task panel for chapter " + to_string(chapter));
        require(starts.emplace(chapter, &entry).second, "duplicate chapter " + to_string(chapter));
    }
    require(starts.size() == 37, "expected 37 chapter starts");
    return starts;
}

Int damage(const Row& entry) {
    const auto basic = integer(entry.at("普攻六击")), skill = integer(entry.at("技能合计"));
    require(basic > 0 && skill >= 0 && skill <= std::numeric_limits<Int>::max() - basic, "invalid cycle damage");
    return basic + skill;
}

std::string delta(const Row& base, const Row& trial, const char* field) {
    const auto a = integer(base.at(field)), b = integer(trial.at(field));
    require(a >= 0 && b >= 0, "negative combat metric");
    return to_string(b - a);
}

Row compare(const Row& base, const Row& trial, const Axis& axis, int percent) {
    for (const auto* field : {"原键", "关卡序号", "stage_id", "room_id", "任务开放等级", "首房规则", "生存秒"})
        require(base.at(field) == trial.at(field), "inconsistent route for chapter " + base.at("章节键"));
    const auto before = damage(base), after = damage(trial);
    const bool survival = !base.at("生存秒").empty();
    require(base.at("逐批整轮").empty() == survival && trial.at("逐批整轮").empty() == survival,
            "inconsistent survival round estimate");
    return {{"参数", axis.label}, {"比例百分数", to_string(percent)},
            {"基准值", axis.panelField ? base.at(axis.panelField) : "100"},
            {"试算值", axis.panelField ? trial.at(axis.panelField) : to_string(percent)},
            {"章", base.at("章节键")}, {"首副本", base.at("原键")}, {"stage_id", base.at("stage_id")},
            {"任务开放级", base.at("任务开放等级")}, {"首房规则", base.at("首房规则")}, {"生存秒", base.at("生存秒")},
            {"基准轮伤", to_string(before)}, {"试算轮伤", to_string(after)}, {"轮伤差", to_string(after - before)},
            {"基准整轮", base.at("逐批整轮")}, {"试算整轮", trial.at("逐批整轮")},
            {"整轮差", survival ? "" : delta(base, trial, "逐批整轮")},
            {"基准峰值探针", base.at("峰值探针")}, {"试算峰值探针", trial.at("峰值探针")},
            {"探针差", delta(base, trial, "峰值探针")}, {"基准可承探针", base.at("可承探针")},
            {"试算可承探针", trial.at("可承探针")}, {"可承次数差", delta(base, trial, "可承探针")}};
}
} // namespace

Dataset sensitivityCombat(const fs::path& root) {
    std::vector<DungeonAdjustment> adjustments;
    for (const auto& axis : axes)
        for (const int percent : sensitivityRates) adjustments.push_back({axis.kind, percent});
    const auto routes = dungeonRoutes(root, {}, DungeonReference::ChapterTaskLevel, adjustments);
    const auto baseline = chapterStarts(routes.entries.rows);

    Dataset result;
    result.columns = {"参数", "比例百分数", "基准值", "试算值", "章", "首副本", "stage_id", "任务开放级", "首房规则", "生存秒",
        "基准轮伤", "试算轮伤", "轮伤差", "基准整轮", "试算整轮", "整轮差", "基准峰值探针", "试算峰值探针", "探针差",
        "基准可承探针", "试算可承探针", "可承次数差"};
    result.rows.reserve(baseline.size() * adjustments.size());
    std::size_t index = 0;
    for (const auto& axis : axes) {
        for (const int percent : sensitivityRates) {
            const auto trials = chapterStarts(routes.adjustedStarts.at(index++));
            for (const auto& [chapter, base] : baseline) {
                const auto trial = trials.find(chapter);
                require(trial != trials.end(), "missing trial for chapter " + to_string(chapter));
                result.rows.push_back(compare(*base, *trial->second, axis, percent));
            }
        }
    }
    return result;
}
} // namespace hy
