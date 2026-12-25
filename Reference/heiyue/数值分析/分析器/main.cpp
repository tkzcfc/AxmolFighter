#include "models.hpp"
#include "architecture.hpp"
#include "bottleneck.hpp"
#include "coupling.hpp"
#include "dungeon.hpp"
#include "feature.hpp"
#include "profession.hpp"
#include "progression.hpp"
#include "sensitivity.hpp"
#include "threshold.hpp"

#include <iostream>
#include <stdexcept>

namespace {
namespace fs = std::filesystem;

void help() {
    std::cout << R"(用法：分析器 [--root PATH] [命令及参数]
默认从当前目录（数据根目录或仓库根目录）读取，未指定命令时运行 summary。

  summary                                  成长与难度概览
  report                                   仅向标准输出写入 HTML 报告
  formula [segments|points]                输出公式分段（默认）或逐点数据 CSV
  attribute                                输出属性分析 CSV
  investment                               输出投入分析 CSV
  models                                   输出数值模型 HTML 报告
  economy [ledger|gaps|costs] [键=值 ...]  输出资源账本（默认）、门槛缺口或消耗覆盖 CSV
  economy shop                             输出商店兑换 CSV，不接受参数
  simulation [daily|milestones] [键=值 ...]  输出假设成长推演逐日或里程碑 CSV
  flows                                    输出资源循环 HTML 报告
  simreport                                输出成长模拟 HTML 报告
  bottleneck [gates] [chapter=N]           输出主线门槛 CSV（默认模式）
  bottleneck arrivals [days=N] [scene=场景] [chapter=N]
                                           输出各场景主线门槛到达情况 CSV
  bottleneck stalls [days=N] [scene=场景] [kind=主线|强化]
                                           输出各场景主线或强化卡点 CSV
  bottlereport                             输出卡点分析 HTML 报告，不接受参数
  threshold [gates] [chapter=N] [scene=场景] [days=N]
                                           输出主线门槛分析 CSV（默认模式）
  threshold upgrades [grade=N] [scene=场景] [days=N]
                                           输出强化门槛分析 CSV
  threshold combat [chapter=N]             输出战斗门槛分析 CSV
  thresholdreport                          输出门槛分析 HTML 报告，不接受参数
  sensitivity [growth] [axis=中文参数] [value=N] [chapter=N]
                                           输出成长敏感性分析 CSV（默认模式）
  sensitivity upgrades [axis=中文参数] [value=N] [grade=N]
                                           输出强化敏感性分析 CSV
  sensitivity combat [axis=中文参数] [value=N] [chapter=N]
                                           输出战斗敏感性分析 CSV
  sensitivityreport                        输出敏感性分析 HTML 报告，不接受参数
  coupling growth [chapter=N] [xp=N] [stamina=N]
                                           输出成长资源组合 CSV
  coupling upgrades [grade=N] [gold=N] [factors=N] [devices=N] [stones=N]
                                           输出强化资源组合 CSV
  coupling [joint] [chapter=N] [grade=N] [days=N] [资源筛选 ...]
                                           输出成长与强化联合达标 CSV（默认模式）
  couplingreport                           输出资源耦合分析 HTML 报告，不接受参数
  architecture [anchors] [chapter=N]       输出章节基准锚点 CSV（默认模式）
  architecture budgets [days=N] [chapter=N] [resource=资源]
                                           输出逐章资源预算 CSV
  architecture replay [days=N] [chapter=N] [plan=方案]
                                           输出预算方案回放 CSV
  architecturereport                       输出数值架构分析 HTML 报告，不接受参数
  dungeon [entries|waves|boss] [键=值 ...] 输出静态路线或 05 Boss 预算 CSV
  dungeonreport                            输出副本模拟与攻防预算 HTML 报告
  profession [careers|changes|skills|paths] [job=N] [leaf=N]
                                           输出职业、转职替换、技能或路径 CSV
  profreport                               输出职业分析 HTML 报告，不接受参数
  feature [paths|systems|links] [键=值 ...] 输出功能路径、系统路由或配置关联 CSV
  featurereport                            输出功能入口 HTML 报告，不接受参数
  level N [TO]                             查询等级或等级区间
  chapter N                                查询普通主线章节
  gaps                                     查看相邻直接等级门槛间的经验供给和缺口
  compare 原键A 原键B                      对比两关普通主线的门槛和静态压力（B÷A）
  pressure [TOP]                           对比同推荐战力的关卡压力
  explore [原键]                           对比探索难度
  stage ID                                 按关卡键查询
  entry 表名 原键 [难度档 [关卡序号]]      按副本入口查询
  battle [样本名 [窗口百分数 [预留中值首击数 [每技能段命中次数]]]]
                                           复算实战样本
  stats 相对CSV路径 字段 [字段=值 ...]     统计数值，单列空值和非数字数量
  query 相对CSV路径 [字段=值 ...]          输出全部匹配行，保持原列序
  help / -h / --help                       显示帮助

economy 的 ledger、gaps、costs 支持以下键，省略模式时默认为 ledger：
vip floor gm minutes quick meals makeup buys regen tasks points online shakes cap
未指定键时输出全部档位；指定任一键时从零起算，其中 gm 默认为 1，cap 默认不截断。

simulation 默认 daily，days=1..365（默认 30）；只设 days 仍输出四个预设。
其余键会改为一个零资源起算的自定义场景，支持上述 economy 键和以下键：
levelcap（1 到客户端上限），extraexp、devices、stones（每日到账），wallet（初始 18002）。
extraexp、devices、stones、wallet 均为 0..1000000000000；cap 仅作用于活跃经验。

bottleneck 各模式仅接受上列参数。days=1..365（默认 365），chapter 为正整数。
chapter、scene、kind 分别精确匹配“章”“场景”“类别”。数字只接受无符号、无前导零的
ASCII 十进制整数；键不可重复，无匹配时报错。

threshold 各模式仅接受上列参数。days=1..365（默认 365），grade=1..380，chapter 为正整数。
chapter、scene、grade 分别精确匹配“章”“场景”“目标级”。数字只接受无符号、无前导零的
ASCII 十进制整数；键不可重复，无匹配时报错。

sensitivity 观察期固定为 365 天，各模式仅接受上列筛选条件：
growth：每日经验、每日体力按基准的 10%、50%、90%、110%、150% 试算，向下取整。
upgrades：每日金币、攻击因子、防御因子、双因子、突破装置按基准的 50%、90%、110%、150%
试算，向下取整；强化突破石按每日 1、2、4、8 个试算。
combat：参照攻、参照防、参照生命、敌方血量、探针倍率按基准的 50%、90%、110%、150% 试算。
axis、value、chapter、grade 分别精确匹配“参数”“试算值”“章”“目标级”。value 填实际试算输入，
仅敌方血量和探针倍率填百分数整数（如 110 表示 110%）。chapter=1..37，grade=1..380。
数字只接受无符号、无前导零的 ASCII 十进制正整数；键不可重复，无匹配时报错。

coupling 的 growth 按章（chapter=1..37）、经验百分数（xp=50|100|110|150）、体力百分数
（stamina=5|10|50|100）精确筛选。upgrades 按目标级（grade=1..380）、金币百分数
（gold=50|100|150）、双因子百分数（factors=50|100|150）、每日突破装置（devices=1|8）和
每日强化突破石（stones=0|1）精确筛选。
joint 每次只计算一对目标，默认 chapter=37、grade=201；可用上述六个资源参数筛选组合。
仅 joint 接受 days=1..365（默认 365），用于判断是否按期达标，不截断观察期。
数字只接受无符号、无前导零的 ASCII 十进制整数，仅 stones 可为 0；键不可重复，无匹配时报错。

architecture 各模式均可用 chapter=1..37 精确筛选“章”，筛选不改变整条曲线。
仅 budgets 和 replay 接受 days=1..365（默认 186），表示 37-1 的目标周期。
各章目标日 = ceil(基准章首日 × days / 末章基准日)，即向上取整。
budgets 可用 resource=经验|体力|金币|攻击因子|防御因子|突破装置|强化突破石 精确筛选“资源”。
replay 可用 plan=仅终点|逐章 精确筛选“方案”。数字只接受无符号、无前导零的 ASCII 十进制
正整数；键不可重复，无匹配时报错。

dungeon 默认 entries；这是静态配置预算，不是战斗回放或通关概率。输出窗口 window=1..100（默认 65%），每技能段命中 hits=0..1000（默认 1），
预留受击 reserve=0..1000000（默认 0）。entries/waves 默认用推荐键对应的标准面板；
level=1..150 可改用指定标准面板键，不是玩家等级。
table=表名 id=正整数 tier=1..3 slot=正整数 分别精确匹配入口表、原键、难度档、关卡序号；
tier= 匹配空难度档。数字只接受无符号十进制整数，键不可重复。
boss 固定读取 05实战 的 14 个样本、31 份人物面板，拒绝 level、table、id、tier、slot 等入口筛选条件；level 仅替换 entries/waves 的标准面板键，不是玩家等级。dungeonreport 不接受参数。

profession 默认 careers，可省略模式直接指定 job。careers、changes 的 job 精确匹配“转职”；
careers 不接受 leaf，changes 的 leaf 匹配“原叶”或“替换叶”。
skills、paths 的 job 和 leaf 分别精确匹配“职业”和“叶”，筛选转职时不包含基础职业树。
筛选值仅接受无符号、无前导零的 ASCII 十进制正整数；键不可重复，无匹配时报错。

feature 默认 paths。各模式可用 id=系统ID 精确筛选（无符号、无前导零的 ASCII 十进制正整数），
q=非空文本 匹配任一输出字段中的子串。paths 另支持 kind=入口类型、evidence=证据级别、
path=路径ID（M/A/P/D/N/Y/G 加三位数字）；links 另支持 source=来源表（不带 .csv）。
除 q 外均为精确匹配，所有条件须同时满足；键不可重复，无匹配时报错。

stats、query 的路径相对于数据根目录，仅接受目录内的 .csv 文件。条件须全部精确匹配，字段= 匹配空值。
)";
}

