#include "sensitivity.hpp"

#include <algorithm>
#include <limits>
#include <stdexcept>

namespace hy {

long long sensitivityScale(long long base, int percent) {
    if (base < 0 || percent < 1 || percent > 150)
        throw std::invalid_argument("Expected a nonnegative base and sensitivity percent in 1..150");

    // 分开计算整百和余数，避免仅因中间乘积溢出而拒绝可表示的结果。
    const auto hundreds = base / 100;
    const auto extra = (base % 100) * percent / 100;
    if (hundreds > (std::numeric_limits<long long>::max() - extra) / percent)
        throw std::overflow_error("Sensitivity scale overflow");
    return hundreds * percent + extra;
}

void sensitivityCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "growth";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "growth" && mode != "upgrades" && mode != "combat")
            throw std::invalid_argument("Expected sensitivity [growth|upgrades|combat] [key=value ...]");
    }

    Row filters;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0 || equal + 1 == it->size())
            throw std::invalid_argument("Expected sensitivity options as key=value");
        const auto key = it->substr(0, equal);
        const auto value = it->substr(equal + 1);
        const char* column;
        if (key == "axis") column = "参数";
        else if (key == "value") column = "试算值";
        else if (key == "chapter" && mode != "upgrades") column = "章";
        else if (key == "grade" && mode == "upgrades") column = "目标级";
        else throw std::invalid_argument("sensitivity " + mode + " does not accept " + key);
        if (!filters.emplace(column, value).second)
            throw std::invalid_argument("Duplicate sensitivity option: " + key);
        if (key == "axis") continue;

        if (value.front() < '1' || value.front() > '9')
            throw std::invalid_argument("Expected a positive decimal integer without leading zeros for " + key);
        const auto n = integer(value);
        if (key == "chapter" && n > 37) throw std::invalid_argument("Expected chapter in 1..37");
        if (key == "grade" && n > 380) throw std::invalid_argument("Expected grade in 1..380");
    }

    Dataset result;
    if (mode == "growth") result = sensitivityGrowth(root);
    else if (mode == "upgrades") result = sensitivityUpgrades(root);
    else result = sensitivityCombat(root);

    const auto excluded = [&](const Row& row) {
        for (const auto& [column, value] : filters)
            if (row.at(column) != value) return true;
        return false;
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No sensitivity rows matched the request");
    printDataset(result);
}

} // namespace hy
