#include "profession.hpp"

#include <algorithm>
#include <limits>
#include <set>
#include <stdexcept>
#include <tuple>
#include <utility>

namespace hy {
namespace {
using Int = long long;
using Index = std::map<Int, Row>;
using Ids = std::set<Int>;
using std::to_string;

struct Branch {
    Int job;
    const char* name;
    Int display;
};

struct Base {
    Int job;
    const char* name;
    Int fair;
    Branch branches[2];
};

// 01 §6：创角、觉醒与展示使用不同的键；有公平模板不代表可创角。
constexpr Base bases[] = {
    {1, "神月", 10001, {{11, "苍炎骑士", 111}, {12, "次元领主", 112}}},
    {2, "LING", 20001, {{21, "逐影之心", 221}, {22, "神兵之眼", 222}}},
    {4, "莉莉姆", 40001, {{41, "虚空魔女", 441}, {42, "雷光神使", 442}}},
};

void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error("Profession roster: " + message);
}

Int get(const Row& row, const char* field) {
    return integer(row.at(field));
}

Int sum(Int left, Int right) {
    require(left >= 0 && right >= 0 && left <= std::numeric_limits<Int>::max() - right,
            "invalid point total");
    return left + right;
}

Index load(const fs::path& dir, const std::string& name, const char* id = "id") {
    Index result;
    for (auto& row : readCsv(dir / (name + ".csv"))) {
        const auto key = get(row, "原行键");
        require(get(row, id) == key && result.emplace(key, std::move(row)).second,
                name + ": inconsistent or duplicate key " + to_string(key));
    }
    require(!result.empty(), name + ": no records");
    return result;
}

const Row& lookup(const Index& rows, Int key, const char* name) {
    const auto it = rows.find(key);
    require(it != rows.end(), std::string(name) + ": missing key " + to_string(key));
    return it->second;
}

Index equipment(const fs::path& dir, Int job) {
    auto result = load(dir, "item_equip_role_type" + to_string(job));
    for (auto& [key, row] : result) {
        for (const auto* field : {"goods_id", "name_id", "spine_id"})
            require(row.erase(field) == 1, std::string("missing equipment field: ") + field);
    }
    return result;
}

using Rules = std::map<Int, std::vector<std::pair<Int, double>>>;

std::map<Int, Rules> conversions(const fs::path& dir) {
    std::map<Int, Rules> result;
    for (const auto& [key, row] : load(dir, "attribute_change")) {
        const auto primary = get(row, "primary_attributes");
        const auto& coeff = row.at("coefficient");
        const auto targets = intList(row.at("result_attributes"));
        require(primary > 0 && !targets.empty() && Ids(targets.begin(), targets.end()).size() == targets.size() &&
                coeff.size() >= 3 && coeff.front() == '[' && coeff.back() == ']',
                "invalid conversion " + to_string(key));
        auto& rule = result[get(row, "occupation")][primary];
        require(rule.empty(), "duplicate conversion " + to_string(key));
        std::size_t start = 1;
        for (Int target : targets) {
            const auto end = coeff.find_first_of(",]", start);
            require(target > 0 && end != std::string::npos, "invalid conversion target " + to_string(key));
            rule.emplace_back(target, number(coeff.substr(start, end - start)));
            start = end + 1;
        }
        require(start == coeff.size(), "unpaired conversion " + to_string(key));
    }
    return result;
}

// 按键计差异：同一行多个字段变化只计一次，单边缺键也不能被交集掩盖。
struct Comparison {
    std::size_t common = 0, differences = 0;
};

template<class T>
Comparison compare(const std::map<Int, T>& reference, const std::map<Int, T>& current) {
    Comparison result;
    for (const auto& [key, row] : reference) {
        const auto it = current.find(key);
        if (it == current.end()) continue;
        ++result.common;
        result.differences += it->second != row;
    }
    result.differences += reference.size() + current.size() - 2 * result.common;
    return result;
}

struct Gate {
    Int level, sp;
    std::vector<Int> initial, reset;
};

Gate transferGate(const fs::path& dir, const Index& levels) {
    const auto world = load(dir, "world_config");
    const auto materials = load(dir, "item_material");
    const auto value = [&](Int key) { return intList(lookup(world, key, "world_config").at("value")); };
    const auto gate = value(184);
    require(gate.size() == 1 && gate[0] > 0 && levels.count(gate[0]), "invalid transfer level");
    Gate result{gate[0], 0, value(185), value(186)};
    for (const auto* cost : {&result.initial, &result.reset})
        require(cost->size() == 2 && cost->at(0) > 0 && materials.count(cost->at(0)) && cost->at(1) > 0,
                "invalid transfer material or quantity");
    for (Int level = 1; level <= result.level; ++level)
        result.sp = sum(result.sp, get(lookup(levels, level, "other_exp"), "skill_sp"));
    return result;
}

struct Tree {
    Ids leaves;
    std::size_t previews = 0;
};

struct Skills {
    Index trees, leaves, attacks, chips;
    const Index& levels;
    Ids roots, previews;
    // 一个原叶在同一职业下也可能有多个样式，必须把目标叶纳入匹配键。
    std::map<std::tuple<Int, Int, Int>, Int> styles;
};

const Row& checkedLeaf(const Skills& skills, Int id) {
    const auto& row = lookup(skills.leaves, id, "skill_leaf");
    const auto skill = get(row, "skill_id");
    require(id > 0 && skill > 0 && number(row.at("skill_damage_factor")) >= 0,
            "invalid skill or panel for leaf " + to_string(id));
    const auto& attack = lookup(skills.attacks, skill, "skill_attack");
    require(get(attack, "cd") >= 0 && get(attack, "mp") >= 0, "invalid skill costs " + to_string(skill));
    return row;
}

Row rootRow(Int base, Int job, const char* name, Int tree, const Row& original, const Row& leaf,
            const std::string& standard, const Row* chip) {
    return {{"来源", chip ? "替换" : "挂树"}, {"基础职业", to_string(base)}, {"职业", to_string(job)},
            {"职业名称", name}, {"树", to_string(tree)}, {"原叶", original.at("id")}, {"叶", leaf.at("id")},
            {"技能", leaf.at("skill_id")}, {"解锁等级", original.at("unlock_role_level")},
            {"芯片", chip ? chip->at("id") : ""}, {"芯片等级", chip ? chip->at("lv_limit") : ""},
            {"SP", chip ? chip->at("sp") : ""}, {"面板", leaf.at("skill_damage_factor")}, {"标准量", standard}};
}

Tree readTree(Skills& skills, Dataset& roots, const Base& base, Int job, const char* name,
              const std::string& standard) {
    const auto& row = lookup(skills.trees, job, "skill_tree");
    const bool basic = job == base.job;
    require(get(row, "profession_type") == job && get(row, "tree_type") == (basic ? 1 : 2),
            "unexpected tree owner or type " + to_string(job));
    Tree tree;
    for (const auto* field : {"leaf_ids", "leaf_rub_id", "leaf_buff_id"}) {
        for (Int id : intList(row.at(field))) {
            if (id == 0 && std::string(field) != "leaf_ids") continue;
            require(id > 0 && skills.roots.insert(id).second, "invalid or duplicate tree leaf " + to_string(id));
            tree.leaves.insert(id);
        }
    }
    require(tree.leaves.size() == (basic ? 12u : 6u), "unexpected tree size " + to_string(job));
    for (Int id : tree.leaves) {
        const auto& leaf = checkedLeaf(skills, id);
        const auto unlock = get(leaf, "unlock_role_level");
        require((unlock == 0 || skills.levels.count(unlock)) && unlock >= 0 &&
                get(leaf, "upgrade_level_limit") == 1 && get(leaf, "overflow_level_limit") == 0,
                "invalid tree leaf levels " + to_string(id));
        const auto required = intList(leaf.at("unlock_leaf_ids"));
        const auto ranks = intList(leaf.at("unlock_leaf_levels"));
        require(!required.empty() && required.size() == ranks.size(), "unpaired unlocks " + to_string(id));
        for (std::size_t i = 0; i < required.size(); ++i)
            require((required.size() == 1 && required[i] == -1 && ranks[i] == -1) ||
                    (tree.leaves.count(required[i]) && required[i] != id && ranks[i] == 1),
                    "invalid prerequisite for leaf " + to_string(id));
        roots.rows.push_back(rootRow(base.job, job, name, job, leaf, leaf, standard, nullptr));

        // 只走正向预览，反向归属但未列入预览的芯片不计数、不用于替换。
        const auto ids = intList(leaf.at("chip_ids"));
        for (Int key : ids) {
            if (key == -1 && ids.size() == 1) continue;
            const auto& chip = lookup(skills.chips, key, "skill_chip");
            const auto owner = get(chip, "belong_profession"), level = get(chip, "lv_limit");
            const bool belongs = basic ? owner == base.branches[0].job || owner == base.branches[1].job
                                       : owner == job;
            require(key > 0 && skills.previews.insert(key).second && get(chip, "belong_tree_id") == job &&
                    get(chip, "belong_leaf_id") == id && (owner == 0 || belongs),
                    "duplicate or misowned preview chip " + to_string(key));
            const auto automatic = get(chip, "automatic_learn");
            require(level > 0 && skills.levels.count(level) && get(chip, "sp") >= 0 &&
                    (automatic == 0 || automatic == 1), "invalid preview chip requirements " + to_string(key));
            ++tree.previews;
            if (get(chip, "chip_type") != 1) continue;
            const auto target = get(chip, "relate_id");
            checkedLeaf(skills, target);
            require(skills.styles.emplace(std::make_tuple(owner, id, target), key).second,
                    "duplicate preview style " + to_string(key));
        }
    }
    return tree;
}

std::vector<Int> displayLeaves(const Skills& skills, const Row& row, const char* field) {
    auto ids = intList(row.at(field));
    require(!ids.empty() && Ids(ids.begin(), ids.end()).size() == ids.size(),
            std::string("empty or duplicate leaves: ") + field + " at " + row.at("id"));
    for (Int id : ids) checkedLeaf(skills, id);
    return ids;
}

std::string join(const std::vector<Int>& ids) {
    std::string text;
    for (Int id : ids) {
        if (!text.empty()) text += '|';
        text += to_string(id);
    }
    return text;
}

void replacements(ProfessionRoster& out, Skills& skills, Row& career, const Branch& branch,
                  const Tree& basic, const Row& display, Int gate) {
    const auto before = displayLeaves(skills, display, "skill_leaf_id_before");
    const auto after = displayLeaves(skills, display, "skill_leaf_id_after");
    const auto added = displayLeaves(skills, display, "skill_leaf_id_new");
    const auto shown = displayLeaves(skills, display, "skill_leaf_id_show");
    require(before.size() == after.size() && added.size() == 7 && shown.size() == 4,
            "invalid display arrays " + to_string(branch.display));
    Int sp = 0, eligible = 0, cd = 0, mp = 0, either = 0;
    for (std::size_t i = 0; i < before.size(); ++i) {
        const auto oldId = before[i], newId = after[i];
        const auto match = skills.styles.find({branch.job, oldId, newId});
        require(basic.leaves.count(oldId) && match != skills.styles.end() && skills.roots.insert(newId).second,
                "missing, misowned or duplicate replacement " + to_string(oldId) + " -> " + to_string(newId));
        const auto& chip = skills.chips.at(match->second);
        const auto& original = skills.leaves.at(oldId);
        const auto& replacement = skills.leaves.at(newId);
        const auto& from = skills.attacks.at(get(original, "skill_id"));
        const auto& to = skills.attacks.at(get(replacement, "skill_id"));
        const bool cdUp = get(to, "cd") > get(from, "cd"), mpUp = get(to, "mp") > get(from, "mp");
        cd += cdUp;
        mp += mpUp;
        either += cdUp || mpUp;
        eligible += get(chip, "lv_limit") <= gate;
        sp = sum(sp, get(chip, "sp"));
        const auto tree = get(chip, "belong_tree_id");
        out.roots.rows.push_back(rootRow(tree, branch.job, branch.name, tree, original, replacement,
                                         career.at("标准量"), &chip));
        out.changes.rows.push_back({
            {"基础职业", career.at("基础职业")}, {"转职", to_string(branch.job)}, {"转职名称", branch.name},
            {"展示键", to_string(branch.display)}, {"序号", to_string(i + 1)}, {"原叶", to_string(oldId)},
            {"替换叶", to_string(newId)}, {"芯片", chip.at("id")}, {"芯片等级", chip.at("lv_limit")},
            {"SP", chip.at("sp")}, {"自动学习", chip.at("automatic_learn")}, {"原技能", from.at("id")},
            {"替换技能", to.at("id")}, {"原面板", original.at("skill_damage_factor")},
            {"替换面板", replacement.at("skill_damage_factor")}, {"原CD毫秒", from.at("cd")},
            {"替换CD毫秒", to.at("cd")}, {"原MP", from.at("mp")}, {"替换MP", to.at("mp")}});
    }
    career.insert({{"替换对数", to_string(before.size())}, {"到转职级满足芯片等级", to_string(eligible)},
                   {"展示替换SP", to_string(sp)}, {"CD增加", to_string(cd)}, {"MP增加", to_string(mp)},
                   {"任一增加", to_string(either)}, {"新增叶", join(added)}, {"展示叶", join(shown)}});
}
} // namespace

