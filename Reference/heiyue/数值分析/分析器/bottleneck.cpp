#include "bottleneck.hpp"

#include <algorithm>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {

void bottleneckCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "gates";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "gates" && mode != "arrivals" && mode != "stalls")
            throw std::invalid_argument("Expected bottleneck [gates|arrivals|stalls] [key=value ...]");
    }

    int days = 365;
    std::set<std::string> seen;
    Row filters;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0 || equal + 1 == it->size())
            throw std::invalid_argument("Expected bottleneck options as key=value");
        const auto key = it->substr(0, equal);
        const auto value = it->substr(equal + 1);
        if (!seen.insert(key).second) throw std::invalid_argument("Duplicate bottleneck option: " + key);
        if (key != "days" && key != "chapter" && key != "scene" && key != "kind")
            throw std::invalid_argument("Unknown bottleneck option: " + key);
        if ((mode == "gates" && key != "chapter") || (mode == "arrivals" && key == "kind") ||
            (mode == "stalls" && key == "chapter"))
            throw std::invalid_argument("bottleneck " + mode + " does not accept " + key);

        if (key == "days" || key == "chapter") {
            if (value.front() < '1' || value.front() > '9')
                throw std::invalid_argument("Expected a positive decimal integer without leading zeros for " + key);
            const auto n = integer(value);
            if (key == "days") {
                if (n > 365) throw std::invalid_argument("Expected days in 1..365");
                days = static_cast<int>(n);
            } else {
                filters.emplace("章", value);
            }
        } else if (key == "scene") {
            filters.emplace("场景", value);
        } else {
            if (value != "主线" && value != "强化") throw std::invalid_argument("Invalid bottleneck kind: " + value);
            filters.emplace("类别", value);
        }
    }

    Dataset result;
    if (mode == "gates") {
        result = bottleneckGates(root);
    } else {
        auto timeline = bottleneckTimeline(root, days);
        result = mode == "arrivals" ? std::move(timeline.arrivals) : std::move(timeline.stalls);
    }
    const auto excluded = [&](const Row& row) {
        for (const auto& [column, value] : filters)
            if (row.at(column) != value) return true;
        return false;
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No bottleneck rows matched the request");
    printDataset(result);
}

} // namespace hy
