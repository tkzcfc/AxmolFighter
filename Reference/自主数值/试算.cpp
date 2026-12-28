// C++17。只计算有效命中数和生存门槛，不模拟走位、冷却或通关时间。
#include <algorithm>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <string_view>
#include <system_error>

using Value = std::int64_t;

struct Parameters
{
    Value k, playerHp, playerAttack, playerDefense;
    Value guardHp, guardAttack, enemyDefense, bossHp, bossAttack;
    Value basic, thrust, shoulder, pole, guard, hammer;
    Value fist, ring, ringBThrust;
};

struct Field
{
    std::string_view name;
    Value Parameters::*member;
    Value low, high;
};

constexpr Field fields[] = {
    {"K", &Parameters::k, 1, 1000},
    {"玩家生命", &Parameters::playerHp, 1, 1000000},
    {"玩家攻击", &Parameters::playerAttack, 1, 10000},
    {"玩家防御", &Parameters::playerDefense, 0, 10000},
    {"守卫生命", &Parameters::guardHp, 1, 1000000},
    {"守卫攻击", &Parameters::guardAttack, 1, 10000},
    {"敌方防御", &Parameters::enemyDefense, 0, 10000},
    {"锤手生命", &Parameters::bossHp, 1, 1000000},
    {"锤手攻击", &Parameters::bossAttack, 1, 10000},
    {"普攻系数", &Parameters::basic, 1, 5000},
    {"点刺系数", &Parameters::thrust, 1, 5000},
    {"沉肩系数", &Parameters::shoulder, 1, 5000},
    {"探杆系数", &Parameters::pole, 1, 5000},
    {"守卫系数", &Parameters::guard, 1, 5000},
    {"锤手系数", &Parameters::hammer, 1, 5000},
    {"钉拳倍率", &Parameters::fist, 1, 5000},
    {"回响环倍率", &Parameters::ring, 1, 5000},
    {"乙组点刺倍率", &Parameters::ringBThrust, 1, 5000},
};

Parameters readParameters(const char* path)
{
    std::ifstream input(path, std::ios::binary);
    if (!input)
        throw std::runtime_error("Cannot open parameter file");
    std::string line;
    if (!std::getline(input, line) || line != "键,值")
        throw std::runtime_error("Line 1: expected UTF-8 header '键,值' without BOM and LF line endings");

    Parameters p{};
    for (const Field& field : fields)
        p.*field.member = -1; // 所有合法值非负，防御 0 不能当作缺项。
    int number = 1;
    while (std::getline(input, line))
    {
        const auto where = "Line " + std::to_string(++number) + ": ";
        const auto comma = line.find(',');
        if (comma == std::string::npos || line.find(',', comma + 1) != std::string::npos)
            throw std::runtime_error(where + "expected two columns");
        const auto key = line.substr(0, comma);
        const auto field = std::find_if(std::begin(fields), std::end(fields),
                                        [&](const Field& f) { return f.name == key; });
        if (field == std::end(fields))
            throw std::runtime_error(where + "unknown key: " + key);
        Value& value = p.*field->member;
        if (value != -1)
            throw std::runtime_error(where + "duplicate key: " + key);
        const char* first = line.data() + comma + 1;
        const char* end = line.data() + line.size();
        const auto parsed = std::from_chars(first, end, value);
        if (parsed.ec != std::errc{} || parsed.ptr != end || *first == '-')
            throw std::runtime_error(where + "expected unsigned decimal integer for " + key);
        if (value < field->low || value > field->high)
            throw std::runtime_error(where + "value out of range for " + key);
    }
    if (input.bad())
        throw std::runtime_error("Cannot read parameter file");
    for (const Field& field : fields)
        if (p.*field.member == -1)
            throw std::runtime_error("Missing key: " + std::string(field.name));
    return p;
}

