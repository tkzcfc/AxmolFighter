#include "bottleneck.hpp"

#include "dungeon.hpp"
#include "progression.hpp"

#include <iomanip>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Starts = std::map<std::string, Row>;

Starts chapterRoutes(const fs::path& root, DungeonReference strategy) {
    auto entries = dungeonRoutes(root, {}, strategy).entries;
    Starts starts;
    for (auto& entry : entries.rows) {
        if (!isDungeonChapterStart(entry)) continue;
        const auto chapter = entry.at("章节键");
        if (!starts.emplace(chapter, std::move(entry)).second)
            throw std::runtime_error("Duplicate dungeon start for chapter " + chapter);
    }
    return starts;
}

const Row& joinedRoute(const Starts& starts, const Row& first, const std::string& panelKey) {
    const auto& chapter = first.at("章节键");
    const auto it = starts.find(chapter);
    if (it == starts.end() || panelKey.empty() || it->second.at("参照键") != panelKey)
        throw std::runtime_error("Missing dungeon reference for chapter " + chapter);
    const auto& route = it->second;
    for (const auto* field : {"原键", "关卡序号", "stage_id", "room_id", "任务键", "任务开放等级", "recommend_fighting"}) {
        if (first.at(field).empty() || route.at(field) != first.at(field))
            throw std::runtime_error("Inconsistent dungeon entry for chapter " + chapter);
    }
    return route;
}

std::string powerRatio(const Row& first) {
    const auto recommended = integer(first.at("推荐战力")), standard = integer(first.at("任务级标准战力"));
    if (recommended <= 0 || standard <= 0)
        throw std::runtime_error("Invalid chapter power for entry " + first.at("原键"));
    std::ostringstream out;
    out << std::fixed << std::setprecision(8) << static_cast<double>(recommended) / static_cast<double>(standard);
    return out.str();
}

long long gapChange(long long current, long long previous) {
    using Limits = std::numeric_limits<long long>;
    if ((previous < 0 && current > Limits::max() + previous) ||
        (previous > 0 && current < Limits::min() + previous))
        throw std::runtime_error("Chapter experience gap change overflow");
    return current - previous;
}
} // namespace

Dataset bottleneckGates(const fs::path& root) {
    const auto progression = loadProgression(root);
    const auto recommended = chapterRoutes(root, DungeonReference::ByOptions);
    const auto task = chapterRoutes(root, DungeonReference::ChapterTaskLevel);
    if (progression.chapters.size() != 37 || recommended.size() != progression.chapters.size() ||
        task.size() != progression.chapters.size())
        throw std::runtime_error("Expected 37 chapter starts in progression and dungeon routes");

    Dataset result;
    result.columns = {"章", "首副本", "stage_id", "首关序号", "本章关数", "任务键", "任务开放级", "直接等级",
        "到级经验", "章前首通经验", "前置任务经验", "账面差额", "较前章差额变化", "推荐键", "推荐战力",
        "任务级标准战力", "推荐除任务级标准", "首房规则", "口径", "生存秒", "追加波数", "计入敌HP", "试算HP",
        "推荐整轮", "任务级整轮", "推荐可承探针", "任务级可承探针", "推荐峰值探针", "任务级峰值探针"};

    long long previous = 0;
    for (std::size_t i = 0; i < progression.main.size(); ++i) {
        const auto& first = progression.main[i];
        if (!isDungeonChapterStart(first)) continue;
        // loadProgression 已逐章核对任务、直接门槛、战力和累计经验；这里补齐首房与两套面板的入口连接。
        const auto& chapter = progression.chapters.at(result.rows.size());
        if (first.at("章节键") != chapter.at("章") || first.at("room_id") != chapter.at("首关首房") ||
            integer(first.at("任务键")) <= 0)
            throw std::runtime_error("Inconsistent first entry for chapter " + chapter.at("章"));
        const auto& rec = joinedRoute(recommended, first, chapter.at("首推荐键"));
        const auto& level = joinedRoute(task, first, chapter.at("任务开放级"));
        const auto gap = integer(chapter.at("到任务级账面差额"));
        const auto change = result.rows.empty() ? "" : std::to_string(gapChange(gap, previous));
        previous = gap;

        result.rows.push_back({
            {"章", chapter.at("章")}, {"首副本", chapter.at("首副本")}, {"stage_id", first.at("stage_id")},
            {"首关序号", std::to_string(i + 1)}, {"本章关数", chapter.at("本章关数")}, {"任务键", first.at("任务键")},
            {"任务开放级", chapter.at("任务开放级")}, {"直接等级", first.at("开放等级")},
            {"到级经验", chapter.at("到任务级累计经验")}, {"章前首通经验", chapter.at("此前各关一次展示经验")},
            {"前置任务经验", chapter.at("主线依赖链前置任务经验")}, {"账面差额", std::to_string(gap)},
            {"较前章差额变化", change}, {"推荐键", rec.at("参照键")}, {"推荐战力", first.at("推荐战力")},
            {"任务级标准战力", first.at("任务级标准战力")}, {"推荐除任务级标准", powerRatio(first)},
            {"首房规则", rec.at("首房规则")}, {"口径", rec.at("口径")}, {"生存秒", rec.at("生存秒")},
            {"追加波数", rec.at("追加波数")}, {"计入敌HP", rec.at("计入敌HP")}, {"试算HP", rec.at("试算HP")},
            {"推荐整轮", rec.at("逐批整轮")}, {"任务级整轮", level.at("逐批整轮")},
            {"推荐可承探针", rec.at("可承探针")}, {"任务级可承探针", level.at("可承探针")},
            {"推荐峰值探针", rec.at("峰值探针")}, {"任务级峰值探针", level.at("峰值探针")}});
    }
    if (result.rows.size() != progression.chapters.size())
        throw std::runtime_error("Incomplete chapter gate coverage");
    return result;
}
} // namespace hy
