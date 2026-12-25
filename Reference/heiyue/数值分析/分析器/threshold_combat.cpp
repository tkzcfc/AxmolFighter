#include "threshold.hpp"

#include "dungeon.hpp"
#include "progression.hpp"

#include <array>
#include <limits>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Int = long long;
using EntryKey = std::array<std::string, 4>;
using BatchKey = std::pair<std::string, std::string>;
using Batches = std::map<BatchKey, const Row*>;
using std::to_string;
constexpr Int maximum = std::numeric_limits<Int>::max();

void require(bool valid, const std::string& message) {
    if (!valid) throw std::runtime_error("Combat threshold: " + message);
}

EntryKey entryKey(const Row& row) {
    return {row.at("入口表"), row.at("原键"), row.at("难度档"), row.at("关卡序号")};
}

struct Route {
    const Row* entry;
    Batches batches;
};

using Starts = std::map<EntryKey, Route>;

Starts indexStarts(const DungeonRoutes& routes) {
    Starts starts;
    for (const auto& entry : routes.entries.rows) {
        if (!isDungeonChapterStart(entry)) continue;
        require(starts.emplace(entryKey(entry), Route{&entry, {}}).second, "duplicate chapter entry");
    }
    for (const auto& wave : routes.waves.rows) {
        const auto it = starts.find(entryKey(wave));
        if (it == starts.end()) continue;
        auto& route = it->second;
        require(wave.at("stage_id") == route.entry->at("stage_id"), "wave stage mismatch");
        if (wave.at("计入") == "0") continue;
        require(wave.at("计入") == "1" && wave.at("路径性质") == "图必经", "invalid mandatory wave");
        const BatchKey key{wave.at("room_id"), wave.at("波次")};
        require(route.batches.emplace(key, &wave).second, "duplicate mandatory wave");
    }
    return starts;
}

const Route& lookup(const Starts& starts, const Row& first, const std::string& panelKey) {
    const auto it = starts.find(entryKey(first));
    require(it != starts.end(), "missing chapter entry " + first.at("原键"));
    const auto& route = it->second;
    const auto& entry = *route.entry;
    for (const auto* field : {"章节键", "stage_id", "room_id", "首房规则", "任务开放等级", "recommend_fighting"})
        require(!first.at(field).empty() && entry.at(field) == first.at(field), "entry mismatch for " + first.at("原键"));
    require(entry.at("stage状态") == "已关联" && entry.at("参照键") == panelKey, "invalid reference panel");
    const auto rooms = integer(entry.at("计入房数")), extra = integer(entry.at("追加波数"));
    require(rooms > 0 && extra >= 0 && extra <= maximum - rooms &&
            rooms + extra == static_cast<Int>(route.batches.size()), "incomplete mandatory batches");
    return route;
}

// 对整数轮伤 D，ceil(HP / D) = ceil(ceil(HP) / D)。小数部分只需判非零，不转浮点。
Int ceilingHp(const std::string& text) {
    const auto dot = text.find('.');
    const auto whole = text.substr(0, dot);
    require(!whole.empty() && whole.find_first_not_of("0123456789") == std::string::npos, "invalid trial HP");
    const auto hp = integer(whole);
    if (dot == std::string::npos) return hp;
    const auto fraction = text.substr(dot + 1);
    require(!fraction.empty() && fraction.size() <= 5 && fraction.find_first_not_of("0123456789") == std::string::npos,
            "unsupported trial HP precision");
    if (fraction.find_first_not_of('0') == std::string::npos) return hp;
    require(hp < maximum, "trial HP overflow");
    return hp + 1;
}

Int cycleDamage(const Row& panel) {
    const auto basic = integer(panel.at("普攻六击")), skill = integer(panel.at("技能合计"));
    require(basic > 0 && skill >= 0 && skill <= maximum - basic, "invalid cycle damage");
    return basic + skill;
}

Int rounds(const std::vector<Int>& batches, Int damage) {
    require(damage > 0, "nonpositive cycle damage");
    Int total = 0;
    for (const auto hp : batches) {
        const auto count = hp ? 1 + (hp - 1) / damage : 0;
        require(count <= maximum - total, "round count overflow");
        total += count;
    }
    return total;
}

