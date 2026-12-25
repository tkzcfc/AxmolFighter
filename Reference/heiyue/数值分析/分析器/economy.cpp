#include "models.hpp"

#include <algorithm>
#include <initializer_list>
#include <limits>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using Counts = std::vector<Count>;
using Items = std::map<Count, Count>;
using Index = std::map<Count, Row>;
using std::to_string;

constexpr Count gold = 18000, stone = 18002, exp = 18003, power = 18006;
constexpr Count attackFactor = 10010, defenseFactor = 10011;
constexpr Count maxVip = 15, maxFloor = 1500, mealSlots = 2;

// 数量和单价均非负；只有最后的收支差允许为负。
Count add(Count a, Count b) {
    if (a > std::numeric_limits<Count>::max() - b) throw std::overflow_error("Economy sum overflow");
    return a + b;
}

Count multiply(Count a, Count b) {
    if (b && a > std::numeric_limits<Count>::max() / b) throw std::overflow_error("Economy product overflow");
    return a * b;
}

Count value(const Row& row, const std::string& key) {
    const auto n = integer(row.at(key));
    if (n < 0) throw std::runtime_error("Negative economy value: " + key);
    return n;
}

Counts list(const Row& row, const std::string& key, std::size_t size = 0) {
    auto values = intList(row.at(key));
    if (values.empty() || (size && values.size() != size) || *std::min_element(values.begin(), values.end()) < 0)
        throw std::runtime_error("Invalid economy array: " + key);
    return values;
}

Index indexed(const fs::path& dir, const std::string& name, const char* key = "id") {
    Index rows;
    for (auto& row : readCsv(dir / (name + ".csv"))) {
        const auto id = value(row, key);
        if (id != value(row, "原行键") || !rows.emplace(id, std::move(row)).second)
            throw std::runtime_error(name + ": inconsistent or duplicate ID " + to_string(id));
    }
    return rows;
}

const Row& required(const Index& rows, Count id, const std::string& name) {
    const auto it = rows.find(id);
    if (it == rows.end()) throw std::runtime_error(name + ": missing ID " + to_string(id));
    return it->second;
}

Items rewards(const Row& row, const std::string& field, std::initializer_list<Count> expected) {
    const auto ids = list(row, field, expected.size());
    const auto amounts = list(row, field + "_num", ids.size());
    Items result;
    for (std::size_t i = 0; i < ids.size(); ++i) {
        if (std::find(expected.begin(), expected.end(), ids[i]) == expected.end() ||
            !result.emplace(ids[i], amounts[i]).second)
            throw std::runtime_error(field + ": unexpected or duplicate item " + to_string(ids[i]));
    }
    return result;
}

// 日常池抽取规则未知，只有全池同奖时才能直接乘完成次数。
Items dailyReward(const fs::path& dir) {
    const auto rows = indexed(dir, "other_task");
    Items unit;
    for (Count id = 19000; id <= 19049; ++id) {
        const auto& row = required(rows, id, "other_task");
        const auto items = rewards(row, "task_gift", {exp, gold, 11321});
        if (value(row, "task_type") != 7 || (!unit.empty() && items != unit))
            throw std::runtime_error("Inconsistent daily task reward: " + to_string(id));
        unit = items;
    }
    return unit;
}

struct Tier {
    Count threshold, item, amount;
};

std::vector<Tier> tiers(const fs::path& dir, const std::string& name, const char* field,
                        std::multiset<Count> expected) {
    const auto rows = indexed(dir, name);
    if (rows.size() != expected.size()) throw std::runtime_error(name + ": invalid tier count");
    std::vector<Tier> result;
    for (const auto& [id, row] : rows) {
        const Tier tier{value(row, field), value(row, "award_id"), value(row, "award_count")};
        const auto item = expected.find(tier.item);
        if (id != static_cast<Count>(result.size()) + 1 || item == expected.end() ||
            tier.threshold <= (result.empty() ? 0 : result.back().threshold))
            throw std::runtime_error(name + ": invalid tier " + to_string(id));
        expected.erase(item);
        result.push_back(tier);
    }
    return result;
}

Count earned(const std::vector<Tier>& rows, Count progress, Count item) {
    Count total = 0;
    for (const auto& tier : rows)
        if (tier.threshold <= progress && tier.item == item) total = add(total, tier.amount);
    return total;
}

const Row& systemTimes(const Index& rows, Count system) {
    const Row* found = nullptr;
    for (const auto& entry : rows) {
        const auto& row = entry.second;
        if (value(row, "system_id") != system || value(row, "type") != 1) continue;
        if (found) throw std::runtime_error("Duplicate system counter: " + to_string(system));
        found = &row;
    }
    if (!found) throw std::runtime_error("Missing system counter: " + to_string(system));
    const auto levels = list(*found, "vip_level", maxVip + 1);
    for (std::size_t i = 0; i < levels.size(); ++i)
        if (levels[i] != static_cast<Count>(i)) throw std::runtime_error("Invalid VIP index");
    return *found;
}

