#include "feature.hpp"

#include <algorithm>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Index = std::map<long long, Row>;
using std::to_string;

const Args pathColumns = {"路径ID", "系统ID", "功能", "入口类型", "起点", "操作路径", "目标", "条件",
                          "证据级别", "源码位置", "边界"};
const Args routeColumns = {"系统ID", "系统名", "路由链", "落点ID", "分发", "快捷目标", "路由证据"};
const std::pair<const char*, char> pathFiles[] = {
    {"主城路径.csv", 'M'}, {"活动路径.csv", 'A'}, {"弹窗路径.csv", 'P'}, {"玩法路径.csv", 'D'},
    {"交互路径.csv", 'N'}, {"养成路径.csv", 'Y'}, {"引导路径.csv", 'G'},
};
const std::set<std::string> kinds = {"主界面", "菜单", "面板按钮", "弹窗按钮", "自动弹窗", "NPC",
                                     "地图交互", "任务跳转", "引导跳转", "活动横幅", "系统事件", "其他"};
const std::set<std::string> evidence = {"调用已核", "条件分支", "仅配置", "未确认"};
const Args activitySources = {"config_operating_activity", "config_activity_notice", "other_daily_activity"};
const std::string openSource = "other_openfunction";

void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error("Feature: " + message);
}

long long positive(const std::string& text) {
    if (text.empty() || text.front() < '1' || text.front() > '9')
        throw std::invalid_argument("Expected a positive decimal integer without leading zeros: " + text);
    return integer(text);
}

bool validPath(const std::string& path, char prefix) {
    return path.size() == 4 && path.front() == prefix && path.find_first_not_of("0123456789", 1) == std::string::npos;
}

Table records(const fs::path& file, const Args& columns, const Args& optional = {}) {
    auto rows = readCsv(file);
    const auto name = file.filename().u8string();
    require(!rows.empty(), name + ": no records");
    require(rows.front().size() == columns.size(), name + ": wrong column count");
    for (const auto& column : columns) {
        require(rows.front().count(column), name + ": missing column: " + column);
        if (std::find(optional.begin(), optional.end(), column) != optional.end()) continue;
        for (std::size_t i = 0; i < rows.size(); ++i)
            if (rows[i].at(column).find_first_not_of(" \t\r\n") == std::string::npos)
                throw std::runtime_error(name + ": empty " + column + " at record " + to_string(i + 2));
    }
    return rows;
}

Index detail(const fs::path& dir, const std::string& source) {
    Index rows;
    for (auto& row : readCsv(dir / (source + ".csv"))) {
        if (rows.empty()) {
            require(row.count("原行键"), source + ": missing row key");
            if (source == openSource)
                require(row.count("id") && row.count("open_lv") && row.count("subsystem"),
                        source + ": missing system fields");
            else require(row.count("system_id"), source + ": missing system_id");
        }
        const auto key = positive(row.at("原行键"));
        require(rows.emplace(key, std::move(row)).second, source + ": duplicate key " + to_string(key));
    }
    require(!rows.empty(), source + ": no records");
    return rows;
}

void checkRoute(const std::string& chain, long long id, long long target, const Index& config) {
    std::set<long long> visited;
    std::size_t start = 0;
    for (;;) {
        const auto end = chain.find('>', start);
        const auto node = positive(chain.substr(start, end - start));
        require(config.count(node) && visited.insert(node).second, "unknown or repeated system in route " + chain);
        require(start != 0 || node == id, "wrong start for route " + chain);
        if (end == std::string::npos) {
            require(node == target, "wrong destination for route " + chain);
            return;
        }
        start = end + 1;
    }
}

Index loadSystems(const fs::path& dir, const Index& config) {
    Index systems;
    for (auto& row : records(dir / fs::u8path("路由底表.csv"), routeColumns)) {
        const auto id = positive(row.at("系统ID"));
        const auto target = positive(row.at("落点ID"));
        checkRoute(row.at("路由链"), id, target, config);
        const auto& source = config.at(id);
        require(positive(source.at("id")) == id, "inconsistent system key " + to_string(id));
        require(integer(source.at("open_lv")) >= 0, "negative level for system " + to_string(id));
        row.emplace("配置等级", source.at("open_lv"));
        row.emplace("落点等级", config.at(target).at("open_lv"));
        row.emplace("子系统", source.at("subsystem"));
        row.emplace("路径编号", "");
        require(systems.emplace(id, std::move(row)).second, "duplicate route system " + to_string(id));
    }
    require(systems.size() == config.size(), "missing routes for configured systems");
    return systems;
}

