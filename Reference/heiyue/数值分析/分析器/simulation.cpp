#include "models.hpp"
#include "progression.hpp"

#include <algorithm>
#include <array>
#include <limits>
#include <optional>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using Index = std::map<Count, Row>;
using std::to_string;

constexpr Count maxInput = 1000000000000LL;
constexpr Count expItem = 18003, walletItem = 18002;
constexpr std::array<Count, 5> milestoneDays{1, 3, 7, 15, 30};

void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}

Count add(Count a, Count b) {
    if (b < 0 || a > std::numeric_limits<Count>::max() - b)
        throw std::overflow_error("Simulation amount overflow");
    return a + b;
}

Count shortage(Count need, Count have) { return need > have ? need - have : 0; }

Count amount(const Row& row, const char* field) {
    const auto n = integer(row.at(field));
    require(n >= 0, std::string("Negative simulation value: ") + field);
    return n;
}

Count optionalAmount(const Row& row, const char* field) {
    return row.at(field).empty() ? 0 : amount(row, field);
}

Index indexed(const fs::path& dir, const char* name, const char* key = "id") {
    Index rows;
    for (auto& row : readCsv(dir / (std::string(name) + ".csv"))) {
        const auto id = amount(row, key);
        require(id == amount(row, "原行键") && rows.emplace(id, std::move(row)).second,
                std::string(name) + ": inconsistent or duplicate key " + to_string(id));
    }
    return rows;
}

struct Stats {
    Count attack, defense, hp;
};

struct Level {
    Count start, bar, fight;
    Stats standard;
};

std::vector<Level> loadLevels(const fs::path& dir) {
    const auto configs = indexed(dir, "world_config");
    const auto cap = intList(configs.at(223).at("value"));
    const auto exp = indexed(dir, "other_exp", "level");
    const auto standards = indexed(dir, "entity_fight_value");
    require(cap.size() == 1 && cap[0] > 0 && cap[0] <= static_cast<Count>(exp.size()), "Invalid client level cap");
    std::vector<Level> levels(1); // An invalid level-zero sentinel keeps raw keys and vector indices aligned.
    Count start = 0;
    for (Count key = 1; key <= cap[0]; ++key) {
        const auto& stats = standards.at(key);
        const auto bar = amount(exp.at(key), "exp");
        require(bar > 0, "Empty experience bar at level " + to_string(key));
        levels.push_back({start, bar, amount(stats, "fight_value"),
                          {amount(stats, "atk"), amount(stats, "def"), amount(stats, "hp")}});
        start = add(start, bar);
    }
    return levels;
}

enum class Unlock { Task = 1, Level = 2, Copy = 4 };

struct Gate {
    Unlock kind;
    Count key; // Task/copy key or required level, as selected by kind.
    std::size_t index; // Resolved route index for task and copy gates.
};

struct Copy {
    Count key, stage, level, stamina, xp, gold, recommendKey, recommendFight;
    std::vector<Gate> gates;
};

struct Task {
    Count key, level, xp, wallet;
    std::optional<std::size_t> objective;
};

struct Route {
    std::vector<Copy> copies;
    std::vector<Task> tasks;
};

std::vector<Count> taskChain(const Index& rows) {
    std::map<Count, Count> successor;
    for (const auto& [id, row] : rows) {
        if (amount(row, "task_type") != 1) continue;
        require(id > 0 && successor.emplace(amount(row, "task_open_prev_id"), id).second,
                "Invalid or forked main task chain at " + to_string(id));
    }
    std::vector<Count> chain;
    Count key = 0;
    for (;;) {
        const auto it = successor.find(key);
        if (it == successor.end()) break;
        require(chain.size() < successor.size(), "Cyclic main task chain");
        key = it->second;
        chain.push_back(key);
    }
    require(!chain.empty() && chain.size() == successor.size(), "Disconnected or cyclic main task chain");
    return chain;
}

