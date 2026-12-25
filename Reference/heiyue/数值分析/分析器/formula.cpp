#include "models.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Int = long long;
using std::to_string;
using Index = std::map<Int, Row>;

void check(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

Int get(const Row& row, const char* column) {
    return integer(row.at(column));
}

Index indexed(const fs::path& dir, const char* file) {
    Index result;
    for (auto& row : readCsv(dir / file)) {
        const Int key = get(row, "原行键");
        check(result.emplace(key, std::move(row)).second, "Duplicate formula input key");
    }
    return result;
}

std::string decimal(double value, int digits = 6) {
    std::ostringstream out;
    out << std::fixed << std::setprecision(digits) << value;
    auto s = out.str();
    s.erase(s.find_last_not_of('0') + 1);
    if (s.back() == '.') s.pop_back();
    return s == "-0" ? "0" : s;
}

// 大血量超过千亿，直接用 double 加上小数会吞掉末几位残差。
std::string pointValue(Int y, Int scale, double adjustment = 0) {
    constexpr Int unit = 1000000;
    const Int micro = y / scale * unit + std::llround((static_cast<double>(y % scale) / scale + adjustment) * unit);
    check(micro >= 0, "Negative fitted point");
    if (micro % unit == 0) return to_string(micro / unit);
    auto fraction = to_string(unit + micro % unit).substr(1);
    fraction.erase(fraction.find_last_not_of('0') + 1);
    return to_string(micro / unit) + "." + fraction;
}

struct Sample {
    Int y; // 实际值为 y/scale，DB 伤害在拟合前保留六位小数。
    Row checks;
};

// 每段内键连续。以段中点为原点，避免用很大的键与截距相消计算残差。
void fit(Dataset& out, bool segments, const std::string& curve, const std::string& scope,
         Int first, const std::vector<Sample>& points, Int scale = 1) {
    const Int n = static_cast<Int>(points.size());
    check(n >= 2, "Too few samples for a line");
    const Int last = first + n - 1;
    Int sum = 0, xy = 0, xx = 0;
    for (Int i = 0; i < n; ++i) {
        const Int x = 2 * i - (n - 1);
        sum += points[i].y;
        xy += x * points[i].y;
        xx += x * x;
    }
    const double slope = 2.0 * xy / xx / scale;
    const double intercept = static_cast<double>(sum) / n / scale - slope * (first + last) / 2;
    const Row common{{"曲线", curve}, {"起键", to_string(first)}, {"止键", to_string(last)}, {"口径", scope}};
    Int peakKey = first, anomalies = 0;
    double peak = 0, squares = 0;
    for (Int i = 0; i < n; ++i) {
        const Int x = 2 * i - (n - 1);
        const Int y = points[i].y;
        // 先扣除均值和回归项的整数部分，保留大数值下的微小取整误差。
        const double residual = (static_cast<double>(y - sum / n - x * (xy / xx)) -
            static_cast<double>(sum % n) / n - static_cast<double>(x * (xy % xx)) / xx) / scale;
        const double raw = static_cast<double>(y) / scale;
        const double error = std::round(std::abs(residual) * 1e6) / 1e6;
        const bool unusual = error > std::max(1.0, std::abs(raw) * 0.01);
        if (error > peak) {
            peakKey = first + i;
            peak = error;
        }
        anomalies += unusual;
        squares += residual * residual;
        if (segments) continue;
        Row row = common;
        row.insert({{"键", to_string(first + i)}, {"原值", pointValue(y, scale)}, {"拟合值", pointValue(y, scale, -residual)},
                    {"残差", decimal(residual)}, {"段首", i == 0 ? "1" : "0"}, {"异常", unusual ? "1" : "0"}});
        row.insert(points[i].checks.begin(), points[i].checks.end());
        for (const auto& column : out.columns) row.try_emplace(column);
        out.rows.push_back(std::move(row));
    }
    if (segments) {
        Row row = common;
        row.insert({{"点数", to_string(n)}, {"斜率", decimal(slope, 12)}, {"截距", decimal(intercept, 12)},
                    {"最大绝对误差", decimal(peak)}, {"最大误差键", to_string(peakKey)},
                    {"均方根误差", decimal(std::sqrt(squares / n))}, {"异常点数", to_string(anomalies)}});
        out.rows.push_back(std::move(row));
    }
}

void experience(Dataset& out, bool segments, const fs::path& dir, Int cap) {
    const auto exp = indexed(dir, "other_exp.csv");
    check(exp.size() == 240 && cap >= 11 && cap < 169, "Unexpected experience range");
    Int total = 0, first = 1;
    for (Int end : {9LL, cap, 170LL, 240LL}) {
        std::vector<Sample> samples;
        for (Int k = first; k <= end; ++k) {
            const auto& r = exp.at(k);
            const Int y = get(r, "exp");
            check(get(r, "level") == k && y > 0, "Invalid experience row");
            Row checks;
            if (k <= cap) {
                checks["到级累计经验"] = to_string(total);
                total += y;
            }
            if (k >= 10) {
                const Int rule = k <= 170 ? 1430 * (k - 8) : 99999999;
                checks["复算值"] = to_string(rule);
                checks["复算差"] = to_string(y - rule);
            }
            samples.push_back({y, std::move(checks)});
        }
        fit(out, segments, "经验条", end <= cap ? "角色等级内" : end <= 170 ? "上限外配置" : "继承默认值", first, samples);
        first = end + 1;
    }
}

void standards(Dataset& out, bool segments, const fs::path& dir, Int cap) {
    const auto fights = indexed(dir, "entity_fight_value.csv");
    check(fights.size() == 201, "Unexpected standard panel range");
    const std::pair<const char*, const char*> fields[] = {
        {"标准战力", "fight_value"}, {"标准攻", "atk"}, {"标准防", "def"}, {"标准生命", "hp"}};
    for (const auto& [curve, col] : fields) {
        for (Int end = 10; end <= 200; end += 10) {
            const Int first = end == 10 ? 0 : end - 9;
            std::vector<Sample> samples;
            for (Int k = first; k <= end; ++k) {
                const auto& r = fights.at(k);
                const Int y = get(r, col);
                check(get(r, "id") == k && y > 0, "Invalid standard panel");
                Row checks;
                if (std::string(col) == "fight_value") {
                    const Int base = get(r, "atk") + get(r, "def"), hp = get(r, "hp");
                    const Int rounded = base + (hp + 5) / 10, down = base + hp / 10;
                    checks = {{"复算值", to_string(rounded)}, {"复算差", to_string(y - rounded)},
                              {"向下取整", to_string(down)}, {"较向下取整差", to_string(y - down)}};
                }
                samples.push_back({y, std::move(checks)});
            }
            fit(out, segments, curve, end <= cap ? "标准表键" : "角色上限外标准键", first, samples);
        }
    }
}

void monsters(Dataset& out, bool segments, const fs::path& dir) {
    const auto attrs = indexed(dir, "entity_attribute.csv");
    const auto skill = indexed(dir, "skill_hurt.csv");
    check(skill.size() == 200, "Unexpected skill damage range");
    std::vector<Sample> hurt, bonus;
    for (Int k = 1; k <= 200; ++k) {
        hurt.push_back({get(skill.at(k), "hurt"), {}});
        bonus.push_back({get(skill.at(k), "monster_hurt"), {}});
    }
    fit(out, segments, "怪物血量加项", "skill_hurt.hurt", 1, hurt);
    fit(out, segments, "怪物标伤加项", "skill_hurt.monster_hurt", 1, bonus);

    constexpr Int base = 140000, precision = 100000;
    const auto& init = attrs.at(base);
    for (Int band = 1; band <= 20; ++band) {
        const auto& left = attrs.at(base + band - 1);
        const auto& right = attrs.at(base + band);
        const double hits = number(right.at("monster_hit_number")), player = number(right.at("player_hit_number"));
        const double elite = number(right.at("elite_hp_rate")), boss = number(right.at("boss_hp_rate"));
        check(hits > 0 && player > 0 && elite > 0 && boss > 0, "Invalid monster coefficient");
        const Int start = (band - 1) * 100;
        std::vector<Sample> hp, eliteHp, bossHp, dbDamage, damage;
        for (Int step = 1; step <= 100; ++step) {
            const Int level = start + step;
            // 对齐 03 的浮点顺序。插值乘法要独立舍入，不能与加法融合成 FMA。
            auto interpolate = [&](const char* col) {
                const double initial = number(init.at(col)), upper = number(right.at(col));
                if (step == 100) return initial + upper;
                const double lower = band == 1 ? 0.0 : number(left.at(col));
                const volatile double delta = (upper - lower) / 100 * step;
                return initial + lower + delta;
            };
            const Int h = get(skill.at((level + 9) / 10), "hurt");
            const Int extra = get(skill.at(std::max(1LL, level / 10)), "monster_hurt");
            // 类型倍率在取整之前，不能拿普通怪已取整的 HP 再乘。
            const double baseHp = (interpolate("base_damage") + h) * hits;
            hp.push_back({static_cast<Int>(std::floor(baseHp)), {}});
            eliteHp.push_back({static_cast<Int>(std::floor(baseHp * elite)), {}});
            bossHp.push_back({static_cast<Int>(std::floor(baseHp * boss)), {}});
            const double basic = interpolate("hp") / player;
            dbDamage.push_back({std::llround(basic * 1000000), {}});
            // 标伤取未格式化的 DB 值；正值的 modf 余量 >= 0.5 等价于 llround。
            damage.push_back({std::llround(basic * precision) + extra * precision, {}});
        }
        fit(out, segments, "怪物血量基准", "普通DB血量", start + 1, hp);
        fit(out, segments, "精英DB血量", "含类型倍率", start + 1, eliteHp);
        fit(out, segments, "BossDB血量", "含类型倍率", start + 1, bossHp);
        fit(out, segments, "普通DB基础伤害", "实体倍率和定点前", start + 1, dbDamage, 1000000);
        fit(out, segments, "怪物标伤", "普通怪实体倍率假定1", start + 1, damage, precision);
    }
}

void gold(Dataset& out, bool segments, const fs::path& root) {
    // 与逐级收益共用目标级和费用口径，基线不是一次升级。
    std::map<Int, Int> costs;
    for (const auto& step : upgrades(root))
        if (step.part == 1 && step.level > 0) costs.emplace(step.level, step.gold);
    check(costs.size() == 400, "Incomplete enhancement curve");
    Int first = 1;
    for (Int end = 20; end <= 400; end += 20) {
        std::vector<Sample> samples;
        for (Int k = first; k <= end; ++k) samples.push_back({costs.at(k), {}});
        fit(out, segments, "部位1金币", end <= 380 ? "单次升到目标级" : "界面上限外配置", first, samples);
        first = end + 1;
    }
}
} // namespace

Dataset formula(const fs::path& root, bool segments) try {
    Dataset result;
    if (segments)
        result.columns = {"曲线", "起键", "止键", "斜率", "截距", "最大绝对误差", "最大误差键", "均方根误差", "点数", "异常点数", "口径"};
    else
        result.columns = {"曲线", "键", "原值", "拟合值", "残差", "起键", "止键", "段首", "异常", "口径",
                          "复算值", "复算差", "向下取整", "较向下取整差", "到级累计经验"};
    const auto dir = root / fs::u8path("00数据/明细");
    const auto cap = intList(indexed(dir, "world_config.csv").at(223).at("value"));
    check(cap.size() == 1 && cap.front() % 10 == 0, "Invalid role level cap");
    experience(result, segments, dir, cap.front());
    standards(result, segments, dir, cap.front());
    monsters(result, segments, dir);
    gold(result, segments, root);
    return result;
} catch (const std::out_of_range&) {
    throw std::runtime_error("Missing formula input key or column");
} catch (const std::invalid_argument& error) {
    throw std::runtime_error(error.what());
}
} // namespace hy