// 同一计数器的购买价和使用价不可互换。前缀下标是从未使用开始的累计次数。
Counts priceTotals(const Row& row, const std::string& field, const Counts& limits) {
    const auto ids = list(row, field + "_consume_id");
    const auto prices = list(row, field + "_consume_count", ids.size());
    if (*std::max_element(limits.begin(), limits.end()) > static_cast<Count>(prices.size()))
        throw std::runtime_error("Missing price in " + field);
    Counts totals{0};
    for (std::size_t i = 0; i < ids.size(); ++i) {
        if (ids[i] != stone) throw std::runtime_error("Expected 18002 price in " + field);
        totals.push_back(add(totals.back(), prices[i]));
    }
    return totals;
}

struct Vip {
    Count panel, profit, buys, quick, shakes;
    Count freeShakes = 0;
    Counts diamond{0};
};

struct Rules {
    Count perBuy, perMeal, makeupPrice, interval, quickSegments, taskLimit;
    Counts hours, buyCost, quickCost, shakeGold{0};
    std::vector<Vip> vips;
    std::vector<Items> floors;
    Items daily;
    std::vector<Tier> activity, online;
};

void loadVip(const fs::path& dir, Rules& rules) {
    const auto levels = indexed(dir, "other_exp", "level");
    const auto base = value(required(levels, 1, "other_exp"), "power_maxnum");
    for (Count level = 2; level <= 240; ++level)
        if (value(required(levels, level, "other_exp"), "power_maxnum") != base)
            throw std::runtime_error("Panel power depends on role level");

    const auto times = indexed(dir, "config_system_times");
    const auto& supply = systemTimes(times, 93);
    const auto& afk = systemTimes(times, 182);
    const auto buys = list(supply, "buy_count", maxVip + 1);
    const auto quick = list(afk, "count", maxVip + 1);
    const auto shakes = list(systemTimes(times, 123), "count", maxVip + 1);
    rules.buyCost = priceTotals(supply, "buy_count", buys);
    rules.quickCost = priceTotals(afk, "count", quick);

    const auto vip = indexed(dir, "other_vip");
    for (std::size_t i = 0; i < buys.size(); ++i) {
        const auto& row = required(vip, static_cast<Count>(i), "other_vip");
        rules.vips.push_back({add(base, value(row, "power")), value(row, "limit_profit"), buys[i], quick[i], shakes[i]});
    }
    const auto tree = indexed(dir, "other_coin_tree");
    const auto maxShakes = *std::max_element(shakes.begin(), shakes.end());
    if (maxShakes > static_cast<Count>(tree.size())) throw std::runtime_error("Missing coin tree prices");
    for (Count n = 1; n <= maxShakes; ++n) {
        const auto& row = required(tree, n, "other_coin_tree");
        const auto prices = list(row, "diamond", rules.vips.size());
        rules.shakeGold.push_back(add(rules.shakeGold.back(), value(row, "coin")));
        for (std::size_t i = 0; i < prices.size(); ++i) {
            auto& v = rules.vips[i];
            if (n > v.shakes) continue;
            v.diamond.push_back(add(v.diamond.back(), prices[i]));
            if (!v.diamond.back()) v.freeShakes = n;
        }
    }
}

Rules loadRules(const fs::path& dir) {
    Rules rules{};
    loadVip(dir, rules);
    const auto world = indexed(dir, "world_config");
    const auto config = [&](Count id, std::size_t size) {
        return list(required(world, id, "world_config"), "value", size);
    };
    const auto meal = config(188, 2), makeup = config(189, 2);
    if (meal[0] != power || makeup[0] != stone) throw std::runtime_error("Invalid meal item or currency");
    rules.perMeal = meal[1];
    rules.makeupPrice = makeup[1];
    rules.perBuy = config(108, 1)[0];
    rules.interval = config(326, 1)[0];
    rules.hours = config(327, 4);
    if (!rules.interval) throw std::runtime_error("Zero AFK interval");
    rules.quickSegments = multiply(config(328, 1)[0], 3600) / rules.interval;
    const auto floors = indexed(dir, "other_limit");
    for (Count id = 0; id <= maxFloor; ++id)
        rules.floors.push_back(rewards(required(floors, id, "other_limit"), "afk_gains",
                                        {attackFactor, defenseFactor, gold, stone}));

    const auto guide = indexed(dir, "other_level_guide");
    const auto& daily = required(guide, 1, "other_level_guide");
    if (value(daily, "system_id") != 135) throw std::runtime_error("Missing daily task guide");
    rules.taskLimit = value(daily, "up_ceil");
    rules.daily = dailyReward(dir);
    rules.activity = tiers(dir, "other_daily_liveness_reward", "locate_point", {exp, exp, exp, exp});
    rules.online = tiers(dir, "other_everyday_online_task", "online_time", {stone, gold, stone, gold, 11317, 11401});
    return rules;
}