std::optional<std::size_t> objective(const Row& row, const std::map<Count, std::size_t>& stages, Count key) {
    const auto special = amount(row, "task_param_special");
    if (amount(row, "end_type") != 3 || special < 109 || special > 111) return {};
    const auto& param = row.at("task_param");
    require(param.size() >= 4 && param.front() == '[' && param.back() == ']', "Invalid stage objective array");
    const auto pair = intList(param.substr(1, param.size() - 2));
    require(pair.size() == 2 && pair[1] == 1 && amount(row, "pass_count") == 1,
            "Invalid main stage objective for task " + to_string(key));
    const auto it = stages.find(pair[0]);
    require(it != stages.end(), "Main task objective outside normal route: " + to_string(key));
    return it->second;
}

Task readTask(const Row& row, const std::map<Count, std::size_t>& stages, Count key) {
    Task task{key, amount(row, "task_open_level"), 0, 0, objective(row, stages, key)};
    const auto items = intList(row.at("task_gift")), amounts = intList(row.at("task_gift_num"));
    require(!items.empty() && items.size() == amounts.size(), "Unpaired main task gifts: " + to_string(key));
    std::set<Count> tracked;
    for (std::size_t i = 0; i < items.size(); ++i) {
        require(items[i] >= 0 && amounts[i] >= 0, "Negative main task gift: " + to_string(key));
        if (items[i] != expItem && items[i] != walletItem) continue;
        require(tracked.insert(items[i]).second, "Duplicate tracked main task gift: " + to_string(key));
        (items[i] == expItem ? task.xp : task.wallet) = amounts[i];
    }
    return task;
}

Route loadRoute(const fs::path& root, const fs::path& dir) {
    const auto progression = loadProgression(root);
    const auto raw = indexed(dir, "other_task");
    const auto chain = taskChain(raw);
    std::map<Count, std::size_t> copyIndex, stageIndex, taskIndex;
    for (std::size_t i = 0; i < chain.size(); ++i) taskIndex.emplace(chain[i], i);
    Route route;
    std::size_t taskLimit = 0;
    for (const auto& row : progression.main) {
        const auto key = amount(row, "原键"), stage = amount(row, "stage_id");
        const auto level = std::max(optionalAmount(row, "系统开放等级"), optionalAmount(row, "难度开放等级"));
        Copy copy{key, stage, level, amount(row, "cost_strength"), amount(row, "exp"), amount(row, "coin"),
                  amount(row, "recommend_fighting"), amount(row, "推荐战力"), {}};
        const auto types = intList(row.at("unlock_type")), values = intList(row.at("unlock_value"));
        require(types.size() == values.size(), "Unpaired normal copy gates: " + to_string(key));
        for (std::size_t i = 0; i < types.size(); ++i) {
            const auto value = values[i];
            require(value > 0, "Invalid normal copy gate value for " + to_string(key));
            switch (types[i]) {
                case static_cast<Count>(Unlock::Task): {
                    const auto task = taskIndex.find(value);
                    require(task != taskIndex.end(), "Unknown normal copy task gate: " + to_string(value));
                    copy.gates.push_back({Unlock::Task, value, task->second});
                    taskLimit = std::max(taskLimit, task->second + 1);
                    break;
                }
                case static_cast<Count>(Unlock::Level):
                    copy.gates.push_back({Unlock::Level, value, 0});
                    break;
                case static_cast<Count>(Unlock::Copy): {
                    const auto prior = copyIndex.find(value);
                    require(prior != copyIndex.end(), "Copy prerequisite is not in the earlier normal route: " +
                                                      to_string(key) + " requires " + to_string(value));
                    copy.gates.push_back({Unlock::Copy, value, prior->second});
                    break;
                }
                default:
                    throw std::runtime_error("Unsupported normal copy gate type: " + to_string(types[i]));
            }
        }
        const auto index = route.copies.size();
        require(copyIndex.emplace(key, index).second && stageIndex.emplace(stage, index).second,
                "Duplicate normal copy or stage: " + to_string(key));
        route.copies.push_back(std::move(copy));
    }
    require(taskLimit && !route.copies.empty(), "Missing normal main route or task references");
    for (std::size_t i = 0; i < taskLimit; ++i)
        route.tasks.push_back(readTask(raw.at(chain[i]), stageIndex, chain[i]));
    require(route.tasks.back().objective.has_value(), "Last normal main task has no stage objective");
    return route;
}