fs::path dataRoot(fs::path path) {
    if (!fs::is_directory(path)) throw std::invalid_argument("Not a directory: " + path.u8string());
    const auto nested = path / fs::u8path("Reference/heiyue/数值分析");
    if (!fs::is_directory(path / fs::u8path("00数据")) && fs::is_directory(nested)) return nested;
    return path;
}
} // namespace

int main(int argc, char* argv[]) {
    try {
        hy::Args args;
        fs::path path = ".";
        bool hasRoot = false;
        for (int i = 1; i < argc; ++i) {
            const std::string arg = argv[i];
            if (arg == "--root") {
                if (hasRoot || ++i == argc) throw std::invalid_argument("Expected one --root PATH");
                path = fs::u8path(argv[i]);
                hasRoot = true;
            } else {
                args.push_back(arg);
            }
        }
        if (args.empty()) args.emplace_back("summary");
        const auto& cmd = args.front();
        if (cmd == "help" || cmd == "--help" || cmd == "-h") {
            help();
            return 0;
        }
        const auto root = dataRoot(path);
        if (cmd == "report") {
            if (args.size() != 1) throw std::runtime_error("Expected report without arguments");
            hy::report(hy::loadProgression(root));
        } else if (cmd == "bottleneck") {
            hy::bottleneckCommand(root, args);
        } else if (cmd == "bottlereport") {
            if (args.size() != 1) throw std::invalid_argument("Expected bottlereport without arguments");
            hy::bottleneckReport(root);
        } else if (cmd == "threshold") {
            hy::thresholdCommand(root, args);
        } else if (cmd == "thresholdreport") {
            if (args.size() != 1) throw std::invalid_argument("Expected thresholdreport without arguments");
            hy::thresholdReport(root);
        } else if (cmd == "sensitivity") {
            hy::sensitivityCommand(root, args);
        } else if (cmd == "sensitivityreport") {
            if (args.size() != 1) throw std::invalid_argument("Expected sensitivityreport without arguments");
            hy::sensitivityReport(root);
        } else if (cmd == "coupling") {
            hy::couplingCommand(root, args);
        } else if (cmd == "couplingreport") {
            if (args.size() != 1) throw std::invalid_argument("Expected couplingreport without arguments");
            hy::couplingReport(root);
        } else if (cmd == "architecture") {
            hy::architectureCommand(root, args);
        } else if (cmd == "architecturereport") {
            if (args.size() != 1) throw std::invalid_argument("Expected architecturereport without arguments");
            hy::architectureReport(root);
        } else if (cmd == "dungeon") {
            hy::dungeonCommand(root, args);
        } else if (cmd == "dungeonreport") {
            if (args.size() != 1) throw std::invalid_argument("Expected dungeonreport without arguments");
            hy::dungeonReport(root);
        } else if (cmd == "profession") {
            hy::professionCommand(root, args);
        } else if (cmd == "profreport") {
            if (args.size() != 1) throw std::invalid_argument("Expected profreport without arguments");
            hy::professionReport(root);
        } else if (cmd == "feature") {
            hy::featureCommand(root, args);
        } else if (cmd == "featurereport") {
            if (args.size() != 1) throw std::invalid_argument("Expected featurereport without arguments");
            hy::featureReport(hy::featureData(root));
        } else if (cmd == "formula") {
            if (args.size() > 2 || (args.size() == 2 && args[1] != "segments" && args[1] != "points"))
                throw std::invalid_argument("Expected formula [segments|points]");
            hy::printDataset(hy::formula(root, args.size() == 1 || args[1] == "segments"));
        } else if (cmd == "economy") {
            auto first = args.begin() + 1;
            std::string mode = "ledger";
            if (first != args.end() && first->find('=') == std::string::npos) {
                mode = *first++;
                if (mode == "shop") {
                    if (first != args.end()) throw std::invalid_argument("Expected economy shop without arguments");
                    hy::printDataset(hy::exchange(root));
                    return 0;
                }
                if (mode != "ledger" && mode != "gaps" && mode != "costs")
                    throw std::invalid_argument("Expected economy [ledger|gaps|costs] [key=value ...] or economy shop");
            }
            const auto ledger = hy::economy(root, hy::Args(first, args.end()));
            if (mode == "ledger") hy::printDataset(ledger);
            else hy::printDataset(hy::coverage(root, ledger, mode == "gaps"));
        } else if (cmd == "simulation") {
            auto first = args.begin() + 1;
            bool milestones = false;
            if (first != args.end() && first->find('=') == std::string::npos) {
                const auto& mode = *first++;
                if (mode != "daily" && mode != "milestones")
                    throw std::invalid_argument("Expected simulation [daily|milestones] [key=N ...]");
                milestones = mode == "milestones";
            }
            hy::printDataset(hy::simulation(root, milestones, hy::Args(first, args.end())));
        } else if (cmd == "attribute" || cmd == "investment" || cmd == "models" || cmd == "flows" ||
                   cmd == "simreport") {
            if (args.size() != 1) throw std::invalid_argument("Expected " + cmd + " without arguments");
            if (cmd == "models") hy::modelReport(root);
            else if (cmd == "flows") hy::flowReport(root);
            else if (cmd == "simreport") hy::simulationReport(root);
            else if (cmd == "attribute") hy::printDataset(hy::attribute(root));
            else hy::printDataset(hy::investment(root));
        } else if (cmd == "summary" || cmd == "level" || cmd == "chapter" || cmd == "pressure" ||
                   cmd == "explore" || cmd == "gaps" || cmd == "compare")
            hy::growth(root, args);
        else if (cmd == "stage" || cmd == "entry") hy::stages(root, args);
        else if (cmd == "battle") hy::combat(root, args);
        else if (cmd == "stats") hy::stats(root, args);
        else if (cmd == "query") hy::query(root, args);
        else throw std::invalid_argument("Unknown command: " + cmd + " (use --help)");
    } catch (const std::exception& error) {
        std::cerr << "Error: " << error.what() << '\n';
        return 1;
    }
    return 0;
}
