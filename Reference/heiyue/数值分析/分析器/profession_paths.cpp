#include "profession.hpp"

#include <cmath>
#include <iomanip>
#include <locale>
#include <set>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {

using Int = long long;
using std::to_string;

void require(bool valid, const std::string& message) {
    if (!valid) throw std::runtime_error("Profession combat: " + message);
}

std::string decimal(double value) {
    require(std::isfinite(value), "non-finite result");
    std::ostringstream out;
    out.imbue(std::locale::classic());
    out << std::fixed << std::setprecision(6) << value;
    auto text = out.str();
    text.erase(text.find_last_not_of('0') + 1);
    if (text.back() == '.') text.pop_back();
    return text;
}

class Source {
public:
    Source(const fs::path& dir, const std::string& name) : m_name(name) {
        for (auto& row : readCsv(dir / (name + ".csv"))) {
            const auto key = integer(row.at("原行键"));
            require(integer(row.at("id")) == key, name + " id mismatch at " + to_string(key));
            require(m_rows.emplace(key, std::move(row)).second, "duplicate " + name + " key " + to_string(key));
        }
    }

    const Row& get(Int key) const {
        const auto it = m_rows.find(key);
        require(it != m_rows.end(), "missing " + m_name + " key " + to_string(key));
        return it->second;
    }

private:
    std::string m_name;
    std::map<Int, Row> m_rows;
};

struct Sources {
    Source skills, actions, hits, effects, effects2, childActions, childActions2;
};

// 外层为方向，内层为动作序列。未选中的方向也要通过整数数组语法检查。
std::vector<std::vector<Int>> directions(const Row& skill) {
    const auto& text = skill.at("action_ids");
    const auto error = "invalid skill_attack.action_ids at " + skill.at("id");
    const auto skip = [&](std::size_t pos) { return text.find_first_not_of(" \r\n\t", pos); };
    auto pos = skip(0);
    require(pos < text.size() && text[pos] == '[', error);
    std::vector<std::vector<Int>> result;
    for (;;) {
        pos = skip(pos + 1);
        require(pos < text.size() && text[pos] == '[', error);
        const auto end = text.find(']', pos);
        require(end != std::string::npos, error);
        result.push_back(intList(text.substr(pos, end - pos + 1)));
        pos = skip(end + 1);
        require(pos < text.size() && (text[pos] == ',' || text[pos] == ']'), error);
        if (text[pos] == ']') break;
    }
    require(skip(pos + 1) == std::string::npos && !result.front().empty(), error);
    return result;
}

struct Origin {
    Int step, skill;
    std::size_t actionIndex;
    Int action, frame, initial;
};

enum class Edge { Direct, Next, Child };

class SkillTrace {
public:
    SkillTrace(const Sources& sources, const Row& root, Table& paths)
        : m_sources(sources), m_root(root), m_paths(paths), m_standard(number(root.at("标准量"))) {}

    Row run() {
        Row result = m_root;
        auto skillId = integer(m_root.at("技能"));
        require(skillId > 0 && m_standard > 0, "invalid root at leaf " + m_root.at("叶"));
        std::set<Int> steps;
        std::size_t actions = 0;
        while (skillId > 0) {
            require(steps.insert(skillId).second, "next_skill cycle at " + to_string(skillId));
            const auto& skill = m_sources.skills.get(skillId);
            const auto groups = directions(skill);
            // 消耗和冷却属于入口技能，不能按步骤或候选段重复计费。
            if (steps.size() == 1) {
                result["CD毫秒"] = to_string(integer(skill.at("cd")));
                result["PVP冷却毫秒"] = to_string(integer(skill.at("pvp_cd")));
                result["MP"] = decimal(number(skill.at("mp")));
                result["EP"] = decimal(number(skill.at("ep")));
                result["晶体"] = decimal(number(skill.at("crystal")));
                result["方向数"] = to_string(groups.size());
            }
            const auto& first = groups.front();
            for (std::size_t i = 0; i < first.size(); ++i) {
                const auto actionId = first[i];
                require(actionId > 0, "invalid action in skill_attack " + to_string(skillId));
                const auto& action = m_sources.actions.get(actionId);
                const auto effects = intList(action.at("effect_ids"));
                const auto frames = intList(action.at("effect_frames"));
                // 帧数组可带额外的默认槽；按原下标配对，不能先滤掉空特效。
                for (std::size_t j = 0; j < effects.size(); ++j) {
                    if (effects[j] <= 0) continue;
                    require(j < frames.size(), "missing effect frame in action_attack " + to_string(actionId));
                    const Origin origin{static_cast<Int>(steps.size()), skillId, i + 1, actionId, frames[j], effects[j]};
                    visit(origin, effects[j], Edge::Direct, to_string(effects[j]));
                }
            }
            actions += first.size();
            skillId = integer(skill.at("next_skill"));
        }
        result["技能步数"] = to_string(steps.size());
        result["动作数"] = to_string(actions);
        result["直接段"] = to_string(m_direct);
        result["接续段"] = to_string(m_next);
        result["子效段"] = to_string(m_child);
        const auto count = m_direct + m_next + m_child;
        result["候选段"] = to_string(count);
        result["间隔段"] = to_string(m_intervals);
        result["倍率和"] = count ? decimal(m_rate) : "";
        result["PVP倍率和"] = count ? decimal(m_pvpRate) : "";
        result["逐段取整合计"] = count ? decimal(m_damage) : "";
        result["名义回能"] = count ? decimal(m_energy) : "";
        return result;
    }

private:
    void visit(const Origin& origin, Int id, Edge edge, const std::string& path) {
        // 只拦当前递归链的回边；同一特效出现在不同动作、重复槽或分支时分别计段。
        require(m_active.insert(id).second, "effect cycle: " + path);
        constexpr Int split = 2000000;
        const auto& effect = (id >= split ? m_sources.effects2 : m_sources.effects).get(id);
        const auto hitId = integer(effect.at("hit_id"));
        if (hitId > 0) emit(origin, effect, m_sources.hits.get(hitId), edge, path);

        const auto next = integer(effect.at("next_effect_id"));
        if (next > 0) visit(origin, next, Edge::Next, path + "→" + to_string(next));
        for (const auto actionId : intList(effect.at("action_ids"))) {
            if (actionId <= 0) continue;
            const auto& action = (actionId >= split ? m_sources.childActions2 : m_sources.childActions).get(actionId);
            for (const auto child : intList(action.at("effect_ids"))) {
                if (child > 0)
                    visit(origin, child, Edge::Child, path + "→动作[" + to_string(actionId) + "]→" + to_string(child));
            }
        }
        m_active.erase(id);
    }