// 取剩余生命截断前的单次有效伤害。参数上限下分子最大 2.5 × 10^14。
Value damage(Value attack, Value coefficient, Value multiplier, Value k, Value defense)
{
    return std::max<Value>(1, attack * coefficient * multiplier * k / (1000 * 1000 * (k + defense)));
}

Value hits(Value hp, Value amount)
{
    return (hp + amount - 1) / amount;
}

std::string survivableHammers(Value hp, Value hammer)
{
    return hp > 0 ? std::to_string((hp - 1) / hammer) : "无法进场";
}

void scenario(const std::string& label, const Parameters& p)
{
    const Value knife = damage(p.guardAttack, p.guard, 1000, p.k, p.playerDefense);
    const Value hammer = damage(p.bossAttack, p.hammer, 1000, p.k, p.playerDefense);
    struct Gear { const char* name; Value normal, thrust; bool splash; };
    const Gear gears[] = {{"钉拳", p.fist, p.fist, false}, {"回响环甲", p.ring, p.ring, true},
                          {"回响环乙", p.ring, p.ringBThrust, true}};
    for (const Gear& gear : gears)
    {
        struct Move { const char* name; Value coefficient, multiplier; };
        const Move moves[] = {{"普攻", p.basic, gear.normal}, {"点刺", p.thrust, gear.thrust},
                              {"沉肩", p.shoulder, gear.normal}, {"探杆", p.pole, gear.normal}};
        for (const Move& move : moves)
        {
            const Value d = damage(p.playerAttack, move.coefficient, move.multiplier, p.k, p.enemyDefense);
            // 分开时逐只向上取整；两守卫同血同防，相邻且全程波及时同时倒下。
            const Value one = hits(p.guardHp, d);
            const Value apart = 2 * one;
            const Value close = gear.splash ? one : apart;
            const Value boss = hits(p.bossHp, d);
            std::cout << label << ',' << p.k << ',' << p.playerHp << ',' << p.playerAttack << ','
                      << p.playerDefense << ',' << p.guardHp << ',' << p.guardAttack << ',' << p.guard << ','
                      << p.bossHp << ',' << p.bossAttack << ',' << p.hammer << ',' << p.enemyDefense << ','
                      << gear.name << ',' << move.name << ',' << move.coefficient << ',' << move.multiplier << ','
                      << d << ',' << close << ',' << apart << ',' << boss << ',' << close + boss << ','
                      << apart + boss << ',' << knife << ',' << hammer << ','
                      << survivableHammers(p.playerHp, hammer) << ','
                      << survivableHammers(p.playerHp - knife, hammer) << ','
                      << survivableHammers(p.playerHp - 2 * knife, hammer) << '\n';
        }
    }
}

int main(int argc, char** argv)
{
    if (argc != 2)
    {
        std::cerr << "Usage: trial <parameters.csv>\n";
        return 1;
    }
    try
    {
        const Parameters base = readParameters(argv[1]);
        std::cout << "场景,K,玩家生命,玩家攻击,玩家防御,守卫生命,守卫攻击,守卫系数,锤手生命,锤手攻击,锤手系数,敌方防御,"
                     "装备,招式,招式系数,装备倍率,主伤,双怪相邻命中数,双怪分开命中数,锤手命中数,全程相邻命中数,全程分开命中数,"
                     "守卫每刀伤害,锤手每锤伤害,满血可承受锤数,挨1刀后可承受锤数,挨2刀后可承受锤数\n";
        scenario("基准", base);
        for (const Field& field : fields)
        {
            if (field.member != &Parameters::playerAttack && field.member != &Parameters::enemyDefense &&
                field.member != &Parameters::playerDefense)
                continue;
            for (int delta : {-1, 1})
            {
                Parameters p = base;
                const Value value = (p.*field.member += delta);
                if (field.low <= value && value <= field.high)
                    scenario(std::string(field.name) + (delta < 0 ? "-1" : "+1"), p);
            }
        }
    }
    catch (const std::exception& e)
    {
        std::cerr << e.what() << '\n';
        return 1;
    }
    return 0;
}
