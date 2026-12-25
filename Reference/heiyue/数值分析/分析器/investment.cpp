#include "models.hpp"

#include <algorithm>
#include <array>
#include <iomanip>
#include <initializer_list>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using Amounts = std::map<Count, Count>;
using Index = std::map<Count, Row>;
using std::to_string;

constexpr Count parts = 8, equipCap = 400, slotCap = 280;
constexpr Count hp = 5, attack = 6, defense = 7;
constexpr Count gold = 18000, attackFactor = 10010, defenseFactor = 10011;
constexpr Count device = 10020, stone = 11271;

Index indexed(const fs::path& file, const char* key) {
    Index result;
    for (auto& row : readCsv(file)) {
        const auto id = integer(row.at(key));
        if (!result.emplace(id, std::move(row)).second)
            throw std::runtime_error(file.u8string() + ": duplicate " + key + " " + to_string(id));
    }
    return result;
}

enum class Pairing { Sparse, Upgrade };

// 只有稀疏材料和进阶属性接受占位、重复计件与缺项补零。升级行必须区分缺 ID 和明示零。
Amounts paired(const Row& row, const char* keys, const char* values,
               std::initializer_list<Count> allowed, Pairing mode = Pairing::Sparse) {
    const auto ids = intList(row.at(keys));
    const auto nums = intList(row.at(values));
    if (ids.empty() || ids.size() != nums.size())
        throw std::runtime_error(std::string("Invalid paired arrays: ") + keys + ", " + values);
    Amounts result;
    for (std::size_t i = 0; i < ids.size(); ++i) {
        if (mode == Pairing::Sparse && ids.size() == 1 && ids[i] == 0 && nums[i] == 0) continue;
        if (ids[i] <= 0 || nums[i] < 0 ||
            (allowed.size() && std::find(allowed.begin(), allowed.end(), ids[i]) == allowed.end()))
            throw std::runtime_error(std::string("Unexpected ID or amount in ") + keys);
        if (mode == Pairing::Upgrade && result.count(ids[i]))
            throw std::runtime_error(std::string("Duplicate upgrade ID in ") + keys);
        result[ids[i]] += nums[i];
    }
    if (mode == Pairing::Sparse)
        for (const auto id : allowed) result.try_emplace(id, 0);
    return result;
}

Amounts attributes(const Row& row, const char* keys, const char* values) {
    return paired(row, keys, values, {attack, defense, hp});
}

struct Breach {
    Count id, devices, stones;
};

std::map<Count, Breach> breaches(const fs::path& details) {
    std::map<Count, Breach> gates;
    const auto rows = indexed(details / "item_equip_breach.csv", "id");
    Count previous = 0;
    for (const auto& [id, row] : rows) {
        const auto limit = integer(row.at("breach"));
        if (id != static_cast<Count>(gates.size()) + 1 || limit <= previous || limit >= equipCap)
            throw std::runtime_error("Invalid equipment breach sequence");
        const auto cost = paired(row, "material", "material_num", {device, stone});
        // 到达上限时不扣，第一次越过该上限才计入本级。
        gates.emplace(limit + 1, Breach{id, cost.at(device), cost.at(stone)});
        previous = limit;
    }
    if (previous != 380) throw std::runtime_error("Unexpected final equipment breach limit");
    return gates;
}

struct Grade {
    std::string installed;
    Count pieces = 0, basePieces = 0;
    Amounts materials, extra;
};

// 此阶尚未安装新材料；跨阶时取上一阶的材料、这一阶的额外值。
std::vector<Grade> grades(const fs::path& details) {
    const auto levels = indexed(details / "item_artifact_progress.csv", "progress_level");
    const auto materials = indexed(details / "item_progress_material.csv", "id");
    std::map<Count, Amounts> recipes;
    for (const auto& [id, material] : materials)
        recipes[id] = paired(material, "update_cost_material", "update_cost_material_num", {});

    std::vector<Grade> result;
    for (const auto& [grade, row] : levels) {
        if (grade != static_cast<Count>(result.size()))
            throw std::runtime_error("Missing artifact grade");
        Grade current;
        current.extra = attributes(row, "progress_extra_attributes_type", "progress_extra_attributes_value");
        if (grade > 0) {
            const auto& last = result.back();
            current.pieces = last.pieces;
            current.basePieces = last.basePieces;
            current.materials = last.materials;
            for (const auto& [key, value] : last.extra) current.extra.at(key) += value;
            const auto ids = intList(levels.at(grade - 1).at("progress_material"));
            if (ids.empty()) throw std::runtime_error("Missing artifact grade materials");
            for (const auto id : ids) {
                if (!current.installed.empty()) current.installed += '|';
                current.installed += to_string(id);
                ++current.pieces;
                const auto stats = attributes(materials.at(id), "attr_promote_type", "attr_promote_value");
                for (const auto& [key, value] : stats) current.materials[key] += value;
                const auto& recipe = recipes.at(id);
                if (recipe.empty()) ++current.basePieces;
                for (const auto& [key, amount] : recipe) {
                    if (!recipes.at(key).empty()) throw std::runtime_error("Unexpected nested artifact recipe");
                    current.basePieces += amount;
                }
            }
        } else {
            current.materials = {{attack, 0}, {defense, 0}, {hp, 0}};
        }
        result.push_back(std::move(current));
    }
    return result;
}