enum Resource { Gold, AttackFactor, DefenseFactor, Device, Stone };
using Funds = std::array<Count, 5>;
constexpr std::array<const char*, 5> resources{"金币", "攻击因子", "防御因子", "突破装置", "强化突破石"};

struct Step {
    Funds cost;
    Stats gain;
};

std::vector<Step> loadSteps(const fs::path& root) {
    std::vector<Step> steps;
    for (const auto& row : investment(root).rows) {
        if (row.at("系统") != "八件同步") continue;
        require(amount(row, "目标级") == static_cast<Count>(steps.size()), "Discontinuous synchronized upgrade targets");
        steps.push_back({{amount(row, "本级金币"), amount(row, "本级攻击因子"), amount(row, "本级防御因子"),
                          amount(row, "本级突破装置"), amount(row, "本级强化突破石")},
                         {amount(row, "目标攻击"), amount(row, "目标防御"), amount(row, "目标生命")}});
        // The later investment rows assume an unverified final breach.
        if (row.at("边界") == "当前突破界面上限") break;
    }
    require(steps.size() == 381, "Unexpected synchronized upgrade boundary; expected +380");
    const auto& base = steps.front();
    require(base.cost == Funds{} && !base.gain.attack && !base.gain.defense && !base.gain.hp,
            "Nonzero synchronized upgrade baseline");
    return steps;
}

struct Options {
    Count days = 30, cap, extraXp = 0, devices = 0, stones = 0, wallet = 0;
    bool custom = false;
    Args economy;
};

Options parse(const Args& args, Count clientCap) {
    Options options{};
    options.cap = clientCap;
    std::map<std::string, Count*> fields{{"days", &options.days}, {"levelcap", &options.cap}, {"extraexp", &options.extraXp},
                                         {"devices", &options.devices}, {"stones", &options.stones}, {"wallet", &options.wallet}};
    std::set<std::string> seen;
    for (const auto& arg : args) {
        const auto eq = arg.find('=');
        const auto key = arg.substr(0, eq);
        if (eq == std::string::npos || !eq || eq + 1 == arg.size() ||
            arg.find_first_not_of("0123456789", eq + 1) != std::string::npos)
            throw std::invalid_argument("Expected key=N: " + arg);
        if (!seen.insert(key).second) throw std::invalid_argument("Repeated simulation option: " + key);
        if (key != "days") options.custom = true;
        const auto it = fields.find(key);
        if (it == fields.end()) {
            options.economy.push_back(arg);
            continue;
        }
        const auto n = integer(arg.substr(eq + 1));
        const Count low = key == "days" || key == "levelcap" ? 1 : 0;
        const Count high = key == "days" ? 365 : key == "levelcap" ? clientCap : maxInput;
        if (n < low || n > high)
            throw std::invalid_argument("Expected " + key + "=" + to_string(low) + ".." + to_string(high));
        *it->second = n;
    }
    return options;
}

struct Profile {
    Row ledger;
    Count devices, stones;
};

std::vector<Profile> profiles(const Dataset& ledgers, const Options& options) {
    if (options.custom) return {{ledgers.rows.at(0), options.devices, options.stones}};
    std::vector<Profile> result;
    for (const auto* name : {"仅主线", "日常", "挂机"}) {
        const auto found = std::find_if(ledgers.rows.begin(), ledgers.rows.end(), [&](const Row& row) {
            return row.at("场景") == name && row.at("VIP") == "0";
        });
        require(found != ledgers.rows.end(), "Missing VIP0 simulation budget");
        result.push_back({*found, 0, 0});
    }
    auto materials = result.back();
    materials.ledger.at("场景") = "挂机＋材料";
    materials.devices = 8; // Sensitivity input, not a configured source.
    result.push_back(std::move(materials));
    return result;
}

