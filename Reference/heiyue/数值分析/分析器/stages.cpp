#include "analysis.hpp"

#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {

using Layout = std::vector<std::vector<std::string>>;

const std::string& label(const std::string& key)
{
    static const std::map<std::string, std::string> names = {
        {"cost_strength", "体力配置"}, {"exp", "经验"}, {"coin", "金币"},
        {"unlock_type", "解锁类型"}, {"unlock_value", "解锁值"}, {"recommend_fighting", "推荐键"},
        {"open_lv", "系统开放等级"}, {"monster_id", "样本怪物ID"}, {"boss_id", "Boss ID"},
    };
    const auto found = names.find(key);
    return found == names.end() ? key : found->second;
}

// 同组共有字段只报一次。空值不参与展示，但与已知的 0、[] 不相等。
void report(const Table& rows, const Layout& layout)
{
    Layout shared, varying;
    const Row& first = rows.front();
    for (const auto& line : layout) {
        shared.emplace_back();
        varying.emplace_back();
        for (const auto& key : line) {
            const bool same = std::all_of(rows.begin(), rows.end(), [&](const Row& row) {
                return row.at(key) == first.at(key);
            });
            (same ? shared : varying).back().push_back(key);
        }
    }

    auto print = [](const Row& row, const Layout& fields) {
        for (const auto& line : fields) {
            bool start = true;
            for (const auto& key : line) {
                const auto& value = row.at(key);
                if (value.empty() || (value == "[]" && (key == "生存参数秒" || key == "缺房" || key == "主线仅建模房")))
                    continue;
                std::cout << (start ? "  " : "  ·  ") << label(key) << '=' << value;
                start = false;
            }
            if (!start)
                std::cout << '\n';
        }
    };
    const bool hasDetails = std::any_of(varying.begin(), varying.end(), [](const auto& line) { return !line.empty(); });
    if (hasDetails)
        std::cout << "  共同配置：\n";
    print(first, shared);
    if (hasDetails) {
        std::cout << "  分行差异：\n";
        for (std::size_t i = 0; i < rows.size(); ++i) {
            std::cout << "  [" << i + 1 << ']';
            print(rows[i], varying);
        }
    }
}

void stageInfo(const Row& row)
{
    std::cout << "\n【03 关卡.csv】map_stage[" << row.at("stage_id") << "] 静态基线，起房 room_id="
              << row.at("room_id") << '\n';
    report({row}, {
        {"口径", "主线增级", "探索各档增级", "标识"},
        {"房间数", "房间集合", "缺房", "终房标志"},
        {"各房规则", "生存参数秒", "防守追加波数"},
        {"图必经房", "图可选房", "主线仅建模房"},
        {"图必经房敌HP", "图必经房敌标伤和"},
        {"并集出生位数", "并集敌方数", "并集清场检查数", "并集敌普通", "并集敌精英", "并集敌Boss"},
        {"并集已知最低等级", "并集已知最高等级", "并集未解敌数"},
        {"并集敌HP合计", "并集敌标准伤害合计", "并集敌单体最高标伤"},
        {"open_time", "stage_pass_time", "cost_strength", "exp", "coin", "skill_p"},
    });
    if (row.at("drop_type").size() + row.at("drop_id").size() <= 120)
        std::cout << "  掉落配置（按位置配对）：drop_type=" << row.at("drop_type")
                  << "  drop_id=" << row.at("drop_id") << '\n';
    else
        std::cout << "  掉落配置较长，见 03 关卡.csv 同键 drop_type、drop_id（按位置配对）。\n";
    if (row.at("房间数") == "0")
        std::cout << "  起房缺失，无法确定敌数与合计。\n";
    else {
        std::cout << "  房间集合是候选图，规则按位置对应，不是行走顺序。并集不等于必打量。\n";
        if (row.at("图必经房").empty())
            std::cout << "  未判定必经与可选房；实战等级、刷怪与胜负以各玩法为准。\n";
        if (!row.at("并集未解敌数").empty() && row.at("并集未解敌数") != "0")
            std::cout << "  存在未解敌位，基础血量或标伤合计未知，不补零。\n";
    }
}

