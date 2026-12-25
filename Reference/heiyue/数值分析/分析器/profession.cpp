#include "profession.hpp"

#include <algorithm>
#include <stdexcept>
#include <utility>

namespace hy {

void professionCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "careers";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "careers" && mode != "changes" && mode != "skills" && mode != "paths")
            throw std::invalid_argument("Expected profession [careers|changes|skills|paths] [job=N] [leaf=N]");
    }

    std::string job, leaf;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0)
            throw std::invalid_argument("Expected profession options as key=value");
        const auto key = it->substr(0, equal);
        if (key != "job" && key != "leaf") throw std::invalid_argument("Unknown profession option: " + key);
        auto& filter = key == "job" ? job : leaf;
        if (!filter.empty()) throw std::invalid_argument("Duplicate profession option: " + key);
        filter = it->substr(equal + 1);
        if (filter.empty() || filter.front() < '1' || filter.front() > '9')
            throw std::invalid_argument("Expected a positive decimal integer without leading zeros for " + key);
        integer(filter); // 校验完整数字及范围，保留原文本用于精确匹配。
    }
    if (mode == "careers" && !leaf.empty()) throw std::invalid_argument("profession careers does not accept leaf");

    auto roster = professionRoster(root);
    const bool combat = mode == "skills" || mode == "paths";
    Dataset result;
    if (combat) {
        auto data = professionCombat(root, roster.roots);
        result = mode == "skills" ? std::move(data.skills) : std::move(data.paths);
    } else {
        result = mode == "careers" ? std::move(roster.careers) : std::move(roster.changes);
    }

    const auto excluded = [&](const Row& row) {
        if (!job.empty() && row.at(combat ? "职业" : "转职") != job) return true;
        if (leaf.empty()) return false;
        if (combat) return row.at("叶") != leaf;
        return row.at("原叶") != leaf && row.at("替换叶") != leaf;
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No profession rows matched the request");
    printDataset(result);
}

} // namespace hy