struct State {
    Count level = 1, xp = 0, stamina = 0, wallet = 0;
    std::size_t copies = 0, tasks = 0, automatic = 0, upgrade = 0;
    Funds funds{};
};

struct Day {
    Count discardedXp = 0, stageXp = 0, taskXp = 0, stageGold = 0, taskWallet = 0, staminaSpent = 0;
    Funds spent{};
};

void receiveXp(State& state, Day& day, Count xp, const std::vector<Level>& levels, Count cap) {
    const auto& max = levels.at(cap);
    const auto accepted = std::min(xp, add(max.start, max.bar) - state.xp);
    day.discardedXp = add(day.discardedXp, xp - accepted);
    state.xp = add(state.xp, accepted);
    while (state.level < cap && state.xp >= levels.at(state.level + 1).start) ++state.level;
}

bool taskAccepted(const Route& route, const State& state, std::size_t index) {
    return index < state.tasks || (index == state.tasks && state.level >= route.tasks.at(index).level);
}

void settleTasks(const Route& route, State& state, Day& day, const std::vector<Level>& levels, Count cap) {
    for (; state.tasks < route.tasks.size(); ++state.tasks) {
        const auto& task = route.tasks[state.tasks];
        if (!taskAccepted(route, state, state.tasks) || (task.objective && *task.objective >= state.copies)) break;
        if (!task.objective) ++state.automatic;
        day.taskXp = add(day.taskXp, task.xp);
        day.taskWallet = add(day.taskWallet, task.wallet);
        state.wallet = add(state.wallet, task.wallet);
        receiveXp(state, day, task.xp, levels, cap);
    }
}

void append(std::string& list, const std::string& value) {
    if (!list.empty()) list += '|';
    list += value;
}

struct Entry {
    Count level, levelShort = 0, xpShort = 0, staminaShort = 0, taskShort = 0, copyShort = 0;
    std::string tasks, missingTasks, copies, missingCopies, blockers;
};

Entry entry(const Copy& copy, const Route& route, const State& state, const std::vector<Level>& levels) {
    Entry result{};
    result.level = copy.level;
    for (const auto& gate : copy.gates) {
        switch (gate.kind) {
            case Unlock::Task:
                append(result.tasks, to_string(gate.key));
                if (!taskAccepted(route, state, gate.index)) {
                    append(result.missingTasks, to_string(gate.key));
                    ++result.taskShort;
                }
                break;
            case Unlock::Level:
                result.level = std::max(result.level, gate.key);
                break;
            case Unlock::Copy:
                append(result.copies, to_string(gate.key));
                if (gate.index >= state.copies) {
                    append(result.missingCopies, to_string(gate.key));
                    ++result.copyShort;
                }
                break;
        }
    }
    result.levelShort = shortage(result.level, state.level);
    if (result.levelShort && result.level < static_cast<Count>(levels.size()))
        result.xpShort = shortage(levels.at(result.level).start, state.xp);
    result.staminaShort = shortage(copy.stamina, state.stamina);
    if (result.levelShort) append(result.blockers, "等级");
    if (result.taskShort) append(result.blockers, "任务");
    if (result.copyShort) append(result.blockers, "前置副本");
    if (result.staminaShort) append(result.blockers, "体力");
    return result;
}

void clearMain(State& state, Day& day, const Route& route, const std::vector<Level>& levels, Count cap) {
    for (;;) {
        settleTasks(route, state, day, levels, cap);
        if (state.copies == route.copies.size()) break;
        const auto& copy = route.copies[state.copies];
        if (!entry(copy, route, state, levels).blockers.empty()) break;
        ++state.copies;
        state.stamina -= copy.stamina;
        day.staminaSpent = add(day.staminaSpent, copy.stamina);
        day.stageXp = add(day.stageXp, copy.xp);
        day.stageGold = add(day.stageGold, copy.gold);
        state.funds[Gold] = add(state.funds[Gold], copy.gold);
        receiveXp(state, day, copy.xp, levels, cap);
    }
}