struct Gain {
    Count attack, defense, hp, gold;
};

void yield(Row& row, const std::string& name, Count Gain::*stat, const Gain& now, const Gain& prev) {
    row["新增" + name] = to_string(now.*stat);
    if (!now.gold) return;
    std::ostringstream text;
    text << std::fixed << std::setprecision(6) << 10000.0 * (now.*stat) / now.gold;
    row["每万金币新增" + name] = text.str();
    if (!prev.gold) return;
    // 比较未舍入的相邻两步，分母是各自这一步的金币，而不是累计支出。
    const auto delta = (now.*stat) * prev.gold - (prev.*stat) * now.gold;
    row[name + "单位收益变化"] = delta < 0 ? "递减" : delta > 0 ? "上升" : "持平";
}
} // namespace

std::vector<Upgrade> upgrades(const fs::path& root) {
    const auto details = root / fs::u8path("00数据/明细");
    std::map<std::pair<Count, Count>, Upgrade> equipment;
    for (const auto& row : readCsv(details / "item_equip_intensify.csv")) {
        const auto part = integer(row.at("part"));
        const auto range = intList(row.at("intensify_level"));
        if (part < 1 || part > parts || range.size() != 2 || range[0] != range[1] ||
            range[0] < 0 || range[0] >= equipCap || integer(row.at("success_rate")) != 100 ||
            integer(row.at("add_rate")) != 0)
            throw std::runtime_error("Unexpected equipment level range or success rule");
        const auto target = range[0] + 1;
        const auto a = paired(row, "intensify_attribute_type", "intensify_attribute_value",
                              {attack, defense, hp}, Pairing::Upgrade);
        if (a.size() != 2 || !a.count(hp))
            throw std::runtime_error("Equipment upgrade requires HP and exactly one of attack or defense");
        const bool offensive = a.count(attack) != 0;
        const auto factor = offensive ? attackFactor : defenseFactor;
        const auto c = paired(row, "item_id", "item_num", {gold, factor}, Pairing::Upgrade);
        if (!c.count(gold) || !c.count(factor))
            throw std::runtime_error("Equipment upgrade requires gold and the matching factor");
        const Upgrade step{part, target, offensive ? a.at(attack) : 0, offensive ? 0 : a.at(defense),
                           a.at(hp), c.at(gold), offensive ? c.at(factor) : 0, offensive ? 0 : c.at(factor), 0};
        if (!equipment.emplace(std::make_pair(part, target), step).second)
            throw std::runtime_error("Duplicate equipment part and level");
    }
    std::vector<Upgrade> result;
    result.reserve(parts * (equipCap + 1) + slotCap);
    for (Count part = 1; part <= parts; ++part) {
        result.push_back({part, 0, 0, 0, 0, 0, 0, 0, 0});
        for (Count level = 1; level <= equipCap; ++level)
            result.push_back(equipment.at({part, level}));
    }

    // 武装与装备不同：属性在目标行，价格和阶门槛在出发行。初始槽已有 1 级属性。
    const auto slot = indexed(details / "item_artifact_level.csv", "level");
    if (slot.size() != slotCap) throw std::runtime_error("Unexpected artifact level count");
    for (Count level = 1; level <= slotCap; ++level) {
        const auto a = paired(slot.at(level), "attribute_type", "attribute_num",
                              {attack, defense, hp}, Pairing::Upgrade);
        if (a.size() != 3) throw std::runtime_error("Artifact level requires attack, defense and HP");
        Upgrade step{0, level, a.at(attack), a.at(defense), a.at(hp), 0, 0, 0, 0};
        if (level > 1) {
            const auto& from = slot.at(level - 1);
            const auto cost = paired(from, "cost_item_base", "cost_num_base", {gold}, Pairing::Upgrade);
            step.gold = cost.at(gold);
            step.grade = integer(from.at("step_level"));
            if (step.grade < result.back().grade || step.grade > result.back().grade + 1)
                throw std::runtime_error("Unexpected artifact grade transition");
        }
        result.push_back(step);
    }
    return result;
}

