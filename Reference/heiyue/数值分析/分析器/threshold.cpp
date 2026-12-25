#include "threshold.hpp"

#include <algorithm>
#include <set>
#include <stdexcept>

namespace hy {

SupplyBound supplyBound(long long need, long long dailySupply, int days) {
    if (need < 0 || dailySupply < 0 || days <= 0)
        throw std::invalid_argument("Expected nonnegative demand and daily supply with positive days");
    if (need == 0) return {0, 0, 0};

    const auto ceilRatio = [need](long long divisor) {
        return need / divisor + (need % divisor != 0);
    };
    const auto minimum = ceilRatio(days);
    SupplyBound bound{minimum, std::max(0LL, minimum - dailySupply), std::nullopt};
    if (dailySupply > 0) bound.coverageDays = ceilRatio(dailySupply);
    return bound;
}

void thresholdCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "gates";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "gates" && mode != "upgrades" && mode != "combat")
            throw std::invalid_argument("Expected threshold [gates|upgrades|combat] [key=value ...]");
    }

    int days = 365;
    std::set<std::string> seen;
    Row filters;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0 || equal + 1 == it->size())
            throw std::invalid_argument("Expected threshold options as key=value");
        const auto key = it->substr(0, equal);
        const auto value = it->substr(equal + 1);
        if (!seen.insert(key).second) throw std::invalid_argument("Duplicate threshold option: " + key);
        const bool allowed = (key == "chapter" && mode != "upgrades") ||
                             (key == "grade" && mode == "upgrades") ||
                             ((key == "scene" || key == "days") && mode != "combat");
        if (!allowed) throw std::invalid_argument("threshold " + mode + " does not accept " + key);

        if (key == "scene") {
            filters.emplace("场景", value);
            continue;
        }
        if (value.front() < '1' || value.front() > '9')
            throw std::invalid_argument("Expected a positive decimal integer without leading zeros for " + key);
        const auto n = integer(value);
        if (key == "days") {
            if (n > 365) throw std::invalid_argument("Expected days in 1..365");
            days = static_cast<int>(n);
        } else if (key == "grade") {
            if (n > 380) throw std::invalid_argument("Expected grade in 1..380");
            filters.emplace("目标级", value);
        } else {
            filters.emplace("章", value);
        }
    }

    Dataset result;
    if (mode == "combat") {
        result = thresholdCombat(root);
    } else {
        const auto daily = simulation(root, false, {"days=" + std::to_string(days)});
        result = mode == "gates" ? thresholdGates(root, daily, days) : thresholdUpgrades(root, daily, days);
    }
    const auto excluded = [&](const Row& row) {
        for (const auto& [column, value] : filters)
            if (row.at(column) != value) return true;
        return false;
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No threshold rows matched the request");
    printDataset(result);
}

} // namespace hy