Funds missing(const Funds& cost, const Funds& funds) {
    Funds result{};
    for (std::size_t i = 0; i < result.size(); ++i) result[i] = shortage(cost[i], funds[i]);
    return result;
}

void upgrade(State& state, Day& day, const std::vector<Step>& steps) {
    for (; state.upgrade + 1 < steps.size(); ++state.upgrade) {
        const auto& cost = steps[state.upgrade + 1].cost;
        if (missing(cost, state.funds) != Funds{}) break;
        for (std::size_t i = 0; i < cost.size(); ++i) {
            state.funds[i] -= cost[i];
            day.spent[i] = add(day.spent[i], cost[i]);
        }
    }
}

void put(Row& row, const std::string& key, Count value) { row[key] = to_string(value); }

void outputRoute(Row& row, const State& state, const Route& route, const std::vector<Level>& levels,
                 Count cap, Count afterMainStamina) {
    const bool finished = state.copies == route.copies.size();
    row["主线状态"] = finished ? "已完成" : "受阻";
    if (!finished) {
        const auto& copy = route.copies[state.copies];
        auto endOfMain = state;
        endOfMain.stamina = afterMainStamina;
        const auto gate = entry(copy, route, endOfMain, levels);
        put(row, "下关副本", copy.key);
        put(row, "下关stage_id", copy.stage);
        put(row, "下关推荐键", copy.recommendKey);
        put(row, "下关推荐战力", copy.recommendFight);
        row["下关阻塞"] = gate.blockers;
        put(row, "下关所需等级", gate.level);
        put(row, "下关差等级", gate.levelShort);
        if (!gate.levelShort || gate.level < static_cast<Count>(levels.size())) put(row, "下关差到级经验", gate.xpShort);
        put(row, "下关所需体力", copy.stamina);
        put(row, "下关差体力", gate.staminaShort);
        row["下关所需任务"] = gate.tasks;
        row["下关缺任务"] = gate.missingTasks;
        put(row, "下关缺任务数", gate.taskShort);
        row["下关所需前置副本"] = gate.copies;
        row["下关缺前置副本"] = gate.missingCopies;
        put(row, "下关缺前置副本数", gate.copyShort);
        put(row, "下关等级超上限", gate.level > cap);
    }
    if (state.tasks == route.tasks.size()) {
        row["当前任务状态"] = "已结束";
        return;
    }
    const auto& task = route.tasks[state.tasks];
    const auto levelShort = shortage(task.level, state.level);
    row["当前任务状态"] = taskAccepted(route, state, state.tasks) ? "已接取" : "未开放";
    put(row, "当前任务", task.key);
    put(row, "当前任务开放等级", task.level);
    put(row, "当前任务差等级", levelShort);
    if (!levelShort || task.level < static_cast<Count>(levels.size()))
        put(row, "当前任务差到级经验", levelShort ? shortage(levels.at(task.level).start, state.xp) : 0);
    put(row, "当前任务等级超上限", task.level > cap);
    if (task.objective) {
        const auto& target = route.copies[*task.objective];
        put(row, "当前任务目标副本", target.key);
        put(row, "当前任务目标stage_id", target.stage);
        put(row, "当前任务目标差次数", *task.objective >= state.copies);
    }
}

