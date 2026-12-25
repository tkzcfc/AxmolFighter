#include "progression.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Int = long long;
using Rows = std::vector<const Row*>;
constexpr Int levelCap = 150;

void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}

Int argument(const std::string& text) {
    require(!text.empty() && text.find_first_not_of("0123456789") == std::string::npos,
            "Expected a positive integer");
    Int value = integer(text);
    require(value > 0, "Expected a positive integer");
    return value;
}

const std::string& field(const Row& row, const char* name) {
    const auto& value = row.at(name);
    if (value.empty()) throw std::runtime_error(std::string("Missing growth field: ") + name);
    return value;
}

Int count(const Row& row, const char* name) {
    return integer(field(row, name));
}

double positive(const Row& row, const char* name) {
    double value = number(field(row, name));
    require(std::isfinite(value) && value > 0, "Expected a positive growth metric");
    return value;
}

std::string fixed(double value, int digits = 2) {
    std::ostringstream out;
    out << std::fixed << std::setprecision(digits) << value;
    return out.str();
}

double median(std::vector<double> values) {
    require(!values.empty(), "No samples for median");
    std::sort(values.begin(), values.end());
    return (values[(values.size() - 1) / 2] + values[values.size() / 2]) / 2;
}

// 这里只读明细里的扁平数字数组和关卡的规则枚举，不拆含自由文本的数组。
Args arrayItems(const std::string& text) {
    require(text.size() >= 2 && text.front() == '[' && text.back() == ']', "Invalid array");
    Args result;
    if (text == "[]") return result;
    std::size_t start = 1;
    for (;;) {
        auto end = text.find_first_of(",]", start);
        require(end != std::string::npos && end > start, "Invalid array item");
        result.push_back(text.substr(start, end - start));
        if (end == text.size() - 1) return result;
        require(text[end] == ',', "Invalid array separator");
        start = end + 1;
    }
}

void levels(const fs::path& root, const Table& main, Int from, Int to) {
    const auto table = readCsv(root / fs::u8path("01成长/等级战力对照.csv"));
    std::map<Int, const Row*> byLevel;
    for (const auto& r : table)
        require(byLevel.emplace(count(r, "键"), &r).second, "Duplicate level");
    std::map<Int, Rows> recommended, gates;
    for (const auto& r : main) {
        recommended[count(r, "recommend_fighting")].push_back(&r);
        if (!r.at("开放等级").empty()) gates[count(r, "开放等级")].push_back(&r);
    }
    const Row& a = *byLevel.at(from);
    const Row& b = *byLevel.at(to);
    if (from != to) {
        Int gain = count(b, "战力") - count(a, "战力");
        std::cout << "刚到 " << from << "→" << to << " 级需要经验 "
                  << count(b, "到级累计经验") - count(a, "到级累计经验") << "；标准战力 "
                  << count(a, "战力") << "→" << count(b, "战力") << "，增加 " << gain
                  << "（" << fixed(100.0 * gain / positive(a, "战力")) << "%）\n";
    }
    std::cout << "等级｜到级累计 / 本级条｜标准战力（较前键）｜快捷新增 / 累计｜系统ID｜解锁奖励ID｜普通主线同推荐键｜直接等级条件\n";
    for (Int lv = from; lv <= to; ++lv) {
        const auto& r = *byLevel.at(lv);
        const auto& copies = recommended[lv];
        const auto& ids = r.at("新增系统ID");
        const auto& gifts = r.at("解锁奖励ID");
        require((count(r, "快捷新增数") == 0) == ids.empty(), "Inconsistent system unlocks");
        require(count(r, "普通主线推荐关数") == static_cast<Int>(copies.size()), "Inconsistent level recommendations");
        std::cout << lv << "｜" << count(r, "到级累计经验") << " / " << count(r, "本级经验条")
                  << (lv == levelCap ? "（满条不再升级）" : "") << "｜" << count(r, "战力") << "（+"
                  << count(r, "较前键增量") << "，+" << field(r, "增幅百分数") << "%）｜"
                  << count(r, "快捷新增数") << " / " << count(r, "等级累计满足数") << "｜"
                  << (ids.empty() ? "—" : ids) << "｜" << (gifts.empty() ? "—" : gifts) << "｜" << copies.size() << "关";
        for (auto copy : copies) std::cout << ' ' << count(*copy, "原键");
        std::cout << "｜";
        if (gates[lv].empty()) std::cout << "—";
        for (auto gate : gates[lv]) std::cout << count(*gate, "原键") << "（推荐 " << count(*gate, "推荐战力") << "）";
        std::cout << '\n';
    }
    std::cout << "快捷仅看等级；同推荐键不代表到级解锁，标准战力不是玩家实值。\n";
}