Dataset loadPaths(const fs::path& dir, Index& systems) {
    Dataset paths{pathColumns, {}};
    paths.columns.insert(paths.columns.end(), {"系统名", "配置等级"});
    std::map<long long, std::size_t> counts;
    for (const auto& [file, prefix] : pathFiles) {
        auto rows = records(dir / fs::u8path(file), pathColumns, {"系统ID", "边界"});
        std::sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) {
            return a.at("路径ID") < b.at("路径ID");
        });
        for (auto& row : rows) {
            const auto& path = row.at("路径ID");
            require(validPath(path, prefix), std::string(file) + ": invalid path ID " + path);
            require(paths.rows.empty() || paths.rows.back().at("路径ID") != path, "duplicate path " + path);
            require(kinds.count(row.at("入口类型")), "invalid entry kind for " + path);
            require(evidence.count(row.at("证据级别")), "invalid evidence for " + path);
            row.emplace("系统名", "");
            row.emplace("配置等级", "");
            if (!row.at("系统ID").empty()) {
                const auto id = positive(row.at("系统ID"));
                require(systems.count(id), path + ": unknown system " + to_string(id));
                auto& system = systems.at(id);
                row.at("系统名") = system.at("系统名");
                row.at("配置等级") = system.at("配置等级");
                // 编号按七张路径表的展示顺序累计，不能再按前缀做全局排序。
                auto& ids = system.at("路径编号");
                if (!ids.empty()) ids += '|';
                ids += path;
                ++counts[id];
            }
            paths.rows.push_back(std::move(row));
        }
    }
    for (auto& [id, row] : systems) row.emplace("路径数", to_string(counts[id]));
    return paths;
}

Dataset loadLinks(const fs::path& dir, const Index& config, const Index& systems) {
    Dataset links{{"来源表", "原行键", "字段", "下标", "系统ID", "系统名", "配置等级", "路径编号"}, {}};
    const auto append = [&](const std::string& source, long long key, long long id, std::size_t slot) {
        require(systems.count(id), source + ": key " + to_string(key) + " refers to unknown system " + to_string(id));
        const auto& system = systems.at(id);
        links.rows.push_back({{"来源表", source}, {"原行键", to_string(key)},
                              {"字段", slot ? "subsystem" : "system_id"}, {"下标", slot ? to_string(slot) : ""},
                              {"系统ID", to_string(id)}, {"系统名", system.at("系统名")},
                              {"配置等级", system.at("配置等级")}, {"路径编号", system.at("路径编号")}});
    };
    for (const auto& source : activitySources)
        for (const auto& [key, row] : detail(dir, source))
            append(source, key, positive(row.at("system_id")), 0);
    for (const auto& [key, row] : config) {
        const auto ids = intList(row.at("subsystem"));
        for (std::size_t i = 0; i < ids.size(); ++i)
            if (ids[i] > 0) append(openSource, key, ids[i], i + 1);
    }
    return links;
}
} // namespace

FeatureData featureData(const fs::path& root) {
    const auto dir = root / fs::u8path("27功能入口");
    const auto details = root / fs::u8path("00数据/明细");
    const auto config = detail(details, openSource);
    auto systems = loadSystems(dir, config);
    FeatureData data;
    data.paths = loadPaths(dir, systems);
    data.links = loadLinks(details, config, systems);
    data.systems.columns = routeColumns;
    data.systems.columns.insert(data.systems.columns.end(), {"配置等级", "落点等级", "子系统", "路径数", "路径编号"});
    for (auto& entry : systems) data.systems.rows.push_back(std::move(entry.second));
    return data;
}

void featureCommand(const fs::path& root, const Args& args) {
    auto it = args.begin() + 1;
    std::string mode = "paths";
    if (it != args.end() && it->find('=') == std::string::npos) mode = *it++;
    Row fields{{"id", "系统ID"}};
    if (mode == "paths") fields.insert({{"kind", "入口类型"}, {"evidence", "证据级别"}, {"path", "路径ID"}});
    else if (mode == "links") fields.emplace("source", "来源表");
    else if (mode != "systems") throw std::invalid_argument("Expected feature [paths|systems|links] [key=value ...]");

    Row filters;
    std::string query;
    for (; it != args.end(); ++it) {
        const auto pos = it->find('=');
        if (pos == std::string::npos || pos == 0 || pos + 1 == it->size())
            throw std::invalid_argument("Expected nonempty feature options as key=value");
        const auto key = it->substr(0, pos);
        const auto value = it->substr(pos + 1);
        if (key == "q") {
            if (!query.empty()) throw std::invalid_argument("Duplicate feature option: q");
            query = value;
            continue;
        }
        if (!fields.count(key)) throw std::invalid_argument("Unknown feature " + mode + " option: " + key);
        if (!filters.emplace(fields.at(key), value).second)
            throw std::invalid_argument("Duplicate feature option: " + key);
        if (key == "id") positive(value);
        if ((key == "kind" && !kinds.count(value)) || (key == "evidence" && !evidence.count(value)) ||
            (key == "source" && value != openSource &&
             std::find(activitySources.begin(), activitySources.end(), value) == activitySources.end()))
            throw std::invalid_argument("Invalid feature option: " + *it);
        if (key == "path") {
            bool valid = false;
            for (const auto& file : pathFiles) valid = valid || validPath(value, file.second);
            if (!valid) throw std::invalid_argument("Invalid feature path ID: " + value);
        }
    }

    auto data = featureData(root);
    auto& result = mode == "paths" ? data.paths : mode == "systems" ? data.systems : data.links;
    const auto excluded = [&](const Row& row) {
        for (const auto& [column, value] : filters)
            if (row.at(column) != value) return true;
        return !query.empty() && std::none_of(row.begin(), row.end(), [&](const auto& cell) {
            return cell.second.find(query) != std::string::npos;
        });
    };
    auto& rows = result.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), excluded), rows.end());
    if (rows.empty()) throw std::runtime_error("No feature rows matched the request");
    printDataset(result);
}

} // namespace hy