void outputDay(Row& row, const State& opening, const State& state, const Day& day, const Options& options,
               const Level& level, const Profile& profile, const std::vector<Step>& steps,
               Count number, Count afterMainStamina) {
    put(row, "天", number);
    put(row, "模拟天数", options.days);
    put(row, "等级上限", options.cap);
    put(row, "初始18002", options.wallet);
    put(row, "每日额外经验", options.extraXp);
    put(row, "每日突破装置", profile.devices);
    put(row, "每日强化突破石", profile.stones);
    put(row, "期初等级", opening.level);
    put(row, "期初累计经验", opening.xp);
    put(row, "期末等级", state.level);
    put(row, "期末本级经验", state.xp - level.start);
    put(row, "期末本级经验条", level.bar);
    put(row, "期末累计经验", state.xp);
    put(row, "关卡经验", day.stageXp);
    put(row, "任务经验", day.taskXp);
    put(row, "弃置经验", day.discardedXp);
    put(row, "期初体力", opening.stamina);
    put(row, "主线体力支出", day.staminaSpent);
    put(row, "主线后体力", afterMainStamina);
    put(row, "期末体力", state.stamina);
    put(row, "弃置体力", afterMainStamina - state.stamina);
    put(row, "期初18002", opening.wallet);
    put(row, "任务18002", day.taskWallet);
    put(row, "期末18002", state.wallet);
    put(row, "关卡金币", day.stageGold);
    put(row, "当日通关", static_cast<Count>(state.copies - opening.copies));
    put(row, "累计通关", static_cast<Count>(state.copies));
    put(row, "当日交任务", static_cast<Count>(state.tasks - opening.tasks));
    put(row, "累计交任务", static_cast<Count>(state.tasks));
    put(row, "当日假设自动任务", static_cast<Count>(state.automatic - opening.automatic));
    put(row, "累计假设自动任务", static_cast<Count>(state.automatic));
    put(row, "八件同步强化级", static_cast<Count>(state.upgrade));
    put(row, "当日同步强化步数", static_cast<Count>(state.upgrade - opening.upgrade));
    const bool upgradeDone = state.upgrade + 1 == steps.size();
    row["强化状态"] = upgradeDone ? "已达模拟上限" : "资源不足";
    Funds demand{}, deficit{};
    if (!upgradeDone) {
        put(row, "下步强化目标", static_cast<Count>(state.upgrade + 1));
        demand = steps[state.upgrade + 1].cost;
        deficit = missing(demand, state.funds);
    }
    for (std::size_t i = 0; i < resources.size(); ++i) {
        const std::string name = resources[i];
        put(row, "期初" + name, opening.funds[i]);
        put(row, "强化支出" + name, day.spent[i]);
        put(row, "期末" + name, state.funds[i]);
        if (!upgradeDone) {
            put(row, "下步所需" + name, demand[i]);
            put(row, "下步缺" + name, deficit[i]);
        }
    }
    put(row, "标准攻", level.standard.attack);
    put(row, "标准防", level.standard.defense);
    put(row, "标准生命", level.standard.hp);
    put(row, "标准战力", level.fight);
    const auto& gain = steps[state.upgrade].gain;
    put(row, "强化增攻", gain.attack);
    put(row, "强化增防", gain.defense);
    put(row, "强化增生命", gain.hp);
}

void simulate(Dataset& data, const Profile& profile, const Options& options, const Route& route,
              const std::vector<Level>& levels, const std::vector<Step>& steps, bool milestones) {
    const auto& ledger = profile.ledger;
    const auto& name = ledger.at("场景");
    const std::string label = name == "自定义" ? "custom" : name == "仅主线" ? "main-only" :
                              name == "日常" ? "daily" : name == "挂机" ? "AFK" : "AFK with materials";
    const auto cost = amount(ledger, "支出18002"), income = amount(ledger, "收入18002");
    const auto panel = amount(ledger, "面板上限"), gross = amount(ledger, "毛体力");
    const auto dailyXp = amount(ledger, "日常经验"), activityXp = amount(ledger, "活跃经验");
    const Funds funds{amount(ledger, "基础金币合计"), amount(ledger, "攻击因子"), amount(ledger, "防御因子"),
                      profile.devices, profile.stones};
    require(!amount(ledger, "存钱罐标价diamond"), "Simulation " + label + " day 1: diamond costs are outside the model");
    State state;
    state.wallet = options.wallet;
    for (Count number = 1; number <= options.days; ++number) {
        const auto opening = state;
        Day day;
        require(cost <= opening.wallet, "Simulation " + label + " day " + to_string(number) +
                ": insufficient opening 18002 (need " + to_string(cost) + ", have " + to_string(opening.wallet) + ")");
        // Purchasing uses only yesterday's close, before any sources of today's 18002.
        state.wallet = add(opening.wallet - cost, income);
        state.stamina = add(state.stamina, gross);
        for (std::size_t i = 0; i < funds.size(); ++i) state.funds[i] = add(state.funds[i], funds[i]);
        receiveXp(state, day, dailyXp, levels, options.cap);
        receiveXp(state, day, activityXp, levels, options.cap);
        receiveXp(state, day, options.extraXp, levels, options.cap);
        clearMain(state, day, route, levels, options.cap);
        const auto afterMainStamina = state.stamina;
        state.stamina = std::min(state.stamina, panel);
        upgrade(state, day, steps);
        if (milestones && std::find(milestoneDays.begin(), milestoneDays.end(), number) == milestoneDays.end()) continue;
        auto row = ledger;
        outputDay(row, opening, state, day, options, levels.at(state.level), profile, steps, number, afterMainStamina);
        outputRoute(row, state, route, levels, options.cap, afterMainStamina);
        for (const auto& key : data.columns) row.try_emplace(key, "");
        data.rows.push_back(std::move(row));
    }
}
} // namespace

