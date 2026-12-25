#include "coupling.hpp"

#include <algorithm>
#include <set>
#include <stdexcept>

namespace hy {

void couplingCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "joint";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "growth" && mode != "upgrades" && mode != "joint")
            throw std::invalid_argument("Expected coupling [growth|upgrades|joint] [key=value ...]");
    }

    int chapter = 37, grade = 201, days = 365;
    std::set<std::string> seen;
    Row filters;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0 || equal + 1 == it->size())
            throw std::invalid_argument("Expected coupling options as key=value");
        const auto key = it->substr(0, equal);
        const auto value = it->substr(equal + 1);
        if (!seen.insert(key).second) throw std::invalid_argument("Duplicate coupling option: " + key);
        if (value.find_first_not_of("0123456789") != std::string::npos ||
            (value.front() == '0' && (key != "stones" || value.size() != 1)))
            throw std::invalid_argument("Invalid coupling integer for " + key + ": " + value);
        const auto n = integer(value);
        const auto scenario = [&](const char* column, const auto& choices) {
            if (std::find(choices.begin(), choices.end(), n) == choices.end())
                throw std::invalid_argument("Invalid coupling option: " + *it);
            filters.emplace(column, value);
        };

        if (key == "chapter" && mode != "upgrades") {
            if (n > 37) throw std::invalid_argument("Expected chapter in 1..37");
            if (mode == "joint") chapter = static_cast<int>(n);
            else filters.emplace("章", value);
        } else if (key == "grade" && mode != "growth") {
            if (n > 380) throw std::invalid_argument("Expected grade in 1..380");
            if (mode == "joint") grade = static_cast<int>(n);
            else filters.emplace("目标级", value);
        } else if (key == "days" && mode == "joint") {
            if (n > 365) throw std::invalid_argument("Expected days in 1..365");
            days = static_cast<int>(n);
        } else if (key == "xp" && mode != "upgrades") {
            scenario("经验百分数", couplingXpRates);
        } else if (key == "stamina" && mode != "upgrades") {
            scenario("体力百分数", couplingStaminaRates);
        } else if ((key == "gold" || key == "factors") && mode != "growth") {
            scenario(key == "gold" ? "金币百分数" : "双因子百分数", couplingGoldFactorRates);
        } else if (key == "devices" && mode != "growth") {
            scenario("每日突破装置", couplingDailyDevices);
        } else if (key == "stones" && mode != "growth") {
            scenario("每日强化突破石", couplingDailyStones);
        } else {
            throw std::invalid_argument("coupling " + mode + " does not accept " + key);
        }
    }

    Dataset result;
    if (mode == "growth") result = couplingGrowth(root);
    else if (mode == "upgrades") result = couplingUpgrades(root);
    else result = couplingJoint(couplingGrowth(root), couplingUpgrades(root), chapter, grade, days);

    const auto excluded = [&](const Row& row) {
        for (const auto& [column, value] : filters)
            if (row.at(column) != value) return true;
        return false;
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No coupling rows matched the request");
    printDataset(result);
}

} // namespace hy
