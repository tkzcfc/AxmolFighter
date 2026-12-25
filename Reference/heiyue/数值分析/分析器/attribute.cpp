#include "models.hpp"

#include <array>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Int = long long;
using Triple = std::array<Int, 3>; // 攻、防、血
using Values = std::map<Int, Int>;
using std::to_string;

void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error("Attribute: " + message);
}

Int get(const Row& row, const char* name) {
    return integer(row.at(name));
}

Table detail(const fs::path& root, const std::string& name) {
    return readCsv(root / fs::u8path("00数据/明细") / (name + ".csv"));
}

Values attributes(const Row& row, const char* ids, const char* values) {
    const auto keys = intList(row.at(ids));
    const auto amounts = intList(row.at(values));
    require(!keys.empty() && keys.size() == amounts.size(), "unpaired attributes: " + row.at("原行键"));
    Values result;
    for (std::size_t i = 0; i < keys.size(); ++i)
        require(result.emplace(keys[i], amounts[i]).second, "duplicate attribute ID: " + row.at("原行键"));
    return result;
}

Triple points(const Values& v) {
    return {v.at(6), v.at(7), v.at(5)};
}

// 三个数列互斥：未提供的维度保留空单元格，只有点数做局部权重对照。
Row& entry(Dataset& data, const std::string& source, const std::string& object, Int tier,
           const std::string& note, const std::string& keys) {
    auto& row = data.rows.emplace_back();
    for (const auto& column : data.columns) row.emplace(column, "");
    row.at("来源") = source;
    row.at("对象") = object;
    row.at("档位") = to_string(tier);
    row.at("口径") = note;
    row.at("原键") = keys;
    return row;
}

void flat(Row& row, Triple value) {
    const auto [attack, defense, hp] = value;
    require(attack >= 0 && defense >= 0 && hp >= 0, "negative points");
    row.at("攻击") = to_string(attack);
    row.at("防御") = to_string(defense);
    row.at("生命") = to_string(hp);
    // 01 §2：仅比较 world_config[37] 中 6、7、5 的权重，不替换推荐表的原值。
    row.at("局部权重值") = to_string(attack + defense + hp / 10);
}

void rates(Row& row, Triple value) {
    row.at("攻击万分比") = to_string(value[0]);
    row.at("防御万分比") = to_string(value[1]);
    row.at("生命万分比") = to_string(value[2]);
}

void references(Dataset& data, const fs::path& root) {
    std::map<Int, Triple> templates;
    for (const auto& r : detail(root, "entity_attribute"))
        require(templates.emplace(get(r, "原行键"), Triple{get(r, "atk"), get(r, "def"), get(r, "hp")}).second,
                "duplicate entity attribute key");
    for (Int job = 1; job <= 4; ++job) {
        const Int key = 10000 * job + 1; // 01 §2.1：公平覆盖实际取键，不按角色等级推导。
        flat(entry(data, "公平模板", "基础职业" + to_string(job), key,
                   "公平覆盖键；非普通英雄初值或每级增量", to_string(key)), templates.at(key));
    }
    std::set<Int> seen;
    for (const auto& r : detail(root, "entity_fight_value")) {
        const auto key = get(r, "原行键");
        require(key >= 0 && key <= 200 && seen.insert(key).second, "invalid recommendation key");
        auto& row = entry(data, "推荐标准", "推荐战力键", key, "独立参照；非到级发放或玩家实值", to_string(key));
        flat(row, {get(r, "atk"), get(r, "def"), get(r, "hp")});
        row.at("标准战力") = to_string(get(r, "fight_value"));
    }
    require(seen.size() == 201, "incomplete recommendation keys");
}

void upgradeLevels(Dataset& data, const fs::path& root) {
    std::map<std::pair<Int, Int>, Triple> targets;
    for (const auto& u : upgrades(root)) {
        const bool valid = u.part == 0 ? u.level >= 1 && u.level <= 280
                                       : u.part >= 1 && u.part <= 8 && u.level >= 0 && u.level <= 400;
        require(valid && targets.emplace(std::make_pair(u.part, u.level), Triple{u.attack, u.defense, u.hp}).second,
                "invalid or duplicate upgrade target");
    }
    require(targets.size() == 8 * 401 + 280, "incomplete upgrade targets");
    for (Int level = 1; level <= 400; ++level) {
        Triple total{};
        for (Int part = 1; part <= 8; ++part) {
            const auto& value = targets.at({part, level});
            for (std::size_t i = 0; i < total.size(); ++i) total[i] += value[i];
        }
        flat(entry(data, "装备强化", "八部位同级", level,
                   level > 380 ? "八件目标值；超过当前突破界面上限，仅表值" : "八件目标值；不含装备基础及全身强化",
                   ""), total);
    }
    for (Int level = 1; level <= 280; ++level)
        flat(entry(data, "武装升级", "单槽", level, "目标等级绝对值；不含进阶", to_string(level)),
             targets.at({0, level}));
}