struct Conditions { std::string level, task, previous; };

Conditions conditions(const Row& r) {
    auto types = arrayItems(field(r, "unlock_type")), values = arrayItems(field(r, "unlock_value"));
    require(!types.empty() && types.size() == values.size(), "Invalid unlock conditions");
    std::string prev;
    for (std::size_t i = 0; i < types.size(); ++i) {
        if (types[i] == "4" || types[i] == "5") prev += (prev.empty() ? "" : ",") + values[i];
        if (types[i] == "1") require(values[i] == field(r, "任务键"), "Missing task condition");
        if (types[i] == "2") require(values[i] == field(r, "开放等级"), "Missing level condition");
    }
    const auto& gate = r.at("开放等级");
    const auto& task = r.at("任务键");
    return {gate.empty() ? "—" : gate, task.empty() ? "—" : task + "@" + field(r, "任务开放等级"),
            prev.empty() ? "—" : prev};
}

void explainPressure() {
    std::cout << "— 表示本关未明示；任务开放不等于完成，推荐不是门槛。H/G 为首房/必经敌HP÷推荐档参照标伤，"
                 "必经含首房，不可相加；D 为首房单敌最高标伤÷标准HP。静态比较，不预测实战。\n";
}

void chapter(const Progression& data, Int id) {
    const auto& chapters = data.chapters;
    auto it = std::find_if(chapters.begin(), chapters.end(), [id](const Row& r) { return count(r, "章") == id; });
    require(it != chapters.end(), "Unknown normal main chapter");
    Int need = count(*it, "到任务级累计经验"), prior = count(*it, "此前各关一次展示经验");
    Int tasks = count(*it, "主线依赖链前置任务经验");
    std::cout << "普通主线第 " << id << " 章，首关任务 " << count(*it, "首关条件1任务") << " 开放级 "
              << count(*it, "任务开放级") << "，首推荐 / 任务级标准 = " << count(*it, "首推荐战力") << '/'
              << count(*it, "任务级标准战力") << " = " << fixed(positive(*it, "首推荐战力") / positive(*it, "任务级标准战力"), 5)
              << "\n章前经验缺口（到任务级 − 此前各关一次 − 前置任务）= " << need << " − " << prior << " − " << tasks
              << " = " << need - prior - tasks << "（负数为账面盈余）\n"
              << "副本 / stage｜直接等级｜任务@开放级｜前置关｜推荐键:战力｜怪级｜首房规则/敌数 HP H D｜必经房数 HP G\n";
    for (const auto& r : data.main) {
        if (count(r, "章节键") != id) continue;
        auto [gate, task, prev] = conditions(r);
        std::cout << count(r, "原键") << " / " << count(r, "stage_id") << "｜" << gate << "｜" << task << "｜" << prev
                  << "｜" << count(r, "recommend_fighting") << ':' << count(r, "推荐战力") << "｜" << count(r, "首房敌级")
                  << "｜" << field(r, "首房规则") << '/' << count(r, "首房敌数") << ' ' << field(r, "首房敌HP")
                  << ' ' << fixed(positive(r, "首房血量指数")) << ' ' << fixed(100 * positive(r, "首房峰值标伤占比"))
                  << "%｜" << count(r, "主线图必经房数") << ' ' << field(r, "主线图必经敌HP") << ' '
                  << fixed(positive(r, "主线图必经血量指数")) << '\n';
    }
    explainPressure();
}

