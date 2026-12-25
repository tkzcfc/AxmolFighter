#include "bottleneck.hpp"
#include "progression.hpp"

#include <algorithm>
#include <array>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using std::to_string;
constexpr std::array<const char*, 5> resources{"金币", "攻击因子", "防御因子", "突破装置", "强化突破石"};

struct Observation {
    const Row& row;
    long long cleared, upgraded;
    std::string upgradeCause;
};
using History = std::vector<Observation>;

std::string upgradeCause(const Row& row) {
    std::string result;
    for (const auto* name : resources) {
        const auto& deficit = row.at(std::string("下步缺") + name);
        if (deficit.empty() || integer(deficit) <= 0) continue;
        if (!result.empty()) result += '|';
        result += name;
    }
    return result;
}

History history(const Table& rows, std::size_t start, std::size_t days, const Table& main) {
    const auto& profile = rows.at(start).at("场景");
    History result;
    result.reserve(days);
    long long cleared = 0, upgraded = 0;
    for (std::size_t i = 0; i < days; ++i) {
        const auto& row = rows.at(start + i);
        if (row.at("场景") != profile || row.at("天") != to_string(i + 1) || row.at("模拟天数") != to_string(days))
            throw std::runtime_error("Inconsistent simulation profile or observation day");

        const auto copies = integer(row.at("累计通关")), level = integer(row.at("八件同步强化级"));
        if (copies < cleared || copies > static_cast<long long>(main.size()) || level < upgraded ||
            copies - cleared != integer(row.at("当日通关")) || level - upgraded != integer(row.at("当日同步强化步数")))
            throw std::runtime_error("Inconsistent cumulative simulation progress");
        const auto& next = row.at("下关副本");
        const auto index = static_cast<std::size_t>(copies);
        if (index == main.size() ? !next.empty() : next != main[index].at("原键"))
            throw std::runtime_error("Next copy does not match the normal main route");
        if (next.empty() != row.at("下关阻塞").empty())
            throw std::runtime_error("Inconsistent main route blocker");
        const auto& target = row.at("下步强化目标");
        if (!target.empty() && integer(target) - 1 != level)
            throw std::runtime_error("Inconsistent next upgrade target");
        result.push_back({row, copies, level, target.empty() ? "" : upgradeCause(row)});
        cleared = copies;
        upgraded = level;
    }
    return result;
}

void arrivals(Dataset& out, const History& days, const Table& chapters) {
    const auto& final = days.back().row;
    const auto reached = [&](long long count) {
        return std::lower_bound(days.begin(), days.end(), count,
                                [](const Observation& day, long long n) { return day.cleared < n; });
    };
    long long prior = 0;
    for (const auto& chapter : chapters) {
        const auto last = prior + integer(chapter.at("本章关数"));
        const auto start = reached(prior), passed = reached(prior + 1), finished = reached(last);
        // 已校验下关副本与累计通关一一对应；跨过章首的当天不计入停留。
        const bool waited = start != passed;
        Row row{{"场景", final.at("场景")}, {"观察天数", final.at("模拟天数")}, {"章", chapter.at("章")},
                {"首副本", chapter.at("首副本")}, {"首关序号", to_string(prior + 1)},
                {"首通日", passed == days.end() ? "" : passed->row.at("天")},
                {"章末通关日", finished == days.end() ? "" : finished->row.at("天")},
                {"章首停留天数", to_string(passed - start)},
                {"章首状态", passed != days.end() ? "已首通" : waited ? "仍停留" : "未抵达"},
                {"期末等级", final.at("期末等级")}, {"期末通关", final.at("累计通关")}, {"期末强化", final.at("八件同步强化级")}};
        if (waited) {
            const auto& end = (passed - 1)->row;
            row["首次停留日"] = start->row.at("天");
            row["末次停留日"] = end.at("天");
            row["末次阻塞"] = end.at("下关阻塞");
            row["末次差到级经验"] = end.at("下关差到级经验");
            row["末次任务差经验"] = end.at("当前任务差到级经验");
            row["末次差体力"] = end.at("下关差体力");
        }
        for (const auto& column : out.columns) row.try_emplace(column, "");
        out.rows.push_back(std::move(row));
        prior = last;
    }
}