void mapEntries(const Table& rows)
{
    const auto& first = rows.front();
    const auto& table = first.at("入口表");
    const auto& difficulty = first.at("难度档");
    std::cout << "\n【14 成长难度对照.csv】" << table << '[' << first.at("原键")
              << "]  难度档=" << (difficulty.empty() ? "空" : difficulty)
              << "（" << first.at("难度") << "）  " << rows.size() << " 行\n";
    report(rows, {
        {"入口名", "归属", "选关口径", "章节键", "章内序号"},
        {"关卡序号", "stage_id", "stage状态", "room_id", "add_level"},
        {"系统开放等级", "难度开放等级", "请求显示等级", "开放等级", "任务键", "任务开放等级"},
        {"unlock_type", "unlock_value", "recommend_fighting", "推荐战力", "战力口径"},
        {"直接级到级经验", "直接级标准战力", "推荐除直接级标准"},
        {"任务级到级经验", "任务级标准战力", "推荐除任务级标准"},
        {"标准HP", "标准攻", "标准防", "参照标伤"},
        {"首房来源表", "首房规则", "首房怪级原数组", "首房状态"},
        {"初始敌数", "追加波数", "首房敌数", "首房敌普通", "首房敌精英", "首房敌Boss", "首房敌级"},
        {"首房敌HP", "首房单敌最高标伤", "首房血量指数", "首房峰值标伤占比"},
        {"按直接级首房血量指数", "按直接级首房峰值标伤占比"},
        {"主线图必经房数", "主线图必经敌HP", "主线图必经血量指数"},
        {"样本波次", "样本来源房", "样本槽位", "monster_id", "样本名称", "样本类型", "样本AI"},
        {"样本实体HP倍率", "样本HP", "样本攻", "样本防", "样本标伤"},
        {"open_time", "stage_pass_time", "生存参数秒", "cost_strength", "exp", "coin", "skill_p"},
        {"入口来源", "关卡来源"},
    });
}

void specialEntries(const Table& rows)
{
    const auto& first = rows.front();
    std::cout << "\n【04 特殊副本·入口.csv】" << first.at("原表") << '[' << first.at("原键")
              << "]  " << rows.size() << " 行\n";
    report(rows, {
        {"玩法", "关卡", "难度", "层级", "口径"},
        {"关联键", "stage_id", "stage首房", "room_id"},
        {"本房原等级", "add_level", "覆盖等级", "等级规则", "本房固定等级"},
        {"怪物HP倍率", "系统ID", "open_lv", "解锁"},
        {"推荐", "战力表键", "推荐战力", "时限配置", "stage体力字段"},
        {"机制"}, {"奖励配置"}, {"消耗与次数", "次数表键"}, {"动态项"}, {"原表位置"},
    });
}

// 反查共享战场时，逐个保留奖励原键与门槛，不重复打印整份战场说明。
void rewardIndex(const Table& rows)
{
    const auto& first = rows.front();
    std::cout << "\n【04 特殊副本·入口.csv】" << first.at("原表") << "  " << first.at("关卡")
              << "  " << rows.size() << " 行（原键:层级，用 entry 查各档奖励）\n";
    report(rows, {{"玩法", "口径", "room_id", "本房原等级", "等级规则"},
                  {"系统ID", "open_lv", "解锁", "时限配置", "动态项"}});
    for (std::size_t i = 0; i < rows.size(); ++i) {
        std::cout << "  " << rows[i].at("原键") << ':' << rows[i].at("层级");
        if ((i + 1) % 6 == 0 || i + 1 == rows.size())
            std::cout << '\n';
    }
}

void guildEntries(const Table& rows)
{
    const auto& first = rows.front();
    std::cout << "\n【13 竞技公会·入口.csv】" << first.at("来源") << '[' << first.at("原键")
              << "]  " << rows.size() << " 行\n";
    report(rows, {
        {"系统", "口径", "stage_id", "room_id", "boss_id"},
        {"房间Boss等级", "add_level", "场景Boss等级", "HP倍率", "缓存预览HP", "场景基础HP复算"},
        {"伤害档", "公会伤害下限", "拍卖池条目数", "池数量合计"},
        {"来源行", "关卡行"}, {"房间行", "实体行"},
    });
    std::cout << "  进度、剩余血量和结算看回包。\n";
    if (!first.at("伤害档").empty())
        std::cout << "  伤害档不是独立战斗，拍卖池数量不代表实发。\n";
}

} // namespace

