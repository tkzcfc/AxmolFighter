#include "dungeon.hpp"

#include <charconv>
#include <iostream>
#include <set>
#include <stdexcept>

namespace hy {
namespace {

long long unsignedValue(const std::string& text, const std::string& key, long long minimum,
                        long long maximum) {
    if (text.empty()) throw std::invalid_argument("Invalid value for " + key);
    for (const auto ch : text)
        if (ch < '0' || ch > '9') throw std::invalid_argument("Invalid value for " + key);
    long long value = 0;
    const auto result = std::from_chars(text.data(), text.data() + text.size(), value);
    if (result.ec != std::errc{} || result.ptr != text.data() + text.size() || value < minimum || value > maximum)
        throw std::invalid_argument("Value out of range for " + key);
    return value;
}

} // namespace

void dungeonCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "entries";
    if (it != args.end() && it->find('=') == std::string::npos) {
        mode = *it++;
        if (mode != "entries" && mode != "waves" && mode != "boss")
            throw std::invalid_argument("Expected dungeon [entries|waves|boss] [key=value ...]");
    }

    DungeonOptions options;
    bool levelSpecified = false;
    std::set<std::string> seen;
    Row filters;
    for (; it != args.end(); ++it) {
        const auto equal = it->find('=');
        if (equal == std::string::npos || equal == 0)
            throw std::invalid_argument("Expected dungeon options as key=value");
        const auto key = it->substr(0, equal);
        const auto value = it->substr(equal + 1);
        if (!seen.insert(key).second) throw std::invalid_argument("Duplicate dungeon option: " + key);
        if (key == "window") options.window = unsignedValue(value, key, 1, 100);
        else if (key == "hits") options.hits = unsignedValue(value, key, 0, 1000);
        else if (key == "reserve") options.reserve = unsignedValue(value, key, 0, 1000000);
        else if (key == "level") {
            options.level = unsignedValue(value, key, 1, 150);
            levelSpecified = true;
        } else if (key == "table") {
            if (value.empty()) throw std::invalid_argument("Invalid empty value for table");
            filters.emplace("入口表", value);
        } else if (key == "id") {
            unsignedValue(value, key, 1, 9223372036854775807LL);
            filters.emplace("原键", value);
        } else if (key == "tier") {
            if (!value.empty()) unsignedValue(value, key, 1, 3);
            filters.emplace("难度档", value);
        } else if (key == "slot") {
            unsignedValue(value, key, 1, 9223372036854775807LL);
            filters.emplace("关卡序号", value);
        } else {
            throw std::invalid_argument("Unknown dungeon option: " + key);
        }
    }
    if (mode == "boss" && (levelSpecified || !filters.empty()))
        throw std::invalid_argument("dungeon boss does not accept level or filters");

    Dataset result;
    if (mode == "boss") {
        result = dungeonBoss(root, options);
    } else {
        auto routes = dungeonRoutes(root, options);
        result = mode == "entries" ? std::move(routes.entries) : std::move(routes.waves);
        if (!filters.empty()) {
            Table matched;
            for (const auto& row : result.rows) {
                bool keep = true;
                for (const auto& filter : filters) {
                    const auto column = row.find(filter.first);
                    if (column == row.end() || column->second != filter.second) {
                        keep = false;
                        break;
                    }
                }
                if (keep) matched.push_back(row);
            }
            result.rows = std::move(matched);
        }
    }
    if (result.rows.empty()) throw std::runtime_error("No dungeon rows matched the request");
    printDataset(result);
}

} // namespace hy