    void emit(const Origin& origin, const Row& effect, const Row& hit, Edge edge, const std::string& path) {
        const auto rate = number(hit.at("hurt_rate"));
        if (integer(hit.at("hit_type")) == -1 || rate <= 0 || integer(effect.at("hit_target")) == 1) return;
        require(integer(hit.at("hurt_type")) == 0, "non-physical skill_hit " + hit.at("id"));
        const auto pvpRate = number(hit.at("pvp_hurt_rate"));
        const auto interval = integer(hit.at("hit_interval"));
        // 每条路径只取一次，普通目标、回复倍率 1，不叠加 Boss 回能修正。
        const auto energy = number(effect.at("energy"));
        const auto damage = std::floor(m_standard * rate);
        std::string type;
        switch (edge) {
        case Edge::Direct: type = "直接"; ++m_direct; break;
        case Edge::Next: type = "接续"; ++m_next; break;
        case Edge::Child: type = "子效"; ++m_child; break;
        }
        if (interval > 0) ++m_intervals;
        m_rate += rate;
        m_pvpRate += pvpRate;
        m_damage += damage;
        m_energy += energy;
        m_paths.push_back({
            {"来源", m_root.at("来源")}, {"职业", m_root.at("职业")}, {"叶", m_root.at("叶")},
            {"段序", to_string(m_direct + m_next + m_child)}, {"技能步", to_string(origin.step)},
            {"战斗技能", to_string(origin.skill)}, {"动作序", to_string(origin.actionIndex)},
            {"角色动作", to_string(origin.action)}, {"出效帧", to_string(origin.frame)},
            {"初始特效", to_string(origin.initial)}, {"路径", path}, {"类型", type},
            {"结算特效", effect.at("id")}, {"命中键", hit.at("id")},
            {"命中条件", to_string(integer(hit.at("hit_condition")))}, {"次数", to_string(integer(hit.at("hit_counts")))},
            {"间隔毫秒", to_string(interval)}, {"倍率", decimal(rate)}, {"PVP倍率", decimal(pvpRate)},
            {"取整伤害", decimal(damage)}, {"名义回能", decimal(energy)}
        });
    }

    const Sources& m_sources;
    const Row& m_root;
    Table& m_paths;
    double m_standard;
    std::set<Int> m_active;
    std::size_t m_direct = 0, m_next = 0, m_child = 0, m_intervals = 0;
    double m_rate = 0, m_pvpRate = 0, m_damage = 0, m_energy = 0;
};

} // namespace

ProfessionCombat professionCombat(const fs::path& root, const Dataset& roots) {
    const auto dir = root / fs::u8path("00数据/明细");
    const Sources sources{{dir, "skill_attack"}, {dir, "action_attack"}, {dir, "skill_hit"},
                          {dir, "entity_effect"}, {dir, "entity_effect2"},
                          {dir, "action_attack_effect"}, {dir, "action_attack_effect2"}};
    ProfessionCombat result;
    result.skills.columns = roots.columns;
    auto& columns = result.skills.columns;
    columns.insert(columns.end(), {"CD毫秒", "PVP冷却毫秒", "MP", "EP", "晶体", "方向数", "技能步数", "动作数",
                                   "直接段", "接续段", "子效段", "候选段", "间隔段", "倍率和", "PVP倍率和",
                                   "逐段取整合计", "名义回能"});
    result.paths.columns = {"来源", "职业", "叶", "段序", "技能步", "战斗技能", "动作序", "角色动作", "出效帧",
                            "初始特效", "路径", "类型", "结算特效", "命中键", "命中条件", "次数", "间隔毫秒",
                            "倍率", "PVP倍率", "取整伤害", "名义回能"};
    for (const auto& row : roots.rows)
        result.skills.rows.push_back(SkillTrace(sources, row, result.paths.rows).run());
    return result;
}

} // namespace hy