void gaps(const Table& intervals) {
    std::cout << "普通主线相邻直接等级条件：" << intervals.size() << " 段，计起点关、不计终点关，每关一次。\n"
                 "副本区间｜等级｜关数｜体力｜升级经验｜关卡经验 + 前置任务增量｜合计覆盖｜差额｜标准战力倍数｜推荐战力倍数\n";
    const Row* largest = &intervals.front();
    Int totalNeed = 0, totalStages = 0, totalTasks = 0;
    for (const auto& r : intervals) {
        const Int stages = count(r, "关卡经验"), tasks = count(r, "任务经验");
        const Int need = count(r, "升级经验"), gap = count(r, "差额");
        totalNeed += need;
        totalStages += stages;
        totalTasks += tasks;
        if (gap > count(*largest, "差额")) largest = &r;
        std::cout << count(r, "起点") << "→" << count(r, "终点") << "｜" << count(r, "起级") << "→" << count(r, "终级")
                  << "｜" << count(r, "关数") << "｜" << count(r, "体力") << "｜" << need << "｜" << stages << " + " << tasks
                  << "｜" << fixed(100.0 * (stages + tasks) / need) << "%｜" << gap
                  << "｜" << fixed(positive(r, "终标准") / positive(r, "起标准"), 3)
                  << "｜" << fixed(positive(r, "终推荐") / positive(r, "起推荐"), 3) << '\n';
    }
    const Int supply = totalStages + totalTasks;
    std::cout << "区间合计（" << count(intervals.front(), "起级") << "→" << count(intervals.back(), "终级")
              << " 级）：升级需 " << totalNeed << "，关卡 " << totalStages << " + 任务 " << totalTasks << " = " << supply
              << "，差额 " << totalNeed - supply << "，总量覆盖率 " << fixed(100.0 * supply / totalNeed)
              << "%（非全主线到 " << levelCap << " 级口径）。\n";
    if (count(*largest, "差额") > 0)
        std::cout << "最大经验缺口：" << count(*largest, "起点") << "→" << count(*largest, "终点") << "，"
                  << count(*largest, "差额") << "。\n";
    else std::cout << "各段均无账面经验缺口。\n";
    std::cout << "差额 = 升级经验 − 关卡经验 − 前置任务链经验增量，负数为盈余。倍数为终点÷起点；账面预算和标准、推荐值不代表实际到账或玩家战力。\n";
}

void compare(const Table& main, Int keyA, Int keyB) {
    auto find = [&](Int key) -> const Row& {
        auto it = std::find_if(main.begin(), main.end(), [key](const Row& r) { return count(r, "原键") == key; });
        require(it != main.end(), "Unknown normal main key: " + std::to_string(key));
        return *it;
    };
    const Row& a = find(keyA);
    const Row& b = find(keyB);
    auto describe = [](char label, const Row& r) {
        auto [level, task, prev] = conditions(r);
        std::cout << label << " 普通主线 " << count(r, "章节键") << '-' << count(r, "章内序号") << "（原键 "
                  << count(r, "原键") << "，stage " << count(r, "stage_id") << "）：直接等级 " << level
                  << "，任务@开放级 " << task << "，前置关 " << prev << "，推荐键 " << count(r, "recommend_fighting")
                  << "\n  首房" << field(r, "首房规则") << "，怪级 " << count(r, "首房敌级") << "，初始 " << count(r, "初始敌数")
                  << " 敌，追加 " << count(r, "追加波数") << " 波，共 " << count(r, "首房敌数") << " 敌（Boss "
                  << count(r, "首房敌Boss") << "），图必经 " << count(r, "主线图必经房数") << " 房\n";
    };
    describe('A', a);
    describe('B', b);
    std::cout << "指标｜A｜B｜B÷A\n";
    auto metric = [&](const char* label, const char* col, bool percent = false) {
        double x = positive(a, col), y = positive(b, col);
        std::cout << label << "｜" << (percent ? fixed(100 * x) + "%" : field(a, col))
                  << "｜" << (percent ? fixed(100 * y) + "%" : field(b, col)) << "｜" << fixed(y / x, 4) << " 倍\n";
    };
    metric("推荐战力", "推荐战力");
    metric("首房敌HP", "首房敌HP");
    metric("图必经敌HP", "主线图必经敌HP");
    metric("首房血量指数 H", "首房血量指数");
    metric("必经血量指数 G", "主线图必经血量指数");
    metric("首房峰值标伤占比 D", "首房峰值标伤占比", true);
    explainPressure();
}