struct Scenario {
    Count vip = 0, floor = 0, gm = 1, minutes = 0, quick = 0;
    Count meals = 0, makeup = 0, buys = 0, regen = 0;
    Count tasks = 0, points = 0, online = 0, shakes = 0, cap = -1;
};

Scenario custom(const Args& options) {
    Scenario s;
    std::map<std::string, Count*> fields{
        {"vip", &s.vip}, {"floor", &s.floor}, {"gm", &s.gm}, {"minutes", &s.minutes}, {"quick", &s.quick},
        {"meals", &s.meals}, {"makeup", &s.makeup}, {"buys", &s.buys}, {"regen", &s.regen},
        {"tasks", &s.tasks}, {"points", &s.points}, {"online", &s.online}, {"shakes", &s.shakes}, {"cap", &s.cap}};
    for (const auto& option : options) {
        const auto pos = option.find('=');
        const auto it = fields.find(option.substr(0, pos));
        if (it == fields.end()) throw std::invalid_argument("Unknown or repeated economy option: " + option);
        if (pos == std::string::npos || pos + 1 == option.size() ||
            option.find_first_not_of("0123456789", pos + 1) != std::string::npos)
            throw std::invalid_argument("Expected key=N: " + option);
        *it->second = integer(option.substr(pos + 1));
        fields.erase(it);
    }
    return s;
}

void limit(Count n, Count upper, const std::string& key) {
    if (n > upper) throw std::invalid_argument(key + " exceeds " + to_string(upper));
}