Dataset simulation(const fs::path& root, bool milestones, const Args& args) try {
    const auto dir = root / fs::u8path("00数据/明细");
    const auto levels = loadLevels(dir);
    const auto options = parse(args, static_cast<Count>(levels.size()) - 1);
    auto ledgers = economy(root, options.custom && options.economy.empty() ? Args{"vip=0"} : options.economy);
    if (!options.custom) {
        auto mainOnly = economy(root, {"meals=2"}).rows.at(0);
        mainOnly.at("场景") = "仅主线";
        ledgers.rows.push_back(std::move(mainOnly));
    }
    const auto inputs = profiles(ledgers, options);
    const auto route = loadRoute(root, dir);
    const auto steps = loadSteps(root);
    Dataset result{std::move(ledgers.columns), {}};
    const Args columns{
        "天", "模拟天数", "等级上限", "初始18002", "每日额外经验", "每日突破装置", "每日强化突破石",
        "期初等级", "期初累计经验", "期末等级", "期末本级经验", "期末本级经验条", "期末累计经验", "关卡经验", "任务经验", "弃置经验",
        "期初体力", "主线体力支出", "主线后体力", "期末体力", "弃置体力", "期初18002", "任务18002", "期末18002", "关卡金币",
        "当日通关", "累计通关", "当日交任务", "累计交任务", "当日假设自动任务", "累计假设自动任务", "主线状态",
        "下关副本", "下关stage_id", "下关推荐键", "下关推荐战力", "下关阻塞", "下关所需等级", "下关差等级", "下关差到级经验",
        "下关等级超上限", "下关所需体力", "下关差体力", "下关所需任务", "下关缺任务", "下关缺任务数", "下关所需前置副本",
        "下关缺前置副本", "下关缺前置副本数", "当前任务状态", "当前任务", "当前任务开放等级", "当前任务差等级",
        "当前任务差到级经验", "当前任务等级超上限", "当前任务目标副本", "当前任务目标stage_id", "当前任务目标差次数",
        "八件同步强化级", "当日同步强化步数", "强化状态", "下步强化目标", "标准攻", "标准防", "标准生命", "标准战力",
        "强化增攻", "强化增防", "强化增生命"};
    result.columns.insert(result.columns.end(), columns.begin(), columns.end());
    for (const auto* resource : resources)
        for (const auto* prefix : {"期初", "强化支出", "期末", "下步所需", "下步缺"})
            result.columns.push_back(std::string(prefix) + resource);
    for (const auto& profile : inputs) simulate(result, profile, options, route, levels, steps, milestones);
    return result;
} catch (const std::out_of_range& error) {
    throw std::runtime_error(std::string("Missing simulation input or out-of-range value: ") + error.what());
}
} // namespace hy