void damageThreshold(Row& row, const Route& recommended, const Route& task) {
    const auto recDamage = cycleDamage(*recommended.entry), taskDamage = cycleDamage(*task.entry);
    row.at("推荐轮伤") = to_string(recDamage);
    row.at("任务级轮伤") = to_string(taskDamage);
    require(recommended.entry->at("生存秒") == task.entry->at("生存秒") &&
            recommended.batches.size() == task.batches.size(), "inconsistent route scope");
    std::vector<Int> batches;
    bool survival = false;
    for (const auto& [key, wave] : recommended.batches) {
        const auto it = task.batches.find(key);
        require(it != task.batches.end(), "missing task-level batch");
        const auto& other = *it->second;
        // 复用逐波试算血量，其中已经按默认 KO 口径排除了随 Boss 清场的敌人。
        require(wave->at("规则") == other.at("规则") && wave->at("KO清场") == other.at("KO清场") &&
                wave->at("试算HP") == other.at("试算HP"), "inconsistent batch scope");
        if (wave->at("规则") == "生存") {
            require(wave->at("试算HP").empty() && wave->at("整轮").empty() && other.at("整轮").empty(),
                    "unexpected survival batch damage estimate");
            survival = true;
        } else {
            batches.push_back(ceilingHp(wave->at("试算HP")));
        }
    }
    if (survival) {
        require(integer(row.at("生存秒")) > 0 && row.at("推荐整轮").empty() && row.at("任务级整轮").empty(),
                "invalid survival estimate");
        return;
    }
    const auto target = integer(row.at("推荐整轮"));
    require(row.at("生存秒").empty() && target > 0 && rounds(batches, recDamage) == target &&
            rounds(batches, taskDamage) == integer(row.at("任务级整轮")), "reference round mismatch");

    Int low = 1, high = recDamage;
    while (low < high) {
        const auto mid = low + (high - low) / 2;
        if (rounds(batches, mid) <= target) high = mid;
        else low = mid + 1;
    }
    require(low > 1, "no positive damage below threshold");
    const auto critical = rounds(batches, low), below = rounds(batches, low - 1);
    require(critical <= target && below > target, "invalid damage threshold");
    row.at("等效最低轮伤") = to_string(low);
    row.at("临界整轮") = to_string(critical);
    row.at("少一点整轮") = to_string(below);
    row.at("轮伤差额") = to_string(low - taskDamage);
}

Int probeCapacity(const Row& panel) {
    const auto hp = integer(panel.at("参照HP")), peak = integer(panel.at("峰值探针"));
    const auto capacity = integer(panel.at("可承探针"));
    require(hp > 0 && peak > 0 && capacity == (hp - 1) / peak, "invalid probe capacity");
    return capacity;
}
} // namespace

Dataset thresholdCombat(const fs::path& root) {
    const auto progression = loadProgression(root);
    const auto recommended = dungeonRoutes(root, {});
    const auto task = dungeonRoutes(root, {}, DungeonReference::ChapterTaskLevel);
    const auto recStarts = indexStarts(recommended), taskStarts = indexStarts(task);
    require(progression.chapters.size() == 37 && recStarts.size() == progression.chapters.size() &&
            taskStarts.size() == progression.chapters.size(), "expected 37 chapter starts");

    Dataset result;
    result.columns = {"章", "首副本", "stage_id", "首房规则", "生存秒", "任务开放级", "推荐键", "推荐整轮", "任务级整轮",
        "推荐轮伤", "任务级轮伤", "等效最低轮伤", "临界整轮", "少一点整轮", "轮伤差额", "推荐可承探针", "任务级可承探针",
        "任务级峰值探针", "任务级生命", "等效最低生命", "生命差额"};
    for (const auto& first : progression.main) {
        if (!isDungeonChapterStart(first)) continue;
        const auto& chapter = progression.chapters.at(result.rows.size());
        require(chapter.at("章") == first.at("章节键") && chapter.at("首副本") == first.at("原键") &&
                chapter.at("首关首房") == first.at("room_id"), "chapter start mismatch");
        const auto& rec = lookup(recStarts, first, chapter.at("首推荐键"));
        const auto& level = lookup(taskStarts, first, chapter.at("任务开放级"));
        const auto capacity = probeCapacity(*rec.entry), taskCapacity = probeCapacity(*level.entry);
        const auto peak = integer(level.entry->at("峰值探针")), hp = integer(level.entry->at("参照HP"));
        // 固定任务级防御，承受目标击数后仍须至少剩一点生命。
        require(capacity <= (maximum - 1) / peak, "minimum HP overflow");
        const auto minimum = capacity * peak + 1;
        Row row = {{"章", chapter.at("章")}, {"首副本", first.at("原键")}, {"stage_id", first.at("stage_id")},
            {"首房规则", first.at("首房规则")}, {"生存秒", rec.entry->at("生存秒")}, {"任务开放级", chapter.at("任务开放级")},
            {"推荐键", chapter.at("首推荐键")}, {"推荐整轮", rec.entry->at("逐批整轮")}, {"任务级整轮", level.entry->at("逐批整轮")},
            {"推荐轮伤", ""}, {"任务级轮伤", ""}, {"等效最低轮伤", ""}, {"临界整轮", ""}, {"少一点整轮", ""}, {"轮伤差额", ""},
            {"推荐可承探针", to_string(capacity)}, {"任务级可承探针", to_string(taskCapacity)}, {"任务级峰值探针", to_string(peak)},
            {"任务级生命", to_string(hp)}, {"等效最低生命", to_string(minimum)}, {"生命差额", to_string(minimum - hp)}};
        damageThreshold(row, rec, level);
        result.rows.push_back(std::move(row));
    }
    require(result.rows.size() == progression.chapters.size(), "incomplete chapter thresholds");
    return result;
}
} // namespace hy