enum class Kind { Main, Upgrade };

void stalls(Dataset& out, const History& days, Kind kind) {
    const bool main = kind == Kind::Main;
    const auto* key = main ? "下关副本" : "下步强化目标";
    const auto cause = [main](const Observation& day) -> const std::string& {
        return main ? day.row.at("下关阻塞") : day.upgradeCause;
    };
    for (auto begin = days.begin(); begin != days.end();) {
        const auto& first = begin->row;
        const auto& target = first.at(key);
        if (target.empty() || cause(*begin).empty()) {
            ++begin;
            continue;
        }
        // 同一目标的缺口可以逐日变化，只有目标或阻塞状态变化才结束本段。
        auto after = begin + 1;
        while (after != days.end() && after->row.at(key) == target && !cause(*after).empty()) ++after;
        const auto& end = *(after - 1);
        const auto& last = end.row;
        const auto released = std::find_if(after, days.end(), [&](const Observation& day) {
            return main ? day.cleared > end.cleared : day.upgraded > end.upgraded;
        });
        Row row{{"场景", first.at("场景")}, {"观察天数", first.at("模拟天数")}, {"类别", main ? "主线" : "强化"},
                {"目标", target}, {"起日", first.at("天")}, {"止日", last.at("天")}, {"停留天数", to_string(after - begin)},
                {"解除日", released == days.end() ? "" : released->row.at("天")}, {"期末仍停留", after == days.end() ? "1" : "0"},
                {"首日原因", cause(*begin)}, {"末日原因", cause(end)}, {"首日等级", first.at("期末等级")},
                {"末日等级", last.at("期末等级")}, {"末日通关", last.at("累计通关")}, {"末日强化", last.at("八件同步强化级")}};
        if (main) {
            row["差到级经验"] = last.at("下关差到级经验");
            row["差任务经验"] = last.at("当前任务差到级经验");
            row["差体力"] = last.at("下关差体力");
        } else {
            for (const auto* name : resources) row[std::string("缺") + name] = last.at(std::string("下步缺") + name);
        }
        for (const auto& column : out.columns) row.try_emplace(column, "");
        out.rows.push_back(std::move(row));
        begin = after;
    }
}
} // namespace

BottleneckTimeline bottleneckTimeline(const fs::path& root, int days) {
    const auto daily = simulation(root, false, {"days=" + to_string(days)});
    const auto route = loadProgression(root);
    const auto count = static_cast<std::size_t>(days);
    if (days < 1 || daily.rows.size() != 4 * count)
        throw std::runtime_error("Expected four complete simulation histories");

    BottleneckTimeline result;
    result.arrivals.columns = {"场景", "观察天数", "章", "首副本", "首关序号", "首通日", "章末通关日", "首次停留日", "末次停留日",
                               "章首停留天数", "章首状态", "末次阻塞", "末次差到级经验", "末次任务差经验", "末次差体力",
                               "期末等级", "期末通关", "期末强化"};
    result.stalls.columns = {"场景", "观察天数", "类别", "目标", "起日", "止日", "停留天数", "解除日", "期末仍停留",
                             "首日原因", "末日原因", "首日等级", "末日等级", "末日通关", "末日强化", "差到级经验", "差任务经验",
                             "差体力", "缺金币", "缺攻击因子", "缺防御因子", "缺突破装置", "缺强化突破石"};
    std::set<std::string> profiles;
    for (std::size_t start = 0; start < daily.rows.size(); start += count) {
        const auto& profile = daily.rows[start].at("场景");
        if (profile.empty() || !profiles.insert(profile).second)
            throw std::runtime_error("Missing or duplicate simulation profile");
        const auto observations = history(daily.rows, start, count, route.main);
        arrivals(result.arrivals, observations, route.chapters);
        stalls(result.stalls, observations, Kind::Main);
        stalls(result.stalls, observations, Kind::Upgrade);
    }
    return result;
}
} // namespace hy