void bodyLevels(Dataset& data, const fs::path& root) {
    std::map<Int, std::map<Int, Triple>> levels;
    std::map<Int, std::string> keys;
    for (const auto& r : detail(root, "item_equip_intensify_body")) {
        const Int level = get(r, "level"), job = get(r, "occupation");
        require(job >= 1 && job <= 4 && level >= 0 && level <= 400 && level % 10 == 0,
                "unknown body enhancement tier");
        const auto value = points(attributes(r, "attribute_type", "value"));
        auto& jobs = levels[level];
        require(jobs.empty() || jobs.begin()->second == value, "body enhancement varies by occupation");
        require(jobs.emplace(job, value).second, "duplicate body enhancement tier");
        auto& ids = keys[level];
        if (!ids.empty()) ids += '|';
        ids += r.at("原行键");
    }
    require(levels.size() == 41, "incomplete body enhancement levels");
    for (const auto& [level, jobs] : levels) {
        require(jobs.size() == 4, "incomplete body enhancement occupations");
        flat(entry(data, "全身强化", "职业1至4同值", level, "按角色下发等级取整档；不由八件推定", keys.at(level)),
             jobs.begin()->second);
    }
}

void artifactGrades(Dataset& data, const fs::path& root) {
    std::set<Int> grades;
    for (const auto& r : readCsv(root / fs::u8path("07技能神器/武装槽跨阶累计.csv"))) {
        const Int grade = get(r, "已达阶");
        require(grade >= 0 && grade <= 27 && grades.insert(grade).second, "invalid artifact grade");
        flat(entry(data, "武装进阶", "单槽", grade, "本阶空装；历阶材料＋至本阶额外，不含升级", r.at("进阶表键")),
             {get(r, "历阶材料攻") + get(r, "至本阶额外攻"), get(r, "历阶材料防") + get(r, "至本阶额外防"),
              get(r, "历阶材料血") + get(r, "至本阶额外血")});
    }
    require(grades.size() == 28, "incomplete artifact grades");
}

struct EquipmentSet {
    std::map<Int, std::string> parts;
    Values base, percent;
};

void equipment(Dataset& data, const fs::path& root) {
    for (Int job = 1; job <= 4; ++job) {
        std::map<std::pair<Int, Int>, EquipmentSet> sets;
        for (const auto& r : detail(root, "item_equip_role_type" + to_string(job))) {
            auto& group = sets[{get(r, "quality"), get(r, "level")}];
            const Int pos = get(r, "position");
            require(pos >= 1 && pos <= 8 && group.parts.emplace(pos, r.at("原行键")).second,
                    "invalid equipment position");
            const auto base = attributes(r, "attribute_type", "attribute_value");
            require(base.size() == 2 && base.count(5) && (base.count(6) || base.count(7)), "invalid equipment base");
            for (const auto& [id, value] : base) group.base[id] += value;
            const Int special = get(r, "special_attribute_id"), pct = get(r, "special_attribute_num");
            if (special != 0) group.percent[special] += pct;
            else require(pct == 0, "missing special attribute ID");
        }
        require(sets.size() == 31, "incomplete equipment tiers");
        for (const auto& [tier, group] : sets) {
            require(group.parts.size() == 8, "incomplete equipment set");
            const auto [quality, level] = tier;
            const auto object = "职业" + to_string(job) + "品质" + to_string(quality) + "八件";
            std::string keys;
            for (Int pos = 1; pos <= 8; ++pos) keys += (pos == 1 ? "" : "|") + group.parts.at(pos);
            flat(entry(data, "装备基础", object, level, "假设每条100%、非闪光；不含强化及百分比", keys),
                 points(group.base));
            const auto& pct = group.percent;
            if (!pct.empty())
                rates(entry(data, "装备固定属性", object, level, "百分数同键小计转万分比；乘区未知", keys),
                      {pct.at(1) * 100, pct.at(2) * 100, pct.at(3) * 100});
        }
    }
    for (const auto& r : detail(root, "other_powers_core"))
        flat(entry(data, "异核", "核心等级", get(r, "level"), "按下发核心等级取整档；不从九槽推算", r.at("原行键")),
             points(attributes(r, "attribute_id", "attribute_num")));
}

