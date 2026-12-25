#include "analysis.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>

namespace hy {
namespace {

struct Scenario {
    double percent = 65;
    long long reserved = 0;
    long long repeats = 1;
};

Scenario parseScenario(const Args& args) {
    Scenario s;
    if (args.size() > 2) s.percent = number(args[2]);
    if (args.size() > 3) s.reserved = integer(args[3]);
    if (args.size() > 4) s.repeats = integer(args[4]);
    if (!(s.percent >= 0.000001 && s.percent <= 100))
        throw std::runtime_error("Window percent must be in [0.000001, 100]");
    if (s.reserved < 0 || s.reserved > 1000000)
        throw std::runtime_error("Reserved hits must be in [0, 1000000]");
    if (s.repeats < 0 || s.repeats > 1000)
        throw std::runtime_error("Hits per skill segment must be in [0, 1000]");
    return s;
}

std::string fmt(double value) {
    if (!std::isfinite(value)) throw std::runtime_error("Non-finite battle result");
    std::ostringstream out;
    out << std::fixed << std::setprecision(6) << value;
    auto text = out.str();
    text.erase(text.find_last_not_of('0') + 1);
    if (text.back() == '.') text.pop_back();
    return text;
}

void listSamples(const Table& panels) {
    std::cout << "battle [样本全名 [窗口百分数 [预留中值首击数 [每技能段命中次数]]]]\n"
                 "默认 65% / 0 击 / 各中 1 次；各中 0 次表示仅普攻。D2 仅配置核验，不是常规可选档。\n"
                 "样本全名\t取样口径\t可用人物模型\n";
    Args names;
    for (const auto& row : panels) {
        const auto& name = row.at("样本");
        if (std::find(names.begin(), names.end(), name) != names.end()) continue;
        names.push_back(name);
        std::cout << name << '\t' << row.at("取样口径") << '\t';
        bool first = true;
        for (const auto& model : panels) {
            if (model.at("样本") != name) continue;
            std::cout << (first ? "" : "、") << model.at("人物模型");
            first = false;
        }
        std::cout << '\n';
    }
}

void printAI(const Row& ai) {
    std::cout << "AI " << ai.at("entity_ai") << " 槽 " << ai.at("槽序")
              << "：技能 " << ai.at("skill_attack") << "，选段倍率 " << ai.at("选段倍率列表")
              << "；条件 " << ai.at("skill_ai") << " X" << ai.at("X区间") << " Z" << ai.at("Z区间")
              << "，条件通过后尝试概率 " << ai.at("概率百分数") << "%（非命中率）。\n"
              << "同权 " << ai.at("同权槽数") << " 槽，组间隔 " << ai.at("同权间隔ms") << " ms，组名义机会/分："
              << ai.at("同权组每分钟名义机会") << "；装载/CD/检查 " << ai.at("装载ms") << '/'
              << ai.at("技能CDms") << '/' << ai.at("检查ms") << " ms，孤立槽间隔下界 "
              << ai.at("单槽名义间隔下界ms") << " ms，前 60 秒最多启动 "
              << ai.at("孤立槽60秒最多启动") << " 次，不推算实际受击。\n";
}

// 对连续均匀浮动 [0.99, 1.01] 逐击积分 floor，避免两个大平方相减。
double meanFloor(double x) {
    if (x <= 0) return 0;
    const double a = std::fmod(x * .99, 1.0), b = std::fmod(x * 1.01, 1.0);
    return x - .5 + (b * (1 - b) - a * (1 - a)) / (.04 * x);
}

// 不能按总倍率拆分 CSV 的九击期望：每段各有自己的取整边界。
double cycleMean(const Row& row, const Table& chain, long long repeats) {
    const double atk = number(row.at("人物ATK"));
    const double defense = number(row.at("BossDEF"));
    const double ratio = atk + defense == 0 ? 0 : atk / (atk + defense);
    const double scale = number(row.at("人物标准伤害")) * ratio;
    double basic = 0, skill = 0;
    int basicCount = 0, skillCount = 0;
    for (const auto& hit : chain) {
        if (hit.at("组") != "主角") continue;
        const double x = scale * number(hit.at("hurt_rate"));
        const double mean = .99 * meanFloor(x) + .01 * meanFloor(1.5 * x);
        // 仅此主角四秒轮模型按耗蓝与冷却区分两组命中，不作通用技能分类。
        const double mp = number(hit.at("MP"));
        const auto cd = integer(hit.at("CD毫秒"));
        if (mp == 0 && cd == 0) {
            basic += mean;
            ++basicCount;
        } else if (mp > 0 && cd == 4000) {
            skill += mean;
            ++skillCount;
        } else {
            throw std::runtime_error("Unsupported player MP/CD combination for the four-second cycle");
        }
    }
    if (basicCount != 6 || skillCount != 3 || !(basic > 0 && skill > 0) ||
        !std::isfinite(basic + skill) || std::abs(basic + skill - number(row.at("九击期望"))) > 1e-6)
        throw std::runtime_error("Player hit chain does not match battle panel");
    return basic + skill * repeats;
}

// 受击后必须仍有正 HP，恰好扣光的那一次不计入可承次数。
double survivableHits(double hp, double damage) {
    if (!(hp > 0 && damage > 0)) throw std::runtime_error("Expected positive HP and damage");
    return std::ceil(hp / damage) - 1;
}

void printBudget(const Row& row, const Scenario& s, double limit) {
    const double hp = number(row.at("人物HP"));
    const double boss = number(row.at("BossHP"));
    const double basic = number(row.at("普攻六击中值"));
    const double skill = number(row.at("技能三击中值")) * s.repeats;
    const double tax = number(row.at("每次触发房间自损"));
    const double cost = number(row.at("敌首击中值")) * s.reserved;
    const double left = hp - cost;
    std::cout << "  中值预算：每轮普攻 " << fmt(basic) << "，每次施技 " << fmt(skill)
              << "，单次自损 " << fmt(tax) << "；预留 " << s.reserved << " 击扣 " << fmt(cost) << " HP。\n";
    if (left <= 0) {
        std::cout << "  预留受击已致死，预算不足（不能按零次施技继续输出）。\n";
        return;
    }
    // 自损按施放次数而非结算段数扣除。
    const double allowance = tax > 0 ? survivableHits(left, tax) : 0;
    if (tax > 0)
        std::cout << "  假定每次耗蓝触发一次自损（最大 HP 的 " << fmt(tax / hp * 100)
                  << "%）；预留后剩 " << fmt(left)
                  << " HP，血量允许施技数 " << fmt(allowance) << "。\n";
    if (limit == 0) {
        // 不代入虚构时限。先按每轮施技求下界，超出血量上限时用普攻补足。
        double rounds = std::ceil(boss / (basic + skill));
        if (tax > 0 && rounds > allowance) rounds = std::ceil((boss - allowance * skill) / basic);
        std::cout << "  不设时限推算：中值击杀至少 " << fmt(rounds) << " 完整轮，按窗口折合 "
                  << fmt(rounds * 4 / (s.percent / 100)) << " 秒；不判限时达标。\n";
        return;
    }

    const double rounds = std::floor(limit * (s.percent / 100) / 4);
    const double casts = skill == 0 ? 0 : (tax > 0 ? std::min(rounds, allowance) : rounds);
    const double gap = std::max(0.0, boss - rounds * basic);
    const double capacity = rounds * basic + casts * skill;
    std::cout << "  限时内完整四秒轮 " << fmt(rounds) << "，按窗口最多施技数 " << fmt(casts)
              << "，补足BossHP所需施技数 "
              << (skill > 0 ? fmt(std::ceil(gap / skill)) : (gap > 0 ? "仅普攻无法补足" : "0"))
              << "。\n  可输出中值 " << fmt(capacity) << "，对BossHP余缺 " << fmt(capacity - boss)
              << "，预算足够：" << (capacity >= boss ? "是" : "否") << "。\n";
}

void printPanel(const Row& row, const Scenario& s, const Table& chain) {
    const double hp = number(row.at("人物HP"));
    const double normal = survivableHits(hp, number(row.at("敌首击中值")));
    const double worst = survivableHits(hp, number(row.at("敌首击暴击上沿")));
    const double groups = survivableHits(hp, number(row.at("敌选段各中一次中值")));
    if (normal != integer(row.at("可承中值击")) || worst != integer(row.at("可承上沿击")) ||
        groups != integer(row.at("可承该组合次数")))
        throw std::runtime_error("Survivable hit counts do not match battle panel");

    const double cycle = cycleMean(row, chain, s.repeats);
    const double dps = cycle / 4 * (s.percent / 100);
    const double boss = number(row.at("BossHP"));
    const double seconds = boss / dps;
    const auto& rawLimit = row.at("场景限时秒");
    const double limit = rawLimit.empty() ? 0 : number(rawLimit);
    std::cout << "\n【" << row.at("人物模型") << "】等级 " << row.at("人物等级") << "，HP/ATK/DEF "
              << row.at("人物HP") << '/' << row.at("人物ATK") << '/' << row.at("人物DEF") << '\n'
              << "  连续期望：每轮 " << fmt(cycle) << "，有效秒DPS " << fmt(cycle / 4)
              << "，折算DPS " << fmt(dps) << "，等价击杀秒 " << fmt(seconds) << "。\n";
    if (limit > 0) {
        std::cout << "  限时 " << fmt(limit) << " 秒，所需DPS " << fmt(boss / limit)
                  << "，所需窗口 " << fmt(4 * boss / cycle / limit * 100) << "%（仅输出："
                  << (seconds <= limit ? "达标" : "不足") << "）。\n";
    } else {
        std::cout << "  " << (rawLimit.empty() ? "样本未提供场景限时" : "场景限时为 0，未启用")
                  << "，不计算限时所需DPS和窗口。\n";
    }
    std::cout << "  敌首击 hit " << row.at("敌首击hit") << "：中值/暴击上沿 " << row.at("敌首击中值")
              << '/' << row.at("敌首击暴击上沿") << "，满血可承中值/上沿 " << fmt(normal)
              << '/' << fmt(worst) << " 击；击杀前等价可承 "
              << fmt(normal * 60 / seconds) << " 中值击/分（未扣自损）。\n"
              << "  敌选段各中一次中值 " << row.at("敌选段各中一次中值")
              << "，满血可承 " << fmt(groups) << " 组。\n";
    printBudget(row, s, limit);
}

} // namespace

void combat(const fs::path& root, const Args& args) try {
    if (args.empty() || args.size() > 5)
        throw std::runtime_error("Usage: battle [sample [window_percent [reserved_hits [hits_per_segment]]]]");
    const auto dir = root / "05实战";
    const auto panels = readCsv(dir / "攻防窗口.csv");
    if (args.size() == 1) return listSamples(panels);

    const auto s = parseScenario(args);
    const auto selected = [&](const Row& row) { return row.at("样本") == args[1]; };
    const auto first = std::find_if(panels.begin(), panels.end(), selected);
    if (first == panels.end()) throw std::runtime_error("Unknown battle sample; run battle for exact names");
    const auto ai = readCsv(dir / "AI压力.csv");
    const auto pressure = std::find_if(ai.begin(), ai.end(), selected);
    if (pressure == ai.end() || pressure->at("Boss") != first->at("Boss"))
        throw std::runtime_error("Missing or mismatched battle AI data");
    const auto chain = readCsv(dir / "命中链.csv");
    std::cout << args[1] << " · " << first->at("取样口径") << " · 单体 Boss " << first->at("Boss")
              << "，HP " << first->at("BossHP") << "（离线假设，非实测）。\n"
              << "本模型仅适用主角普攻（MP=0、CD=0）六击和耗蓝技能（MP>0、CD=4000 ms）三段。\n"
              << "输出窗口 " << fmt(s.percent) << "%：每 4 个有效秒一套普攻，至多一次技能，三段各中 "
              << s.repeats << " 次（0 为仅普攻），空档不补普攻。伤害单位 HP，DPS 为 HP/秒。\n"
                 "连续期望按每轮用满、1% 暴击×1.5、无闪避、均匀浮动±1%逐击取整，允许分数轮，不因死亡截断。\n"
                 "中值指已命中、不暴击、浮动 1；上沿每击暴击且浮动 1.01。预留首击与自损只计完整轮预算，非爆气、无盾无治疗。\n";
    printAI(*pressure);
    for (const auto& row : panels)
        if (selected(row)) printPanel(row, s, chain);
} catch (const std::out_of_range&) {
    throw std::runtime_error("Missing battle CSV field or numeric value out of range");
} catch (const std::invalid_argument& e) {
    throw std::runtime_error(e.what());
}

} // namespace hy
