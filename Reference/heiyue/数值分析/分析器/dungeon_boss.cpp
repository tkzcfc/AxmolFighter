#include "dungeon.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <tuple>

namespace hy {
namespace {

std::string fmt(double value) {
    if (!std::isfinite(value)) throw std::runtime_error("Non-finite dungeon budget");
    std::ostringstream out;
    out << std::fixed << std::setprecision(6) << value;
    auto text = out.str();
    text.erase(text.find_last_not_of('0') + 1);
    if (text.back() == '.') text.pop_back();
    return text;
}

double physicalRate(const Row& hit) {
    const double rate = number(hit.at("hurt_rate"));
    if (integer(hit.at("hurt_type")) != 0 || !(rate > 0) || !std::isfinite(rate))
        throw std::runtime_error("Expected a damaging physical collision");
    return rate;
}

bool paidSegment(const Row& hit) {
    const auto mp = number(hit.at("MP"));
    const auto cd = integer(hit.at("CD毫秒"));
    if (mp == 0 && cd == 0) return false;
    if (mp > 0 && cd == 4000) return true;
    throw std::runtime_error("Unsupported player MP/CD combination for four-second cycle");
}

double defenseRatio(double attack, double defense) {
    if (!(attack >= 0 && defense >= 0)) throw std::runtime_error("Invalid battle attributes");
    return attack + defense == 0 ? 0 : attack / (attack + defense);
}

double survivable(double hp, double damage) {
    if (!(hp > 0 && damage > 0)) throw std::runtime_error("Expected positive HP and damage");
    // 恰好耗尽 HP 的一击不属于可承次数。
    return std::ceil(hp / damage) - 1;
}

void checkIncoming(const Row& panel, const Row& room, const Table& chain) {
    const double hp = number(panel.at("人物HP"));
    const double ratio = defenseRatio(number(room.at("ATK")), number(panel.at("人物DEF")));
    const double scale = number(room.at("标准伤害")) * ratio;
    const double firstRate = number(panel.at("敌首击倍率"));
    const double first = scale * firstRate;
    const double median = std::floor(first);
    const double upper = std::floor(first * 1.5 * 101 / 100);
    double group = 0;
    bool found = false;
    // 同一 hit 可由多个特效触发；用面板首击键定位，不把 CSV 行序当成出招顺序。
    for (const auto& hit : chain) {
        if (hit.at("组") != panel.at("样本")) continue;
        if (hit.at("skill_attack") != panel.at("敌技能") || hit.at("取样口径") != panel.at("取样口径"))
            throw std::runtime_error("Mismatched enemy hit chain: " + panel.at("样本"));
        const double rate = physicalRate(hit);
        if (hit.at("skill_hit") == panel.at("敌首击hit") && rate == firstRate) found = true;
        group += std::floor(scale * rate);
    }
    if (!found || median != number(panel.at("敌首击中值")) || upper != number(panel.at("敌首击暴击上沿")) ||
        group != number(panel.at("敌选段各中一次中值")) ||
        survivable(hp, median) != number(panel.at("可承中值击")) ||
        survivable(hp, upper) != number(panel.at("可承上沿击")) ||
        survivable(hp, group) != number(panel.at("可承该组合次数")))
        throw std::runtime_error("Enemy damage or survival mismatch: " + panel.at("样本"));
}

void budget(Row& row, const DungeonOptions& options, double basic, double skill) {
    const double hp = number(row.at("人物HP"));
    const double boss = number(row.at("BossHP"));
    const double tax = number(row.at("单次自损"));
    const auto& rawLimit = row.at("场景限时秒");
    const double limit = rawLimit.empty() ? 0 : number(rawLimit);
    if (!(boss > 0 && basic > 0 && tax >= 0 && limit >= 0))
        throw std::runtime_error("Invalid Boss budget inputs: " + row.at("样本"));
    const double left = hp - number(row.at("敌首击中值")) * static_cast<double>(options.reserve);
    // 预留扣减是整数。分开处理小数部分，避免大额负数掩盖面板的五位定点尾数。
    if (left > 0) {
        row.at("预留后HP") = fmt(left);
    } else {
        const double cost = number(row.at("敌首击中值")) * options.reserve;
        const double whole = std::ceil(hp);
        const auto fraction = fmt(whole - hp);
        row.at("预留后HP") = (cost == hp ? "" : "-") + fmt(cost - whole) + fraction.substr(1);
    }
    if (left <= 0) {
        row.at("预算状态") = "预留致死";
        return;
    }

    row.at("普攻六击") = fmt(basic);
    row.at("技能合计") = fmt(skill);
    // 自损按施放次数而非命中次数结算；无自损时血量上限不适用。
    double minimum = std::ceil(boss / (basic + skill));
    double allowance = std::numeric_limits<double>::infinity();
    if (tax > 0) {
        allowance = survivable(left, tax);
        row.at("血量允许施技数") = fmt(allowance);
        if (minimum > allowance) minimum = std::ceil((boss - allowance * skill) / basic);
    }
    const double window = static_cast<double>(options.window);
    row.at("最少整轮") = fmt(minimum);
    row.at("折合输出秒") = fmt(minimum * 400 / window);
    if (limit == 0) {
        row.at("预算状态") = rawLimit.empty() ? "未提供限时" : "限时未启用";
        return;
    }

    const double rounds = std::floor(limit * window / 400);
    const double casts = skill > 0 ? std::min(rounds, allowance) : 0;
    const double gap = std::max(0.0, boss - rounds * basic);
    const double output = rounds * basic + casts * skill;
    row.at("限时整轮") = fmt(rounds);
    row.at("最多施技数") = fmt(casts);
    if (gap == 0) row.at("所需施技数") = "0";
    else if (skill > 0) row.at("所需施技数") = fmt(std::ceil(gap / skill));
    row.at("限时输出") = fmt(output);
    row.at("余缺") = fmt(output - boss);
    row.at("预算状态") = output >= boss ? "足够" : "不足";
}

} // namespace

Dataset dungeonBoss(const fs::path& root, const DungeonOptions& options) {
    if (options.window < 1 || options.window > 100 || options.reserve < 0 || options.reserve > 1000000 ||
        options.hits < 0 || options.hits > 1000 || options.level != 0)
        throw std::runtime_error("Invalid dungeon Boss options");
    const auto dir = root / "05实战";
    const auto chain = readCsv(dir / "命中链.csv");
    const auto rooms = readCsv(dir / "房间怪物.csv");
    auto panels = readCsv(dir / "攻防窗口.csv");
    if (panels.size() != 31) throw std::runtime_error("Expected 31 sampled Boss panels");

    std::map<std::string, const Row*> bosses;
    for (const auto& room : rooms) {
        if (integer(room.at("类型")) != 4) continue;
        const auto difficulty = integer(room.at("AI下标"));
        if (difficulty < 1 || difficulty > 3 || integer(room.at("只数")) != 1 ||
            !bosses.emplace(room.at("样本"), &room).second)
            throw std::runtime_error("Invalid or duplicate sampled Boss: " + room.at("样本"));
    }
    // 施放成本属于同一个技能，不能逐段累加或任取第一行。
    Row provenance;
    for (const auto& hit : chain) {
        if (hit.at("组") != "主角") continue;
        const bool paid = paidSegment(hit);
        const auto record = [&](const char* column, const char* source) {
            const auto& value = hit.at(source);
            if (value.empty() || provenance.emplace(column, value).first->second != value)
                throw std::runtime_error("Inconsistent player skill provenance");
        };
        record(paid ? "技能叶" : "普攻叶", "skill_leaf");
        if (paid) {
            record("技能键", "skill_attack");
            record("技能MP", "MP");
            record("技能CD毫秒", "CD毫秒");
        }
    }
    const auto key = [](const Row& p) { return std::tie(p.at("样本"), p.at("人物模型")); };
    std::sort(panels.begin(), panels.end(), [&](const Row& a, const Row& b) { return key(a) < key(b); });
    if (std::adjacent_find(panels.begin(), panels.end(), [&](const Row& a, const Row& b) {
            return key(a) == key(b);
        }) != panels.end()) throw std::runtime_error("Duplicate sampled Boss panel");

    Dataset result;
    result.columns = {"样本", "取样口径", "入口键", "stage_id", "room_id", "难度档", "人物模型", "人物HP",
        "Boss", "BossHP", "场景限时秒", "窗口百分数", "每段命中", "预留击数", "普攻六击", "技能合计",
        "敌首击中值", "可承中值击", "预留后HP", "单次自损", "血量允许施技数", "最少整轮", "折合输出秒",
        "限时整轮", "最多施技数", "所需施技数", "限时输出", "余缺", "预算状态", "可承上沿击", "人物等级",
        "人物ATK", "人物DEF", "人物标准伤害", "BossDEF", "Boss等级", "entity_ai", "敌技能", "敌首击hit",
        "敌首击倍率", "敌首击暴击上沿", "普攻叶", "技能叶", "技能键", "技能MP", "技能CD毫秒"};
    for (const auto& p : panels) {
        const auto it = bosses.find(p.at("样本"));
        if (it == bosses.end()) throw std::runtime_error("Missing sampled Boss: " + p.at("样本"));
        const auto& room = *it->second;
        if (room.at("取样口径") != p.at("取样口径") || room.at("entity_role") != p.at("Boss") ||
            number(room.at("HP")) != number(p.at("BossHP")) || number(room.at("DEF")) != number(p.at("BossDEF")))
            throw std::runtime_error("Boss room does not match panel: " + p.at("样本"));
        checkIncoming(p, room, chain);
        const double ratio = defenseRatio(number(p.at("人物ATK")), number(room.at("DEF")));
        const auto [basic, skill] = dungeonCycle(chain, number(p.at("人物标准伤害")), ratio, 1);
        if (basic != integer(p.at("普攻六击中值")) || skill != integer(p.at("技能三击中值")))
            throw std::runtime_error("Player damage does not match panel: " + p.at("样本"));

        Row row = provenance;
        for (const auto& name : result.columns) row.try_emplace(name, "");
        for (const auto* name : {"样本", "取样口径", "人物模型", "人物HP", "Boss", "BossHP", "场景限时秒",
             "敌首击中值", "可承中值击", "可承上沿击", "人物等级", "人物ATK", "人物DEF", "人物标准伤害",
             "BossDEF", "敌技能", "敌首击hit", "敌首击倍率", "敌首击暴击上沿"})
            row.at(name) = p.at(name);
        row.at("入口键") = room.at("入口键");
        row.at("stage_id") = room.at("stage");
        row.at("room_id") = room.at("房间键");
        row.at("难度档") = room.at("AI下标");
        row.at("Boss等级") = room.at("等级");
        row.at("entity_ai") = room.at("entity_ai");
        row.at("窗口百分数") = std::to_string(options.window);
        row.at("每段命中") = std::to_string(options.hits);
        row.at("预留击数") = std::to_string(options.reserve);
        row.at("单次自损") = fmt(number(p.at("每次触发房间自损")));
        budget(row, options, static_cast<double>(basic), static_cast<double>(skill) * static_cast<double>(options.hits));
        result.rows.push_back(std::move(row));
    }
    return result;
}

} // namespace hy