Dataset investment(const fs::path& root) {
    const auto details = root / fs::u8path("00数据/明细");
    const auto gates = breaches(details);
    const auto progress = grades(details);
    const auto steps = upgrades(root);
    if (steps.back().grade + 1 != static_cast<Count>(progress.size()))
        throw std::runtime_error("Artifact level and progress tables disagree");
    Dataset data{{"系统", "部位", "目标级", "本级金币", "累计金币",
                  "本级攻击因子", "累计攻击因子", "本级防御因子", "累计防御因子",
                  "突破ID", "本级突破装置", "累计突破装置", "本级强化突破石", "累计强化突破石",
                  "所需武装阶", "本级进阶材料ID", "本级安装件数", "历阶安装件数", "本级折基础件数", "历阶全折基础材料件数",
                  "历阶材料攻", "历阶材料防", "历阶材料血", "至本阶额外攻", "至本阶额外防", "至本阶额外血",
                  "目标攻击", "目标防御", "目标生命", "新增攻击", "新增防御", "新增生命",
                  "每万金币新增攻击", "每万金币新增防御", "每万金币新增生命",
                  "攻击单位收益变化", "防御单位收益变化", "生命单位收益变化", "边界"}, {}};
    Row blank;
    for (const auto& key : data.columns) blank.emplace(key, "");

    // 同步只相加八件的绝对值与当步费用，不混入角色另行下发的全身档位。
    std::array<Upgrade, equipCap + 1> totals{};
    for (const auto& u : steps) {
        if (!u.part) continue;
        auto& total = totals.at(u.level);
        total.level = u.level;
        total.attack += u.attack;
        total.defense += u.defense;
        total.hp += u.hp;
        total.gold += u.gold;
        total.attackFactor += u.attackFactor;
        total.defenseFactor += u.defenseFactor;
    }

    const auto append = [&](auto first, auto last, const std::string& system, Count copies) {
        const bool slot = copies == 0;
        Count spent = 0, atkFactors = 0, defFactors = 0, devices = 0, stones = 0;
        Upgrade previous = *first;
        Gain prevGain{};
        for (auto it = first; it != last; ++it) {
            const auto& u = *it;
            auto& row = data.rows.emplace_back(blank);
            row["系统"] = system;
            row["部位"] = copies == parts ? "合计" : to_string(u.part);
            row["目标级"] = to_string(u.level);
            row["本级金币"] = to_string(u.gold);
            spent += u.gold;
            row["累计金币"] = to_string(spent);
            row["目标攻击"] = to_string(u.attack);
            row["目标防御"] = to_string(u.defense);
            row["目标生命"] = to_string(u.hp);
            const Gain gain{u.attack - previous.attack, u.defense - previous.defense, u.hp - previous.hp, u.gold};
            yield(row, "攻击", &Gain::attack, gain, prevGain);
            yield(row, "防御", &Gain::defense, gain, prevGain);
            yield(row, "生命", &Gain::hp, gain, prevGain);
            if (slot) {
                const auto& g = progress.at(u.grade);
                const auto& before = progress.at(previous.grade);
                row["所需武装阶"] = to_string(u.grade);
                if (u.grade != previous.grade) row["本级进阶材料ID"] = g.installed;
                row["本级安装件数"] = to_string(g.pieces - before.pieces);
                row["历阶安装件数"] = to_string(g.pieces);
                row["本级折基础件数"] = to_string(g.basePieces - before.basePieces);
                row["历阶全折基础材料件数"] = to_string(g.basePieces);
                row["历阶材料攻"] = to_string(g.materials.at(attack));
                row["历阶材料防"] = to_string(g.materials.at(defense));
                row["历阶材料血"] = to_string(g.materials.at(hp));
                row["至本阶额外攻"] = to_string(g.extra.at(attack));
                row["至本阶额外防"] = to_string(g.extra.at(defense));
                row["至本阶额外血"] = to_string(g.extra.at(hp));
                row["边界"] = it == first ? "初始槽基线" : "单槽最低阶，当前阶空装";
            } else {
                atkFactors += u.attackFactor;
                defFactors += u.defenseFactor;
                row["本级攻击因子"] = to_string(u.attackFactor);
                row["累计攻击因子"] = to_string(atkFactors);
                row["本级防御因子"] = to_string(u.defenseFactor);
                row["累计防御因子"] = to_string(defFactors);
                const auto gate = gates.find(u.level);
                Breach cost{};
                if (gate != gates.end()) {
                    cost = gate->second;
                    row["突破ID"] = to_string(cost.id);
                }
                devices += copies * cost.devices;
                stones += copies * cost.stones;
                row["本级突破装置"] = to_string(copies * cost.devices);
                row["累计突破装置"] = to_string(devices);
                row["本级强化突破石"] = to_string(copies * cost.stones);
                row["累计强化突破石"] = to_string(stones);
                row["边界"] = it == first ? "未强化基线" : "逐级成功";
                if (u.level + 1 == gates.rbegin()->first) row["边界"] = "当前突破界面上限";
                if (u.level >= gates.rbegin()->first) row["边界"] = "假设末档可突破，未证实可达";
            }
            previous = u;
            prevGain = gain;
        }
    };
    auto first = steps.begin();
    for (Count part = 1; part <= parts; ++part) {
        const auto last = first + equipCap + 1;
        append(first, last, "装备强化", 1);
        first = last;
    }
    append(totals.begin(), totals.end(), "八件同步", parts);
    append(first, steps.end(), "武装升级", 0);
    return data;
}
} // namespace hy
