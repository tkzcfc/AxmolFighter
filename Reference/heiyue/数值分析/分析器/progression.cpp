#include "progression.hpp"

#include <limits>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Int = long long;

void check(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

Int value(const Row& row, const char* key) {
    return integer(row.at(key));
}

Int add(Int total, Int n) {
    check(n >= 0 && n <= std::numeric_limits<Int>::max() - total, "Invalid progression cost or reward");
    return total + n;
}

// 章节表按省份配置排列。副本号可跳号，章内必须按显式序号完整对应。
Table normalMain(const Table& data, const Table& chapters) {
    std::map<std::pair<Int, Int>, const Row*> positions;
    std::set<Int> keys;
    for (const auto& r : data) {
        if (r.at("入口表") != "map_copy_main" || r.at("选关口径") == "仅配置" ||
            r.at("归属") != "章节内" || r.at("难度档") != "1") continue;
        const auto pos = std::make_pair(value(r, "章节键"), value(r, "章内序号"));
        check(!r.at("选关口径").empty() && r.at("stage状态") == "已关联" && value(r, "原键") > 0,
              "Invalid normal main entry");
        check(positions.emplace(pos, &r).second && keys.insert(value(r, "原键")).second,
              "Duplicate normal main position or key");
    }
    Table rows;
    rows.reserve(positions.size());
    std::set<Int> seen;
    for (const auto& chapter : chapters) {
        const Int id = value(chapter, "章"), size = value(chapter, "本章关数");
        check(id > 0 && seen.insert(id).second && size > 0 && size <= static_cast<Int>(positions.size() - rows.size()),
              "Invalid chapter or stage count");
        for (Int i = 1; i <= size; ++i) {
            const auto& row = *positions.at({id, i});
            check(i == 1 || row.at("开放等级").empty(), "Direct gate outside chapter start");
            rows.push_back(row);
        }
        const auto& last = rows.back();
        check(last.at("原键") == chapter.at("末副本") && last.at("推荐战力") == chapter.at("末推荐战力") &&
              last.at("recommend_fighting") == chapter.at("末推荐键"), "Inconsistent chapter end");
    }
    check(!rows.empty() && rows.size() == positions.size(), "Incomplete chapter coverage");
    return rows;
}

void checkStart(const Row& first, const Row& chapter, Int exp, Int tasks) {
    const Int need = value(chapter, "到任务级累计经验");
    check(need >= 0 && need - add(exp, tasks) == value(chapter, "到任务级账面差额") &&
          first.at("原键") == chapter.at("首副本") && first.at("推荐战力") == chapter.at("首推荐战力") &&
          first.at("recommend_fighting") == chapter.at("首推荐键") && first.at("任务键") == chapter.at("首关条件1任务") &&
          first.at("任务开放等级") == chapter.at("任务开放级") && first.at("开放等级") == chapter.at("首关条件2等级") &&
          first.at("任务级标准战力") == chapter.at("任务级标准战力") && first.at("任务级到级经验") == chapter.at("到任务级累计经验") &&
          exp == value(chapter, "此前各关一次展示经验"), "Inconsistent chapter start or prior experience");
    if (first.at("开放等级").empty()) return;
    check(value(first, "开放等级") > 0 && first.at("开放等级") == first.at("任务开放等级") &&
          first.at("直接级到级经验") == first.at("任务级到级经验") &&
          first.at("直接级标准战力") == first.at("任务级标准战力") && value(first, "直接级标准战力") > 0 &&
          value(first, "推荐战力") > 0, "Inconsistent direct gate");
}

// 门槛前的累计值做差，包含起点关及其任务，不提前计入终点关或终点任务。
struct Gate {
    const Row& row;
    Int stages, stamina, exp, tasks;
};

Row interval(const Gate& a, const Gate& b) {
    const Int need = value(b.row, "直接级到级经验") - value(a.row, "直接级到级经验");
    const Int stages = b.exp - a.exp, tasks = b.tasks - a.tasks;
    check(value(b.row, "开放等级") > value(a.row, "开放等级") && need > 0 && b.stages > a.stages,
          "Invalid progression interval");
    return {{"起点", a.row.at("原键")}, {"终点", b.row.at("原键")},
            {"起级", a.row.at("开放等级")}, {"终级", b.row.at("开放等级")},
            {"关数", std::to_string(b.stages - a.stages)}, {"体力", std::to_string(b.stamina - a.stamina)},
            {"升级经验", std::to_string(need)}, {"关卡经验", std::to_string(stages)}, {"任务经验", std::to_string(tasks)},
            {"差额", std::to_string(need - add(stages, tasks))},
            {"起标准", a.row.at("直接级标准战力")}, {"终标准", b.row.at("直接级标准战力")},
            {"起推荐", a.row.at("推荐战力")}, {"终推荐", b.row.at("推荐战力")}};
}

Table intervals(const Table& main, const Table& chapters) {
    std::vector<Gate> gates;
    Int stages = 0, stamina = 0, exp = 0, tasks = 0;
    std::size_t index = 0;
    for (const auto& row : main) {
        if (value(row, "章内序号") == 1) {
            const auto& chapter = chapters.at(index++);
            const Int before = value(chapter, "主线依赖链前置任务经验");
            check(before >= tasks, "Decreasing task experience");
            tasks = before;
            checkStart(row, chapter, exp, tasks);
            if (!row.at("开放等级").empty()) gates.push_back({row, stages, stamina, exp, tasks});
        }
        ++stages;
        stamina = add(stamina, value(row, "cost_strength"));
        exp = add(exp, value(row, "exp"));
    }
    check(gates.size() >= 2, "Not enough direct gates");
    Table gaps;
    for (std::size_t i = 1; i < gates.size(); ++i) gaps.push_back(interval(gates[i - 1], gates[i]));
    return gaps;
}
} // namespace

Table detail::readDifficulty(const fs::path& root) {
    return readCsv(root / fs::u8path("14成长与难度/成长难度对照.csv"));
}

Progression detail::buildProgression(const fs::path& root, const Table& difficulty) try {
    Progression data;
    data.chapters = readCsv(root / fs::u8path("01成长/普通主线章节对照.csv"));
    data.main = normalMain(difficulty, data.chapters);
    data.gaps = intervals(data.main, data.chapters);
    return data;
} catch (const std::out_of_range&) {
    throw std::runtime_error("Missing progression column or chapter position");
} catch (const std::invalid_argument& error) {
    throw std::runtime_error(error.what());
}

Progression loadProgression(const fs::path& root) {
    return detail::buildProgression(root, detail::readDifficulty(root));
}
} // namespace hy