void stages(const fs::path& root, const Args& args)
{
    const bool byStage = !args.empty() && args[0] == "stage";
    std::string stageId;
    if (byStage) {
        long long id = 0;
        try {
            if (args.size() == 2)
                id = integer(args[1]);
        } catch (const std::invalid_argument& error) {
            throw std::runtime_error(error.what());
        }
        if (id <= 0)
            throw std::runtime_error("usage: stage ID (positive integer)");
        stageId = std::to_string(id);
    } else if (args.size() < 3 || args.size() > 5 || args[0] != "entry" ||
               args[1].empty() || args[2].empty()) {
        throw std::runtime_error("usage: entry TABLE KEY [DIFFICULTY [STAGE_INDEX]]");
    }

    const auto matches = [&](const Row& row, const std::string& source) {
        if (byStage)
            return row.at("stage_id") == stageId;
        if (row.at(source) != args[1])
            return false;
        if (args.size() > 3 && source != "入口表")
            throw std::runtime_error("difficulty and stage index filters apply only to 14 map entries");
        return row.at("原键") == args[2] && (args.size() < 4 || row.at("难度档") == args[3]) &&
               (args.size() < 5 || row.at("关卡序号") == args[4]);
    };

    using Groups = std::map<Args, Table>;
    Groups maps, specials, rewards, guilds;
    std::size_t count = 0;
    for (auto& row : readCsv(root / fs::u8path("14成长与难度/成长难度对照.csv"))) {
        if (matches(row, "入口表")) {
            maps[{row.at("入口表"), row.at("原键"), row.at("难度档")}].push_back(std::move(row));
            ++count;
        }
    }
    for (auto& row : readCsv(root / fs::u8path("04特殊副本/入口.csv"))) {
        if (matches(row, "原表")) {
            if (byStage && row.at("口径") == "共用战场/奖励档")
                rewards[{row.at("原表"), row.at("关卡")}].push_back(std::move(row));
            else
                specials[{row.at("原表"), row.at("原键")}].push_back(std::move(row));
            ++count;
        }
    }
    for (auto& row : readCsv(root / fs::u8path("13竞技公会/入口.csv"))) {
        if (matches(row, "来源")) {
            guilds[{row.at("来源"), row.at("原键")}].push_back(std::move(row));
            ++count;
        }
    }

    std::map<std::string, Row> stagesById;
    if (byStage || !maps.empty()) {
        for (auto& row : readCsv(root / fs::u8path("03关卡/关卡.csv")))
            stagesById.emplace(row.at("stage_id"), std::move(row));
    }
    if (byStage) {
        const auto found = stagesById.find(stageId);
        if (found != stagesById.end())
            stageInfo(found->second);
        else if (count != 0)
            std::cout << "关卡 " << stageId << "：03 缺表键，仅保留入口引用，敌情和收益未知。\n";
        else
            throw std::runtime_error("no stage or entry references found for ID " + stageId);
        if (count == 0)
            std::cout << "14、04、13 均未定位到入口，不代表关卡已废弃。\n";
    } else if (count == 0) {
        throw std::runtime_error("no matching entry for " + args[1] + "[" + args[2] + "] and given filters");
    }

    if (count != 0)
        std::cout << "\n入口匹配 " << count << " 行，含候选或配置档时不等于可挑战次数。\n";
    for (auto& group : maps) {
        for (auto& row : group.second) {
            const auto stage = stagesById.find(row.at("stage_id"));
            for (const auto* key : {"open_time", "生存参数秒"})
                row.emplace(key, stage == stagesById.end() ? "" : stage->second.at(key));
            row.emplace("入口来源", row.at("入口表") + ".lua:" + row.at("入口行"));
            row.emplace("关卡来源", row.at("stage行").empty() ? "" : "map_stage.lua:" + row.at("stage行"));
        }
        mapEntries(group.second);
    }
    if (!maps.empty()) {
        std::cout << "  推荐键不是角色等级门槛。首房含本房追加波；血量指数和标伤占比不是连击数或实扣血率。\n"
                     "  时间字段为配置（open_time、生存参数秒见 03），不统一作超时败。\n";
        const auto& table = maps.begin()->second.front().at("入口表");
        if (table == "map_copy_main")
            std::cout << "  主线图必经量已含首房；清怪看 open_time，生存可到时或清场，防守还要保护目标。\n";
        else if (table == "map_copy")
            std::cout << "  探索按请求档取增级和样本AI；关卡序号是配置槽，不是必经顺序。\n";
        else if (table == "map_activity_copy")
            std::cout << "  活动难度动态，首房另用职业公平模板，不按推荐生成玩家面板。\n";
    }
    for (const auto& group : specials)
        specialEntries(group.second);
    for (const auto& group : rewards)
        rewardIndex(group.second);
    for (const auto& group : guilds)
        guildEntries(group.second);
    std::cout << "\n本地配置不代表实际开放、战斗结果、扣费或发奖。未列值可能未知或不适用。\n";
}

} // namespace hy