void pressure(const fs::path& root, const Table& main, Int top) {
    const auto stages = readCsv(root / fs::u8path("03关卡/关卡.csv"));
    std::map<Int, const Row*> byStage;
    for (const auto& s : stages)
        require(byStage.emplace(count(s, "stage_id"), &s).second, "Duplicate stage");
    std::map<Int, Rows> groups;
    Int eligible = 0;
    for (const auto& r : main) {
        const auto& s = *byStage.at(count(r, "stage_id"));
        if (field(s, "图可选房") != "[]") continue;
        auto rules = arrayItems(field(s, "各房规则"));
        require(!rules.empty(), "Missing stage rules");
        if (!std::all_of(rules.begin(), rules.end(), [](const auto& rule) { return rule == "\"清怪\""; })) continue;
        require(positive(s, "图必经房敌HP") == positive(r, "主线图必经敌HP"), "Inconsistent mandatory HP");
        groups[count(r, "推荐战力")].push_back(&r);
        ++eligible;
    }
    struct Spread { double ratio; const Row* low; const Row* high; };
    std::vector<Spread> ranking;
    std::vector<double> ratios;
    auto hp = [](const Row* r) { return positive(*r, "主线图必经敌HP"); };
    for (const auto& [power, rows] : groups) {
        if (rows.size() < 2) continue;
        auto [lo, hi] = std::minmax_element(rows.begin(), rows.end(), [&](auto a, auto b) { return hp(a) < hp(b); });
        double ratio = hp(*hi) / hp(*lo);
        ranking.push_back({ratio, *lo, *hi});
        ratios.push_back(ratio);
    }
    std::stable_sort(ranking.begin(), ranking.end(), [](auto a, auto b) { return a.ratio > b.ratio; });
    std::cout << "普通主线静态图（无可选房且全清怪）：" << eligible << " 关 / " << groups.size() << " 推荐档，"
              << ranking.size() << " 个多关档必经敌HP最高/最低中位数 " << fixed(median(ratios), 3) << "，"
              << std::count_if(ratios.begin(), ratios.end(), [](double v) { return v >= 2; }) << " 档 ≥2 倍；非实战难度。\n";
    if (!top) return;
    std::cout << "推荐键:战力｜最高/最低｜最低副本(stage) HP → 最高副本(stage) HP\n";
    for (const auto& item : ranking) {
        if (top-- == 0) break;
        std::cout << count(*item.low, "recommend_fighting") << ':' << count(*item.low, "推荐战力") << "｜"
                  << fixed(item.ratio, 7) << "｜";
        for (auto r : {item.low, item.high})
            std::cout << (r == item.low ? "" : " → ") << count(*r, "原键") << '(' << count(*r, "stage_id") << ") " << field(*r, "主线图必经敌HP");
        std::cout << '\n';
    }
}

struct Node { const Row* normal = nullptr; const Row* hell = nullptr; };
using Nodes = std::vector<Node>;