Row budget(const Rules& r, const Scenario& s, const std::string& name) {
    limit(s.vip, maxVip, "vip");
    limit(s.floor, maxFloor, "floor");
    if (s.gm < 1 || s.gm > 4) throw std::invalid_argument("Expected gm=1..4");
    if (!s.floor && (s.minutes || s.quick)) throw std::invalid_argument("AFK requires floor > 0");
    const auto& v = r.vips.at(static_cast<std::size_t>(s.vip));
    limit(s.quick, v.quick, "quick");
    limit(s.buys, v.buys, "buys");
    limit(s.shakes, v.shakes, "shakes");
    limit(s.tasks, r.taskLimit, "tasks");
    const auto totalMeals = add(s.meals, s.makeup);
    limit(totalMeals, mealSlots, "meals + makeup");
    // 输入保护线不是推测的服端限制。离线可跨日，在线只计一个日周期。
    limit(s.minutes, 7 * 24 * 60, "minutes");
    limit(s.online, 24 * 60, "online");
    limit(s.points, 10000, "points");
    limit(s.regen, 1000000, "regen");
    limit(s.cap, 1000000000, "cap");

    const auto buyCost = r.buyCost.at(static_cast<std::size_t>(s.buys));
    const auto makeupCost = multiply(s.makeup, r.makeupPrice);
    const auto mealPower = multiply(totalMeals, r.perMeal);
    const auto gross = add(add(mealPower, multiply(s.buys, r.perBuy)), s.regen);
    const auto dailyExp = multiply(s.tasks, r.daily.at(exp));
    const auto preview = earned(r.activity, s.points, exp);
    const auto activityExp = s.cap < 0 ? preview : std::min(preview, s.cap);
    const auto dailyGold = multiply(s.tasks, r.daily.at(gold));
    const auto onlineGold = earned(r.online, s.online, gold);
    const auto onlineStone = earned(r.online, s.online, stone);
    const auto shakes = static_cast<std::size_t>(s.shakes);
    const auto shakeGold = r.shakeGold.at(shakes);

    const auto& gains = r.floors.at(static_cast<std::size_t>(s.floor));
    const auto maxMinutes = multiply(r.hours.at(static_cast<std::size_t>(s.gm - 1)), 60);
    const auto segments = multiply(std::min(maxMinutes, s.minutes), 60) / r.interval;
    const auto quickCost = r.quickCost.at(static_cast<std::size_t>(s.quick));
    const auto quickSegments = multiply(s.quick, r.quickSegments);
    const auto allSegments = add(segments, quickSegments);
    const auto afkGold = multiply(segments, gains.at(gold));
    const auto oneQuickGold = s.quick ? multiply(r.quickSegments, gains.at(gold)) : 0;
    const auto quickGold = multiply(s.quick, oneQuickGold);
    // 快挂逐次向上取整；额外预览不进入基础金币，diamond 也不进入 18002。
    const auto scaled = multiply(oneQuickGold, v.profit);
    const auto extra = multiply(s.quick, scaled / 100 + (scaled % 100 != 0));
    const auto baseGold = add(add(dailyGold, onlineGold), add(shakeGold, add(afkGold, quickGold)));
    const auto afkStone = multiply(segments, gains.at(stone));
    const auto quickStone = multiply(quickSegments, gains.at(stone));
    const auto income = add(onlineStone, add(afkStone, quickStone));
    const auto cost = add(add(buyCost, makeupCost), quickCost);

    return {{"场景", name}, {"VIP", to_string(s.vip)}, {"界限层", to_string(s.floor)}, {"面板上限", to_string(v.panel)},
            {"餐数", to_string(s.meals)}, {"购体次数", to_string(s.buys)}, {"购体支出18002", to_string(buyCost)},
            {"补餐支出18002", to_string(makeupCost)}, {"毛体力", to_string(gross)}, {"日常次数", to_string(s.tasks)},
            {"日常经验", to_string(dailyExp)}, {"活跃分", to_string(s.points)}, {"活跃经验", to_string(activityExp)},
            {"经验合计", to_string(add(dailyExp, activityExp))}, {"在线金币", to_string(onlineGold)},
            {"日常金币", to_string(dailyGold)}, {"存钱罐次数", to_string(s.shakes)}, {"存钱罐金币", to_string(shakeGold)},
            {"存钱罐标价diamond", to_string(v.diamond.at(shakes))}, {"挂机段数", to_string(segments)},
            {"快挂次数", to_string(s.quick)}, {"快挂支出18002", to_string(quickCost)}, {"挂机金币", to_string(afkGold)},
            {"快挂金币", to_string(quickGold)}, {"快挂额外金币预览", to_string(extra)}, {"基础金币合计", to_string(baseGold)},
            {"攻击因子", to_string(multiply(allSegments, gains.at(attackFactor)))},
            {"防御因子", to_string(multiply(allSegments, gains.at(defenseFactor)))},
            {"收入18002", to_string(income)}, {"支出18002", to_string(cost)}, {"净额18002", to_string(income - cost)},
            {"GM", to_string(s.gm)}, {"挂机分钟", to_string(s.minutes)}, {"快挂段数", to_string(quickSegments)},
            {"补餐数", to_string(s.makeup)}, {"显式恢复", to_string(s.regen)}, {"在线分钟", to_string(s.online)},
            {"活跃经验剩余额度", s.cap < 0 ? "" : to_string(s.cap)}, {"活跃经验预览", to_string(preview)},
            {"在线18002", to_string(onlineStone)}, {"挂机18002", to_string(afkStone)}, {"快挂18002", to_string(quickStone)}};
}
} // namespace

Dataset economy(const fs::path& root, const Args& options) {
    const auto input = options.empty() ? Scenario{} : custom(options);
    const auto rules = loadRules(root / fs::u8path("00数据/明细"));
    Dataset result{{"场景", "VIP", "界限层", "面板上限", "餐数", "购体次数", "购体支出18002", "补餐支出18002", "毛体力",
                    "日常次数", "日常经验", "活跃分", "活跃经验", "经验合计", "在线金币", "日常金币", "存钱罐次数",
                    "存钱罐金币", "存钱罐标价diamond", "挂机段数", "快挂次数", "快挂支出18002", "挂机金币", "快挂金币",
                    "快挂额外金币预览", "基础金币合计", "攻击因子", "防御因子", "收入18002", "支出18002", "净额18002",
                    "GM", "挂机分钟", "快挂段数", "补餐数", "显式恢复", "在线分钟", "活跃经验剩余额度", "活跃经验预览",
                    "在线18002", "挂机18002", "快挂18002"}, {}};
    if (!options.empty()) {
        result.rows.push_back(budget(rules, input, "自定义"));
        return result;
    }
    for (Count vip = 0; vip <= maxVip; ++vip) {
        const auto& v = rules.vips.at(static_cast<std::size_t>(vip));
        Scenario s;
        s.vip = vip;
        s.meals = 2;
        s.tasks = 10;
        s.points = 160;
        s.online = 60;
        s.shakes = v.freeShakes;
        result.rows.push_back(budget(rules, s, "日常"));
        s.floor = 100;
        s.minutes = 12 * 60;
        s.quick = 1;
        result.rows.push_back(budget(rules, s, "挂机"));
        s.quick = v.quick;
        s.buys = v.buys;
        s.shakes = v.shakes;
        result.rows.push_back(budget(rules, s, "购满"));
    }
    return result;
}
} // namespace hy
