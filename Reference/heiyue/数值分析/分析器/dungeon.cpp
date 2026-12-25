#include "dungeon.hpp"
#include "sensitivity.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <limits>
#include <set>
#include <sstream>
#include <stdexcept>
#include <tuple>

namespace hy {
namespace {

using Int = long long;
using Index = std::map<Int, const Row*>;
using Attributes = std::map<std::pair<Int, Int>, const Row*>;
using Batches = std::map<Int, Index>; // 波次 → 来源房原槽位，不按怪物 ID 合并。
using std::to_string;

void require(bool valid, const std::string& message) {
    if (!valid) throw std::runtime_error("Dungeon: " + message);
}

Index indexRows(const Table& data, const std::string& column) {
    Index result;
    for (const auto& row : data) {
        const auto key = integer(row.at(column));
        require(result.emplace(key, &row).second, "duplicate key " + to_string(key));
    }
    return result;
}

const Row& lookup(const Index& index, Int key, const std::string& source) {
    const auto it = index.find(key);
    require(it != index.end(), "missing " + source + " key " + to_string(key));
    return *it->second;
}

std::string fmt(double value) {
    require(std::isfinite(value), "non-finite result");
    std::ostringstream out;
    out << std::fixed << std::setprecision(6) << value;
    auto text = out.str();
    text.erase(text.find_last_not_of('0') + 1);
    if (text.back() == '.') text.pop_back();
    return text;
}

// 按属性表的五位定点精度累加，避免恰满整轮时因浮点尾差多算一轮。
constexpr Int scale = 100000;
Int hpUnits(const std::string& text) {
    const auto units = number(text) * scale;
    require(units >= 0 && units < static_cast<double>(std::numeric_limits<Int>::max()), "invalid HP");
    return std::llround(units);
}

std::string hpText(Int units, Int precision = scale) {
    auto text = to_string(units / precision);
    if (units % precision) {
        text += "." + to_string(precision + units % precision).substr(1);
        text.erase(text.find_last_not_of('0') + 1);
    }
    return text;
}

struct Panel {
    Int hp = 0, defense = 0, damage = 0;
    Int trialMultiplier = 1, trialScale = scale;
    double probeMultiplier = 1.0;
};

Panel reference(const Row& entry, const DungeonOptions& options, const Index& fights,
                const Index& hurts, const Table& chain, const DungeonAdjustment* adjustment, Row& output) {
    const auto& recommendation = entry.at("recommend_fighting");
    if (!options.level && recommendation.empty()) return {};
    const auto key = options.level ? options.level : integer(recommendation);
    const auto& fight = lookup(fights, key, "entity_fight_value");
    Panel panel;
    panel.hp = integer(fight.at("hp"));
    panel.defense = integer(fight.at("def"));
    auto attack = integer(fight.at("atk"));
    if (adjustment) {
        const auto percent = adjustment->percent;
        switch (adjustment->axis) {
        case DungeonAxis::Attack: attack = sensitivityScale(attack, percent); break;
        case DungeonAxis::Defense: panel.defense = sensitivityScale(panel.defense, percent); break;
        case DungeonAxis::Health: panel.hp = sensitivityScale(panel.hp, percent); break;
        case DungeonAxis::EnemyHealth:
            // KO 选取试算血量后再乘百分数；定点多保留两位，整轮取整前不截断。
            panel.trialMultiplier = percent;
            panel.trialScale = scale * 100;
            break;
        case DungeonAxis::ProbeRate: panel.probeMultiplier = percent / 100.0; break;
        }
    }
    require(key > 0 && panel.hp > 0 && attack > 0 && panel.defense >= 0, "invalid reference panel");
    const auto standard = static_cast<double>(attack) + number(lookup(hurts, key, "skill_hurt").at("hurt"));
    // 所有参战敌人的物防在逐位连接属性时核验为零。人物防御只用于来袭探针。
    const auto [basic, skill] = dungeonCycle(chain, standard, 1.0, options.hits);
    require(basic > 0, "zero basic damage");
    output.at("参照键") = to_string(key);
    output.at("参照HP") = to_string(panel.hp);
    output.at("参照攻") = to_string(attack);
    output.at("参照防") = to_string(panel.defense);
    output.at("窗口百分数") = to_string(options.window);
    output.at("每段命中") = to_string(options.hits);
    output.at("普攻六击") = to_string(basic);
    output.at("技能合计") = to_string(skill);
    panel.damage = basic + skill;
    return panel;
}

struct Batch {
    Int count = 0, hp = 0, boss = 0, peak = 0;
    std::string level;
};

Batch evaluate(const Index& slots, const Row& room, Int source, Int tier, Int added,
               const Attributes& attributes, const Panel& panel, bool first) {
    Batch result;
    const auto where = "stage " + room.at("stage_id") + " room " + room.at("room_id");
    for (const auto& [slot, spawn] : slots) {
        const auto& m = *spawn;
        require(slot > 0 && integer(m.at("来源房间")) == source && m.at("路径性质") == room.at("路径性质"),
                "invalid spawn link at " + where);
        if (m.at("敌方") == "0") continue;
        require(m.at("敌方") == "1" && m.at("清场检查") == "1" && m.at("状态") == "已算",
                "unresolved enemy at " + where);
        auto level = integer(m.at("等级"));
        if (tier) {
            const auto levels = intList(m.at("探索各档等级"));
            require(levels.size() == 3, "missing exploration levels at " + where);
            level = levels.at(static_cast<std::size_t>(tier - 1));
        }
        require(level > 0 && level - added == integer(m.at("房间值")), "enemy level mismatch at " + where);
        const auto it = attributes.find({integer(m.at("monster_id")), level});
        require(it != attributes.end(), "missing enemy attributes at " + where);
        const auto& attr = *it->second;
        const auto hp = hpUnits(attr.at("hp"));
        const auto attack = number(attr.at("atk")), standard = number(attr.at("标准伤害"));
        require(attr.at("状态") == "已算" && attr.at("role_type") == m.at("role_type") &&
                number(attr.at("def")) == 0 && attack > 0 && standard >= 0 && hp > 0,
                "unsupported enemy attributes at " + where);
        if (first) {
            require(result.level.empty() || result.level == to_string(level), "mixed first room levels at " + where);
            result.level = to_string(level);
        }
        ++result.count;
        result.hp += hp;
        if (m.at("role_type") == "4") result.boss += hp;
        if (panel.hp) {
            const auto probe = std::floor(standard * (attack / (attack + static_cast<double>(panel.defense))) *
                                          panel.probeMultiplier);
            require(probe < static_cast<double>(std::numeric_limits<Int>::max()), "probe overflow");
            result.peak = std::max(result.peak, static_cast<Int>(probe));
        }
    }
    return result;
}

struct Totals {
    Int rooms = 0, count = 0, hp = 0, trial = 0, rounds = 0, peak = 0, extra = 0, survival = 0;
    bool ko = false;
};

void summarize(Row& row, const Totals& sum, const Panel& panel, const DungeonOptions& options) {
    auto& scope = row.at("口径");
    if (sum.survival) scope += "；生存到时或清场，不估输出";
    if (sum.extra) scope += "；防守逐波取整，不含等待";
    if (sum.ko) scope += "；假设KO清场，仅计Boss血量";
    if (!sum.count) scope += "；无静态敌位";
    if (!panel.hp) scope += "；无推荐面板";
    row.at("计入房数") = to_string(sum.rooms);
    row.at("计入敌数") = to_string(sum.count);
    row.at("计入敌HP") = hpText(sum.hp);
    row.at("追加波数") = to_string(sum.extra);
    if (sum.survival) row.at("生存秒") = to_string(sum.survival);
    if (sum.count && !sum.survival) {
        row.at("试算HP") = hpText(sum.trial, panel.trialScale);
        if (panel.hp) {
            row.at("逐批整轮") = to_string(sum.rounds);
            row.at("折合输出秒") = fmt(static_cast<double>(sum.rounds) * 400 / static_cast<double>(options.window));
        }
    }
    if (sum.peak) {
        require(options.reserve <= std::numeric_limits<Int>::max() / sum.peak, "reserved damage overflow");
        row.at("峰值探针") = to_string(sum.peak);
        row.at("可承探针") = to_string((panel.hp - 1) / sum.peak);
        row.at("预留击数") = to_string(options.reserve);
        row.at("预留后HP") = to_string(panel.hp - options.reserve * sum.peak);
    }
}

} // namespace

std::pair<long long, long long> dungeonCycle(const Table& chain, double standard,
                                             double defenseRatio, long long hits) {
    require(std::isfinite(standard) && standard >= 0 && defenseRatio >= 0 && defenseRatio <= 1 &&
            hits >= 0 && hits <= 1000, "invalid cycle inputs");
    constexpr auto maximum = std::numeric_limits<Int>::max();
    Int basic = 0, skill = 0;
    int basicCount = 0, skillCount = 0;
    for (const auto& hit : chain) {
        if (hit.at("组") != "主角") continue;
        const auto rate = number(hit.at("hurt_rate")), mp = number(hit.at("MP"));
        const auto cd = integer(hit.at("CD毫秒"));
        require(integer(hit.at("hurt_type")) == 0 && rate > 0 && std::isfinite(rate), "invalid physical hit");
        const bool paid = mp > 0 && cd == 4000;
        require(paid || (mp == 0 && cd == 0), "unsupported player MP/CD combination");
        const auto damage = std::floor(standard * defenseRatio * rate);
        require(damage < static_cast<double>(maximum), "collision damage overflow");
        auto& total = paid ? skill : basic;
        const auto value = static_cast<Int>(damage);
        require(total <= maximum - value, "hit chain damage overflow");
        total += value;
        ++(paid ? skillCount : basicCount);
    }
    require(basicCount == 6 && skillCount == 3, "expected six basic and three skill hits");
    require(!hits || skill <= (maximum - basic) / hits, "cycle damage overflow");
    return {basic, skill * hits};
}

bool isDungeonChapterStart(const Row& entry) {
    return entry.at("入口表") == "map_copy_main" && entry.at("归属") == "章节内" &&
           entry.at("难度档") == "1" && entry.at("章内序号") == "1";
}

DungeonRoutes dungeonRoutes(const fs::path& root, const DungeonOptions& options, DungeonReference strategy,
                            const std::vector<DungeonAdjustment>& adjustments) {
    require(options.window >= 1 && options.window <= 100 && options.hits >= 0 && options.hits <= 1000 &&
            options.reserve >= 0 && options.reserve <= 1000000 && options.level >= 0 && options.level <= 150,
            "invalid route options");
    require(strategy == DungeonReference::ByOptions || !options.level, "conflicting reference levels");
    require(adjustments.empty() || strategy == DungeonReference::ChapterTaskLevel,
            "adjustments require chapter task panels");
    for (const auto& adjustment : adjustments) require(adjustment.percent > 0, "invalid adjustment percentage");
    const auto& base = root;
    auto entries = readCsv(base / "14成长与难度/成长难度对照.csv");
    const auto stages = readCsv(base / "03关卡/关卡.csv");
    const auto rooms = readCsv(base / "03关卡/房间.csv");
    const auto monsters = readCsv(base / "03关卡/怪物.csv");
    const auto attrs = readCsv(base / "03关卡/属性.csv");
    const auto fightValues = readCsv(base / "00数据/明细/entity_fight_value.csv");
    const auto skillHurt = readCsv(base / "00数据/明细/skill_hurt.csv");
    const auto chain = readCsv(base / "05实战/命中链.csv");
    const auto stageById = indexRows(stages, "stage_id");
    const auto fights = indexRows(fightValues, "原行键"), hurts = indexRows(skillHurt, "原行键");
    const auto key = [](const Row& row) {
        return std::tie(row.at("入口表"), row.at("原键"), row.at("难度档"), row.at("关卡序号"));
    };
    require(entries.size() == 949, "expected 949 entries");
    std::sort(entries.begin(), entries.end(), [&](const Row& a, const Row& b) { return key(a) < key(b); });
    require(std::adjacent_find(entries.begin(), entries.end(), [&](const Row& a, const Row& b) {
        return key(a) == key(b);
    }) == entries.end(), "duplicate entry key");

    Attributes attributes;
    for (const auto& row : attrs)
        require(attributes.emplace(std::make_pair(integer(row.at("monster_id")), integer(row.at("等级"))),
                                   &row).second, "duplicate monster attributes");
    std::map<Int, Index> byStage;
    Index templates;
    for (const auto& room : rooms) {
        const auto id = integer(room.at("room_id"));
        const auto source = templates.emplace(id, &room).first->second;
        require(source->at("初始怪物") == room.at("初始怪物") && source->at("来源表") == room.at("来源表"),
                "conflicting spawn template " + to_string(id));
        if (!room.at("stage_id").empty())
            require(byStage[integer(room.at("stage_id"))].emplace(id, &room).second, "duplicate stage room");
    }
    std::map<std::pair<Int, Int>, Batches> spawns;
    for (const auto& m : monsters) {
        if (m.at("stage_id").empty()) continue;
        const auto sid = integer(m.at("stage_id")), rid = integer(m.at("room_id"));
        require(byStage.count(sid) && byStage.at(sid).count(rid), "orphan spawn");
        auto& slots = spawns[{sid, rid}][integer(m.at("波次"))];
        require(slots.emplace(integer(m.at("槽位")), &m).second, "duplicate spawn slot");
    }

    const Args copied = {"入口表", "原键", "难度档", "关卡序号", "难度", "归属", "选关口径", "章节键", "章内序号",
        "入口名", "stage_id", "stage状态", "room_id", "add_level", "系统开放等级", "难度开放等级", "请求显示等级",
        "开放等级", "任务键", "任务开放等级", "unlock_type", "unlock_value", "recommend_fighting", "推荐战力",
        "战力口径", "cost_strength", "stage_pass_time", "首房规则", "首房敌级", "首房敌HP"};
    DungeonRoutes result;
    result.entries.columns = copied;
    const Args extra = {"口径", "计入房数", "可选或候选房数", "计入敌数", "计入敌HP", "试算HP", "生存秒", "追加波数",
        "参照键", "参照HP", "参照攻", "参照防", "窗口百分数", "每段命中", "普攻六击", "技能合计", "逐批整轮",
        "折合输出秒", "峰值探针", "可承探针", "预留击数", "预留后HP"};
    result.entries.columns.insert(result.entries.columns.end(), extra.begin(), extra.end());
    result.waves.columns = {"入口表", "原键", "难度档", "关卡序号", "stage_id", "room_id", "路径性质", "计入", "规则",
        "波次", "来源房间", "敌数", "敌HP", "试算HP", "整轮", "峰值探针", "KO清场", "BossHP", "清场检查数", "来源表", "口径"};
    Int missing = 0;
    const auto simulate = [&](const Row& entry, Row& output, const DungeonAdjustment* adjustment) {
        for (const auto& name : copied) output.emplace(name, entry.at(name));
        for (const auto& name : extra) output.emplace(name, "");
        const auto sid = integer(entry.at("stage_id"));
        const auto where = " at stage " + to_string(sid);
        const auto& table = entry.at("入口表");
        const bool main = table == "map_copy_main", explore = table == "map_copy";
        auto panelOptions = options;
        if (strategy == DungeonReference::ChapterTaskLevel && isDungeonChapterStart(entry)) {
            const auto& level = entry.at("任务开放等级");
            require(!level.empty(), "missing chapter task level" + where);
            panelOptions.level = integer(level);
            require(panelOptions.level > 0 && panelOptions.level <= 150, "invalid chapter task level" + where);
        }
        if (entry.at("stage状态") == "缺表键") {
            require(!adjustment && !stageById.count(sid) && entry.at("room_id").empty() && entry.at("首房敌HP").empty(),
                    "inconsistent missing stage" + where);
            output.at("口径") = "缺失stage键，未解析";
            ++missing;
            return;
        }
        require(entry.at("stage状态") == "已关联" && (main || explore || table == "map_activity_copy"),
                "invalid entry status or table" + where);
        const auto& stage = lookup(stageById, sid, "stage");
        const auto start = integer(stage.at("room_id"));
        require(intList(stage.at("缺房")).empty() && integer(entry.at("room_id")) == start && byStage.count(sid),
                "broken root" + where);
        const auto& linked = byStage.at(sid);
        auto ids = intList(stage.at("房间集合"));
        std::sort(ids.begin(), ids.end());
        require(ids.size() == linked.size() && static_cast<Int>(ids.size()) == integer(stage.at("房间数")) &&
                std::adjacent_find(ids.begin(), ids.end()) == ids.end() && linked.count(start), "invalid rooms" + where);
        std::set<Int> required{start}, optional;
        const auto tier = explore ? integer(entry.at("难度档")) : 0;
        const auto added = integer(entry.at("add_level"));
        if (main) {
            const auto mandatory = intList(stage.at("图必经房")), branches = intList(stage.at("图可选房"));
            required = std::set<Int>(mandatory.begin(), mandatory.end());
            optional.insert(branches.begin(), branches.end());
            require(required.count(start) && required.size() == mandatory.size() && optional.size() == branches.size() &&
                    required.size() + optional.size() == ids.size() && added == integer(stage.at("主线增级")),
                    "invalid main graph" + where);
            output.at("口径") = "主线图必经";
        } else if (explore) {
            const auto increases = intList(stage.at("探索各档增级"));
            require(tier >= 1 && tier <= 3 && increases.size() == 3 &&
                    increases.at(static_cast<std::size_t>(tier - 1)) == added, "invalid exploration tier" + where);
            output.at("口径") = "探索配置起点，按请求档取级";
        } else {
            require(added == 0, "unexpected activity level increase" + where);
            output.at("口径") = "活动配置起点，静态估算";
        }
        const auto panel = reference(entry, panelOptions, fights, hurts, chain, adjustment, output);
        Totals sum;
        for (const auto rid : ids) {
            const auto& room = lookup(linked, rid, "room");
            const bool first = rid == start, take = required.count(rid) != 0;
            const auto& path = room.at("路径性质");
            const auto& rule = room.at("规则");
            require(path == (main ? (take ? "图必经" : "图可选") : (first ? "配置起点" : "候选")) &&
                    (!main || (optional.count(rid) != 0) != take), "inconsistent room scope" + where);
            const bool survival = main && rule == "生存";
            const auto roomType = integer(room.at("room_type"));
            const auto more = intList(room.at("后续波次模板"));
            require(rule == "防守" ? more == intList(room.at("battle_rule_param")) : more.empty(),
                    "invalid defense templates" + where);
            if (take) {
                ++sum.rooms;
                sum.extra += static_cast<Int>(more.size());
                if (survival) {
                    const auto seconds = intList(room.at("battle_rule_param"));
                    require(seconds.size() == 1 && seconds.front() > 0 && !sum.survival, "invalid survival timer" + where);
                    sum.survival = seconds.front();
                }
            }
            const auto& batches = spawns[{sid, rid}];
            Int count = 0, hp = 0, positions = 0;
            // 用模板序列生成批次，包括空房及仅有友军的初始波。重复模板按引用次数分别结算。
            for (std::size_t wave = 0; wave <= more.size(); ++wave) {
                const auto source = wave ? more[wave - 1] : rid;
                const auto& origin = lookup(templates, source, "wave template");
                const auto lineup = intList(origin.at("初始怪物"));
                const Index empty;
                const auto found = batches.find(static_cast<Int>(wave));
                const auto& slots = found == batches.end() ? empty : found->second;
                std::size_t expected = 0;
                for (std::size_t i = 0; i < lineup.size(); ++i) {
                    if (lineup[i] <= 0) continue;
                    ++expected;
                    const auto& monster = lookup(slots, static_cast<Int>(i + 1), "spawn slot");
                    require(integer(monster.at("monster_id")) == lineup[i] && monster.at("来源表") == origin.at("来源表"),
                            "spawn template mismatch" + where);
                }
                require(slots.size() == expected, "unexpected spawn" + where);
                positions += static_cast<Int>(slots.size());
                const auto batch = evaluate(slots, room, source, tier, added, attributes, panel, first);
                count += batch.count;
                hp += batch.hp;
                if (first && batch.count) require(batch.level == entry.at("首房敌级"), "first level mismatch" + where);
                const bool ko = main && roomType != 0 && (rule == "无" || rule == "清怪") && batch.boss > 0;
                const auto rawTrial = ko ? batch.boss : batch.hp;
                require(rawTrial <= std::numeric_limits<Int>::max() / panel.trialMultiplier, "trial HP overflow");
                const auto trial = rawTrial * panel.trialMultiplier;
                // 先把正的定点 HP 向上取整到点，再除以整数轮伤；不跨波保留溢出。
                const auto rounds = panel.damage && !survival && trial ? 1 + (trial - 1) / panel.trialScale / panel.damage : 0;
                if (!adjustment) {
                    Row detail = {{"入口表", table}, {"原键", entry.at("原键")}, {"难度档", entry.at("难度档")},
                        {"关卡序号", entry.at("关卡序号")}, {"stage_id", entry.at("stage_id")}, {"room_id", to_string(rid)},
                        {"路径性质", path}, {"计入", take ? "1" : "0"}, {"规则", rule}, {"波次", to_string(wave)},
                        {"来源房间", to_string(source)}, {"敌数", to_string(batch.count)}, {"敌HP", hpText(batch.hp)},
                        {"试算HP", survival ? "" : hpText(trial)}, {"整轮", panel.hp && !survival ? to_string(rounds) : ""},
                        {"峰值探针", batch.peak ? to_string(batch.peak) : ""}, {"KO清场", ko ? "1" : "0"},
                        {"BossHP", hpText(batch.boss)}, {"清场检查数", to_string(batch.count)},
                        {"来源表", origin.at("来源表")}, {"口径", room.at("口径")}};
                    result.waves.rows.push_back(std::move(detail));
                }
                if (!take) continue;
                sum.count += batch.count;
                sum.hp += batch.hp;
                require(trial <= std::numeric_limits<Int>::max() - sum.trial, "total trial HP overflow");
                sum.trial += trial;
                sum.rounds += rounds;
                sum.peak = std::max(sum.peak, batch.peak);
                sum.ko = sum.ko || ko;
            }
            require(batches.empty() || (batches.begin()->first >= 0 && batches.rbegin()->first <= static_cast<Int>(more.size())),
                    "unexpected wave" + where);
            require(positions == integer(room.at("出生位数")) && count == integer(room.at("敌方数")) &&
                    count == integer(room.at("清场检查数")) && integer(room.at("未解敌数")) == 0 &&
                    (!added || !explore ? hp == hpUnits(room.at("敌HP合计")) : true), "room totals mismatch" + where);
            if (first) require(rule == entry.at("首房规则") && count == integer(entry.at("首房敌数")) &&
                    hp == hpUnits(entry.at("首房敌HP")) && static_cast<Int>(more.size()) == integer(entry.at("追加波数")),
                    "first room mismatch" + where);
        }
        if (main) require(sum.rooms == integer(entry.at("主线图必经房数")) && sum.hp == hpUnits(entry.at("主线图必经敌HP")) &&
                          sum.hp == hpUnits(stage.at("图必经房敌HP")), "mandatory totals mismatch" + where);
        output.at("可选或候选房数") = to_string(ids.size() - required.size());
        summarize(output, sum, panel, options);
    };
    result.adjustedStarts.resize(adjustments.size());
    for (const auto& entry : entries) {
        simulate(entry, result.entries.rows.emplace_back(), nullptr);
        if (adjustments.empty() || !isDungeonChapterStart(entry)) continue;
        for (std::size_t i = 0; i < adjustments.size(); ++i)
            simulate(entry, result.adjustedStarts[i].emplace_back(), &adjustments[i]);
    }
    require(missing == 25, "expected 25 missing stage links");
    return result;
}

} // namespace hy