void exploreStats(const Nodes& nodes) {
    std::cout << nodes.size() << " 对，倍率中位数";
    for (auto col : {"推荐战力", "首房敌HP", "首房血量指数", "首房峰值标伤占比"}) {
        std::vector<double> ratios;
        for (auto [a, b] : nodes) ratios.push_back(positive(*b, col) / positive(*a, col));
        std::cout << ' ' << fixed(median(ratios), 3);
    }
    std::cout << "；H 上升 " << std::count_if(nodes.begin(), nodes.end(), [](Node n) {
        return positive(*n.hell, "首房血量指数") > positive(*n.normal, "首房血量指数");
    }) << " 对，样本AI变化 " << std::count_if(nodes.begin(), nodes.end(), [](Node n) {
        return count(*n.hell, "样本AI") != count(*n.normal, "样本AI");
    }) << " 对\n";
}

void explore(const Table& data, Int key, bool brief) {
    std::map<std::pair<Int, Int>, Node> pairs;
    for (const auto& r : data) {
        if (field(r, "入口表") != "map_copy" || field(r, "选关口径") == "仅配置") continue;
        Int tier = count(r, "难度档");
        if (tier != 1 && tier != 3) continue;
        auto& pair = pairs[{count(r, "原键"), count(r, "关卡序号")}];
        auto& slot = tier == 1 ? pair.normal : pair.hell;
        require(!slot, "Duplicate exploration tier");
        slot = &r;
    }
    std::map<Int, Nodes> maps;
    Nodes all;
    for (const auto& [pos, pair] : pairs) {
        auto [a, b] = pair;
        require(a && b, "Incomplete exploration pair");
        for (auto col : {"stage_id", "room_id", "首房敌数", "monster_id", "样本波次", "样本槽位"})
            require(field(*a, col) == field(*b, col), "Mismatched exploration node");
        maps[pos.first].push_back(pair);
        all.push_back(pair);
    }
    require(!all.empty() && (!key || maps.count(key)), "Unknown regular exploration map");
    std::cout << "常规探索 D1→D3，同节点先相除（推荐战力、首房敌HP、换面板H、D）\n";
    if (!brief) {
        for (const auto& [id, nodes] : maps) {
            if (key && key != id) continue;
            auto [first, last] = nodes.front();
            std::cout << "原键 " << id << ' ' << field(*first, "入口名") << " 推荐键 " << count(*first, "recommend_fighting")
                      << "→" << count(*last, "recommend_fighting") << "：";
            exploreStats(nodes);
            if (!key) continue;
            std::cout << "槽 / stage｜怪级｜推荐战力｜首房敌HP｜H｜D｜样本AI\n";
            for (auto [a, b] : nodes) {
                std::cout << count(*a, "关卡序号") << " / " << count(*a, "stage_id");
                for (auto col : {"首房敌级", "推荐战力", "首房敌HP"})
                    std::cout << "｜" << field(*a, col) << "→" << field(*b, col);
                std::cout << "｜" << fixed(positive(*a, "首房血量指数")) << "→" << fixed(positive(*b, "首房血量指数"))
                          << "｜" << fixed(100 * positive(*a, "首房峰值标伤占比")) << "%→" << fixed(100 * positive(*b, "首房峰值标伤占比"))
                          << "%｜" << count(*a, "样本AI") << "→" << count(*b, "样本AI") << '\n';
            }
        }
    }
    std::cout << "全部 " << maps.size() << " 图：";
    exploreStats(all);
    if (!brief) std::cout << "H 为首房敌HP÷本档参照标伤，D 为单敌最高标伤÷本档标准HP。样本AI只比较ID，静态倍率不是实战难度。\n";
}