void companions(Dataset& data, const fs::path& root) {
    const auto partnerRates = [](const Row& r) {
        require(intList(r.at("attribute_type")) == std::vector<Int>{3, 3, 3}, "unexpected partner units");
        return points(attributes(r, "attribute_id", "attribute_value"));
    };
    for (const auto& r : detail(root, "other_partner_exp"))
        rates(entry(data, "伙伴等级", "伙伴" + r.at("partner_id"), get(r, "level"),
                    "伙伴详情等级项；万分比，不含星级", r.at("原行键")), partnerRates(r));
    for (const auto& r : detail(root, "item_partner_star"))
        rates(entry(data, "伙伴升星", "初始资质" + r.at("initial_quality"), get(r, "star_level"),
                    "伙伴详情当前星项；万分比，不含等级", r.at("原行键")), partnerRates(r));
    for (const auto& r : detail(root, "item_spirit_evolve"))
        flat(entry(data, "宠物进化", "进化类型" + r.at("type_id"), get(r, "evolve"),
                   "单宠当前阶绝对值；非角色加点，不含决斗属性", r.at("原行键")),
             points(attributes(r, "attribute_id", "attribute_value")));
    for (const auto& r : detail(root, "item_spirit_star")) {
        const Int star = get(r, "star");
        if (star == 0) continue; // [0] 是占位键，不是三条零属性。
        const auto v = attributes(r, "star_attribute", "star_attribute_num");
        rates(entry(data, "宠物升星", "升星类型" + r.at("type"), star, "单宠当前星万分比；非进化点数", r.at("原行键")),
              {v.at(17), v.at(18), v.at(19)});
    }
}

void skills(Dataset& data, const fs::path& root) {
    // 只算刚到该级的历级满格投入；满级追加投入需要实例数据。
    std::map<Int, std::map<Int, Row>> byQuality;
    for (const auto& r : detail(root, "other_superskill_level"))
        require(byQuality[get(r, "initial_quality")].emplace(get(r, "level"), r).second, "duplicate study level");
    for (const auto& [quality, levels] : byQuality) {
        require(levels.size() == 5, "incomplete study levels");
        Values total{{6, 0}, {7, 0}, {5, 0}};
        for (Int level = 0; level <= 4; ++level) {
            const auto& r = levels.at(level);
            flat(entry(data, "奥义研习", "初始品质" + to_string(quality), level,
                       "单件历级满格；本级未投书，不含升星和Buff", r.at("原行键")), points(total));
            std::set<Int> ids;
            for (const std::string slot : {"progress_a", "progress_b", "progress_c"}) {
                const auto attr = intList(r.at(slot + "_attribute")), cost = intList(r.at(slot + "_materials"));
                require(attr.size() == 2 && cost.size() == 2 && ids.insert(attr[0]).second, "invalid study slot");
                total.at(attr[0]) += attr[1] * cost[1];
            }
        }
    }
    std::map<Int, Row> leaves;
    for (const auto& r : detail(root, "skill_leaf"))
        require(leaves.emplace(get(r, "原行键"), r).second, "duplicate skill leaf");
    for (const auto& link : readCsv(root / fs::u8path("07技能神器/树叶与改造入口.csv"))) {
        const auto& leaf = leaves.at(get(link, "叶键"));
        require(get(leaf, "upgrade_level_limit") == 1 && leaf.at("skill_id") == link.at("战斗技能键"),
                "inconsistent skill tree link");
        auto& row = entry(data, "普通技能", "树" + link.at("树键") + "叶" + link.at("叶键"), 1,
                          "树挂叶面板基数；不是攻击点或实战伤害倍率", link.at("叶键"));
        row.at("技能面板系数") = leaf.at("skill_damage_factor");
    }
}
} // namespace

Dataset attribute(const fs::path& root) {
    Dataset data{{"来源", "对象", "档位", "攻击", "防御", "生命", "口径", "原键", "局部权重值", "标准战力",
                  "攻击万分比", "防御万分比", "生命万分比", "技能面板系数"}, {}};
    references(data, root);
    upgradeLevels(data, root);
    bodyLevels(data, root);
    artifactGrades(data, root);
    equipment(data, root);
    companions(data, root);
    skills(data, root);
    return data;
}
} // namespace hy
