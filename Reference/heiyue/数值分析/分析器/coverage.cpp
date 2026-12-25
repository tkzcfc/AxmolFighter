#include "models.hpp"
#include "progression.hpp"

#include <algorithm>
#include <optional>
#include <stdexcept>

namespace hy {
namespace {
using Count = long long;
using Rounds = std::optional<Count>;
using std::to_string;

Count amount(const Row& row, const char* key) {
    const auto n = integer(row.at(key));
    if (n < 0) throw std::runtime_error(std::string("Negative resource amount: ") + key);
    return n;
}

// 缺口只扣一轮；轮数从原需求算。正需求而无收入时，不能用 0 轮表示。
struct Budget {
    Count need, supply;

    std::string shortage() const { return to_string(std::max(0LL, need - supply)); }

    Rounds rounds() const {
        if (!need) return 0;
        if (!supply) return std::nullopt;
        return need / supply + (need % supply != 0);
    }
};

Rounds both(Rounds a, Rounds b) {
    if (!a || !b) return std::nullopt;
    return std::max(*a, *b);
}

std::string display(Rounds n) {
    return n ? to_string(*n) : "";
}

Dataset gateCoverage(const fs::path& root, const Table& scenarios) {
    const auto gaps = loadProgression(root).gaps;
    Dataset data{{"场景", "VIP", "界限层", "起级", "终级", "关数", "体力", "升级经验", "关卡经验", "任务经验",
                  "差额", "毛体力", "体力缺口", "经验合计", "经验缺口", "补差轮数", "体力轮数"}, {}};
    data.rows.reserve(scenarios.size() * gaps.size());
    for (const auto& s : scenarios) {
        const auto stamina = amount(s, "毛体力");
        const auto exp = amount(s, "经验合计");
        for (const auto& gap : gaps) {
            const Budget energy{amount(gap, "体力"), stamina};
            // 保留原差额的符号。关卡和任务经验已扣除，毛体力不再折成刷关经验。
            const Budget experience{std::max(0LL, integer(gap.at("差额"))), exp};
            data.rows.push_back({{"场景", s.at("场景")}, {"VIP", s.at("VIP")}, {"界限层", s.at("界限层")},
                                 {"起级", gap.at("起级")}, {"终级", gap.at("终级")}, {"关数", gap.at("关数")},
                                 {"体力", gap.at("体力")}, {"升级经验", gap.at("升级经验")},
                                 {"关卡经验", gap.at("关卡经验")}, {"任务经验", gap.at("任务经验")},
                                 {"差额", gap.at("差额")}, {"毛体力", s.at("毛体力")}, {"体力缺口", energy.shortage()},
                                 {"经验合计", s.at("经验合计")}, {"经验缺口", experience.shortage()},
                                 {"补差轮数", display(experience.rounds())}, {"体力轮数", display(energy.rounds())}});
        }
    }
    return data;
}

Dataset upgradeCoverage(const fs::path& root, const Table& scenarios) {
    auto costs = investment(root).rows;
    costs.erase(std::remove_if(costs.begin(), costs.end(), [](const Row& r) {
        const auto level = amount(r, "目标级");
        if (r.at("系统") == "八件同步") return level < 1 || level > 380;
        if (r.at("系统") == "武装升级") return level < 2 || level > 280;
        return true;
    }), costs.end());

    Dataset data{{"场景", "VIP", "界限层", "系统", "目标级", "累计金币", "基础金币合计", "金币缺口", "金币轮数",
                  "累计攻击因子", "累计防御因子", "攻击因子", "防御因子", "攻击因子缺口", "防御因子缺口",
                  "攻击因子轮数", "防御因子轮数", "因子轮数", "已建模资源轮数", "累计突破装置", "累计强化突破石",
                  "所需武装阶", "历阶安装件数", "历阶全折基础材料件数"}, {}};
    data.rows.reserve(scenarios.size() * costs.size());
    Row blank;
    for (const auto& column : data.columns) blank.emplace(column, "");
    for (const auto& s : scenarios) {
        const auto gold = amount(s, "基础金币合计");
        const auto attack = amount(s, "攻击因子"), defense = amount(s, "防御因子");
        for (const auto& cost : costs) {
            auto& row = data.rows.emplace_back(blank);
            for (const auto key : {"场景", "VIP", "界限层", "基础金币合计"}) row.at(key) = s.at(key);
            for (const auto key : {"系统", "目标级", "累计金币"}) row.at(key) = cost.at(key);
            const Budget coins{amount(cost, "累计金币"), gold};
            row.at("金币缺口") = coins.shortage();
            auto modeled = coins.rounds();
            row.at("金币轮数") = display(modeled);
            // 突破、进阶材料只有需求，没有供给模型，不参与轮数合并。
            if (cost.at("系统") == "八件同步") {
                for (const auto key : {"累计攻击因子", "累计防御因子", "累计突破装置", "累计强化突破石"})
                    row.at(key) = cost.at(key);
                const Budget atk{amount(cost, "累计攻击因子"), attack};
                const Budget def{amount(cost, "累计防御因子"), defense};
                row.at("攻击因子") = s.at("攻击因子");
                row.at("防御因子") = s.at("防御因子");
                row.at("攻击因子缺口") = atk.shortage();
                row.at("防御因子缺口") = def.shortage();
                const auto a = atk.rounds(), d = def.rounds();
                row.at("攻击因子轮数") = display(a);
                row.at("防御因子轮数") = display(d);
                const auto factors = both(a, d);
                row.at("因子轮数") = display(factors);
                modeled = both(modeled, factors);
            } else {
                for (const auto key : {"所需武装阶", "历阶安装件数", "历阶全折基础材料件数"})
                    row.at(key) = cost.at(key);
            }
            row.at("已建模资源轮数") = display(modeled);
        }
    }
    return data;
}
} // namespace

Dataset coverage(const fs::path& root, const Dataset& ledger, bool gates) {
    return gates ? gateCoverage(root, ledger.rows) : upgradeCoverage(root, ledger.rows);
}
} // namespace hy