ProfessionRoster professionRoster(const fs::path& root) {
    ProfessionRoster out;
    out.careers.columns = {"基础职业", "基础名称", "转职", "转职名称", "展示键", "公平键", "HP", "ATK", "DEF",
                           "标准量", "转换条数", "转换差异", "同键装备数", "装备差异", "转职等级", "初转物品",
                           "初转数量", "换职物品", "换职数量", "基础叶数", "分支叶数", "分支预览芯片数",
                           "替换对数", "到转职级满足芯片等级", "展示替换SP", "到转职级累计SP", "CD增加",
                           "MP增加", "任一增加", "新增叶", "展示叶"};
    out.changes.columns = {"基础职业", "转职", "转职名称", "展示键", "序号", "原叶", "替换叶", "芯片", "芯片等级",
                           "SP", "自动学习", "原技能", "替换技能", "原面板", "替换面板", "原CD毫秒", "替换CD毫秒",
                           "原MP", "替换MP"};
    out.roots.columns = {"来源", "基础职业", "职业", "职业名称", "树", "原叶", "叶", "技能", "解锁等级", "芯片",
                         "芯片等级", "SP", "面板", "标准量"};
    const auto dir = root / fs::u8path("00数据/明细");
    const auto levels = load(dir, "other_exp", "level");
    const auto gate = transferGate(dir, levels);
    const auto attributes = load(dir, "entity_attribute");
    const auto hurt = get(lookup(load(dir, "skill_hurt"), 30, "skill_hurt"), "hurt");
    const auto rules = conversions(dir);
    const auto baseline = equipment(dir, 1);
    const auto displays = load(dir, "other_transfer_data");
    Ids occupations;
    for (const auto& [key, row] : load(dir, "other_awake_road"))
        require(occupations.insert(get(row, "occupation")).second, "duplicate occupation " + to_string(key));
    Skills skills{load(dir, "skill_tree"), load(dir, "skill_leaf"), load(dir, "skill_attack"),
                  load(dir, "skill_chip"), levels, {}, {}, {}};
    require(skills.trees.size() == 9 && occupations.size() == 6 && displays.size() == 6,
            "unexpected profession coverage");
    for (const auto& base : bases) {
        const auto& fair = lookup(attributes, base.fair, "entity_attribute");
        require(get(fair, "hp") > 0 && get(fair, "atk") > 0 && get(fair, "def") >= 0, "invalid fair attributes");
        const auto standard = to_string(sum(get(fair, "atk"), hurt));
        const auto equip = base.job == 1 ? compare(baseline, baseline) : compare(baseline, equipment(dir, base.job));
        const auto conversion = compare(rules.at(1), rules.at(base.job));
        const auto basic = readTree(skills, out.roots, base, base.job, base.name, standard);
        for (const auto& branch : base.branches) {
            require(occupations.count(branch.job), "missing awakening occupation " + to_string(branch.job));
            const auto& display = lookup(displays, branch.display, "other_transfer_data");
            const auto tree = readTree(skills, out.roots, base, branch.job, branch.name, standard);
            Row career{{"基础职业", to_string(base.job)}, {"基础名称", base.name}, {"转职", to_string(branch.job)},
                       {"转职名称", branch.name}, {"展示键", to_string(branch.display)}, {"公平键", to_string(base.fair)},
                       {"HP", fair.at("hp")}, {"ATK", fair.at("atk")}, {"DEF", fair.at("def")}, {"标准量", standard},
                       {"转换条数", to_string(rules.at(base.job).size())}, {"转换差异", to_string(conversion.differences)},
                       {"同键装备数", to_string(equip.common)}, {"装备差异", to_string(equip.differences)},
                       {"转职等级", to_string(gate.level)}, {"初转物品", to_string(gate.initial[0])},
                       {"初转数量", to_string(gate.initial[1])}, {"换职物品", to_string(gate.reset[0])},
                       {"换职数量", to_string(gate.reset[1])}, {"基础叶数", to_string(basic.leaves.size())},
                       {"分支叶数", to_string(tree.leaves.size())}, {"分支预览芯片数", to_string(tree.previews)},
                       {"到转职级累计SP", to_string(gate.sp)}};
            replacements(out, skills, career, branch, basic, display, gate.level);
            out.careers.rows.push_back(std::move(career));
        }
    }
    require(out.changes.rows.size() == 25 && skills.roots.size() == 97, "unexpected replacement coverage");
    std::sort(out.roots.rows.begin(), out.roots.rows.end(), [](const Row& a, const Row& b) {
        const auto order = [](const Row& row) {
            return std::make_tuple(row.at("来源") == "替换", get(row, "职业"), get(row, "叶"));
        };
        return order(a) < order(b);
    });
    return out;
}
} // namespace hy
