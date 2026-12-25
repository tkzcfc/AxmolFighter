#include "architecture.hpp"

#include <algorithm>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {

void architectureCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "anchors";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "anchors" && mode != "budgets" && mode != "replay")
            throw std::invalid_argument("Expected architecture [anchors|budgets|replay] [key=value ...]");
    }

    int days = architectureDefaultDays;
    std::set<std::string> seen;
    Row filters;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0 || equal + 1 == it->size())
            throw std::invalid_argument("Expected architecture options as key=value");
        const auto key = it->substr(0, equal);
        const auto value = it->substr(equal + 1);
        if (!seen.insert(key).second) throw std::invalid_argument("Duplicate architecture option: " + key);

        if (key == "chapter" || (key == "days" && mode != "anchors")) {
            if (value.front() == '0' || value.find_first_not_of("0123456789") != std::string::npos)
                throw std::invalid_argument("Invalid architecture integer for " + key + ": " + value);
            const auto n = integer(value);
            if (key == "chapter") {
                if (n > 37) throw std::invalid_argument("Expected chapter in 1..37");
                filters.emplace("章", value);
            } else {
                if (n > architectureHorizon)
                    throw std::invalid_argument("Expected days in 1.." + std::to_string(architectureHorizon));
                days = static_cast<int>(n);
            }
        } else if (key == "resource" && mode == "budgets") {
            if (std::none_of(architectureResources.begin(), architectureResources.end(),
                             [&](const auto& resource) { return value == resource.name; }))
                throw std::invalid_argument("Invalid architecture resource: " + value);
            filters.emplace("资源", value);
        } else if (key == "plan" && mode == "replay") {
            if (value != "仅终点" && value != "逐章")
                throw std::invalid_argument("Invalid architecture plan: " + value);
            filters.emplace("方案", value);
        } else {
            throw std::invalid_argument("architecture " + mode + " does not accept " + key);
        }
    }

    auto base = architectureBase(root);
    Dataset result;
    if (mode == "anchors") {
        result = std::move(base.anchors);
    } else {
        auto plan = architecturePlan(root, base, days);
        result = mode == "budgets" ? std::move(plan.budgets) : std::move(plan.replay);
    }
    const auto excluded = [&](const Row& row) {
        for (const auto& [column, value] : filters)
            if (row.at(column) != value) return true;
        return false;
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No architecture rows matched the request");
    printDataset(result);
}

} // namespace hy