Int taskExperience(const fs::path& root) {
    constexpr Int roleExp = 18003;
    Int total = 0;
    for (const auto& r : readCsv(root / fs::u8path("00数据/明细/other_task.csv"))) {
        if (count(r, "task_type") != 1) continue;
        auto ids = arrayItems(field(r, "task_gift")), amounts = arrayItems(field(r, "task_gift_num"));
        require(ids.size() == amounts.size(), "Mismatched task rewards");
        for (std::size_t i = 0; i < ids.size(); ++i)
            if (integer(ids[i]) == roleExp) total += integer(amounts[i]);
    }
    return total;
}

void summary(const fs::path& root, const Progression& progression, const Table& data) {
    const auto& main = progression.main;
    const auto table = readCsv(root / fs::u8path("01成长/等级战力对照.csv"));
    auto cap = std::find_if(table.begin(), table.end(), [](const Row& r) { return count(r, "键") == levelCap; });
    require(cap != table.end(), "Missing max level");
    Int exp = count(*cap, "到级累计经验");
    require(exp > 0, "Invalid max level experience");
    Int stages = 0, gates = 0, tasksOnly = 0;
    double maxRatio = 0;
    Int peak = 0;
    for (const auto& copy : main) {
        stages += count(copy, "exp");
        if (!copy.at("开放等级").empty()) {
            ++gates;
            double ratio = positive(copy, "推荐除直接级标准");
            if (ratio > maxRatio) {
                maxRatio = ratio;
                peak = count(copy, "原键");
            }
        } else if (!copy.at("任务开放等级").empty()) ++tasksOnly;
    }
    Int tasks = taskExperience(root);
    std::cout << "成长：刚到 " << levelCap << " 级需 " << exp << " 经验，填满 " << exp + count(*cap, "本级经验条")
              << "；同键标准战力 " << count(*cap, "战力") << "。\n普通主线 " << progression.chapters.size() << " 章 " << main.size()
              << " 关：各关一次展示经验 " << stages << " + 全部主线任务 " << tasks << " = " << stages + tasks
              << "，占到级经验 " << fixed(100.0 * (stages + tasks) / exp) << "%（账面预算，非到账）。\n"
              << "直接等级条件 " << gates << " 关，仅任务级 " << tasksOnly << " 关；推荐/直接级标准最高 " << peak
              << " 关 " << fixed(maxRatio, 3) << " 倍。任务开放不等于完成，推荐不是门槛。\n";
    pressure(root, main, 0);
    explore(data, 0, true);
}
} // namespace

void growth(const fs::path& root, const Args& args) try {
    require(!args.empty(), "Missing growth command");
    const auto& cmd = args.front();
    require(((cmd == "summary" || cmd == "gaps") && args.size() == 1) || (cmd == "compare" && args.size() == 3) ||
            (cmd == "level" && (args.size() == 2 || args.size() == 3)) ||
            (cmd == "chapter" && args.size() == 2) || ((cmd == "pressure" || cmd == "explore") && args.size() <= 2),
            "Expected summary, level N [TO], chapter N, gaps, compare A B, pressure [TOP] or explore [KEY]");
    Int value = args.size() > 1 ? argument(args[1]) : 0;
    Int end = args.size() > 2 ? argument(args[2]) : value;
    if (cmd == "level") require(value <= end && end <= levelCap, "Expected 1 <= N <= TO <= 150");
    if (cmd == "explore") return explore(detail::readDifficulty(root), value, false);
    if (cmd == "summary") {
        const auto data = detail::readDifficulty(root);
        return summary(root, detail::buildProgression(root, data), data);
    }
    const auto data = loadProgression(root);
    if (cmd == "level") levels(root, data.main, value, end);
    else if (cmd == "chapter") chapter(data, value);
    else if (cmd == "gaps") gaps(data.gaps);
    else if (cmd == "compare") compare(data.main, value, end);
    else pressure(root, data.main, value ? value : 10);
} catch (const std::invalid_argument& error) {
    throw std::runtime_error(error.what());
} catch (const std::out_of_range&) {
    throw std::runtime_error("Missing growth column, level or stage, or number out of range");
}
} // namespace hy
