#include "models.hpp"

#include <limits>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
using Count = long long;
using Index = std::map<Count, Row>;
using Links = std::map<Count, std::set<Count>>;
using std::to_string;

constexpr Count device = 10020, stone = 11271;
const std::map<Count, std::string> names{
    {10010, "攻击强化因子"}, {10011, "防御强化因子"}, {device, "突破装置"}, {stone, "强化突破石"},
    {11318, "体力药"}, {18000, "金币"}, {18003, "经验"}, {18006, "体力"}};

Index indexed(const fs::path& dir, const std::string& table) {
    Index rows;
    for (auto& row : readCsv(dir / (table + ".csv"))) {
        const auto id = integer(row.at("id"));
        if (id <= 0 || id != integer(row.at("原行键")) || !rows.emplace(id, std::move(row)).second)
            throw std::runtime_error(table + ": invalid or duplicate ID " + to_string(id));
    }
    if (rows.empty()) throw std::runtime_error(table + ": empty table");
    return rows;
}

// 反向索引只记录引用。缺少实体的引用不生成商品，缺少上游的商品仍可单独核对。
Links reverseLinks(const Index& rows, const char* field) {
    Links links;
    for (const auto& [id, row] : rows) {
        const auto refs = intList(row.at(field));
        if (refs.empty()) throw std::runtime_error(std::string("Empty shop reference list: ") + field);
        for (const auto ref : refs)
            if (ref <= 0 || !links[ref].insert(id).second)
                throw std::runtime_error(std::string("Invalid or duplicate ") + field + " at ID " + to_string(id));
    }
    return links;
}

void append(std::string& list, const std::string& value) {
    if (!list.empty()) list += '|';
    list += value;
}

void paths(Row& row, Count goods, const Links& shelves, const Links& shops, const Index& stores) {
    const auto found = shelves.find(goods);
    if (found == shelves.end()) {
        row.at("链路状态") = "无货架引用";
        return;
    }
    for (const auto shelf : found->second) {
        const auto parents = shops.find(shelf);
        if (parents == shops.end()) {
            append(row.at("未挂店货架"), to_string(shelf));
            continue;
        }
        for (const auto shop : parents->second) {
            const auto level = integer(stores.at(shop).at("open_level"));
            if (level <= 0) throw std::runtime_error("Invalid open level for shop " + to_string(shop));
            append(row.at("店架路径"), to_string(shop) + "/" + to_string(shelf));
            append(row.at("开放等级"), to_string(level));
        }
    }
    row.at("链路状态") = row.at("店架路径").empty() ? "货架无店引用" : "静态路径，未确认在售";
}

std::map<Count, Count> equipmentNeeds(const fs::path& root) {
    std::map<Count, Count> needs;
    for (const auto& row : investment(root).rows) {
        if (row.at("系统") != "八件同步" || row.at("目标级") != "380") continue;
        if (!needs.empty()) throw std::runtime_error("Duplicate eight-piece +380 target");
        needs.emplace(device, integer(row.at("累计突破装置")));
        needs.emplace(stone, integer(row.at("累计强化突破石")));
    }
    if (needs.empty() || needs.at(device) <= 0 || needs.at(stone) <= 0)
        throw std::runtime_error("Missing or invalid eight-piece +380 requirements");
    return needs;
}

std::string product(Count amount, Count units) {
    if (amount > std::numeric_limits<Count>::max() / units)
        throw std::overflow_error("Shop quantity or cost overflow");
    return to_string(amount * units);
}

std::string feasibility(Count packs, Count type, Count limit) {
    if (type == 0) return "表内不限购";
    if (packs <= limit) return "未使用的限额可覆盖";
    if (type == 4) return "永久限额不足";
    if (type == 3) return "超过每次限额，能否重复未知";
    const auto periods = 1 + (packs - 1) / limit;
    return "若持续供应且每期满额，至少" + to_string(periods) + (type == 1 ? "日" : type == 2 ? "周" : "期");
}
} // namespace

Dataset exchange(const fs::path& root) {
    const auto dir = root / fs::u8path("00数据/明细");
    const auto stores = indexed(dir, "other_shop");
    const auto shops = reverseLinks(stores, "shelf_id");
    const auto shelves = reverseLinks(indexed(dir, "other_shop_shelf"), "goods_id");
    const auto needs = equipmentNeeds(root);
    Dataset result{{"商品键", "物品ID", "物品名", "店架路径", "开放等级", "未挂店货架", "链路状态",
                    "每份数量", "支付ID", "每份标价", "单次上限", "限购类型", "限购份数", "限满数量", "限满标价",
                    "八件+380需求", "单渠道所需份数", "单渠道理论总价", "限购可行性"}, {}};
    Row blank;
    for (const auto& key : result.columns) blank.emplace(key, "");

    // 商品键才是计价单位。多店共用同一键时只扩充路径，不重复计算额度，也不展开礼包。
    for (const auto& [id, goods] : indexed(dir, "other_shop_goods")) {
        const auto item = integer(goods.at("item_id"));
        if (!names.count(item)) continue;
        const auto quantity = integer(goods.at("item_num")), price = integer(goods.at("pay_num"));
        const auto payment = integer(goods.at("pay_type")), once = integer(goods.at("pay_once_max"));
        const auto type = integer(goods.at("limit_type")), limit = integer(goods.at("limit_num"));
        if (quantity <= 0 || payment <= 0 || price < 0 || once <= 0 || type < 0 || type > 5 ||
            (type == 0 ? limit != 0 : limit <= 0))
            throw std::runtime_error("Invalid shop terms for goods " + to_string(id));

        auto& row = result.rows.emplace_back(blank);
        row.at("商品键") = to_string(id);
        row.at("物品ID") = to_string(item);
        row.at("物品名") = names.at(item);
        paths(row, id, shelves, shops, stores);
        row.at("每份数量") = to_string(quantity);
        row.at("支付ID") = to_string(payment);
        row.at("每份标价") = to_string(price);
        row.at("单次上限") = to_string(once);
        row.at("限购类型") = to_string(type);
        row.at("限购份数") = to_string(limit);
        if (type != 0) {
            row.at("限满数量") = product(quantity, limit);
            row.at("限满标价") = product(price, limit);
        }
        if (const auto it = needs.find(item); it != needs.end()) {
            const auto packs = 1 + (it->second - 1) / quantity;
            row.at("八件+380需求") = to_string(it->second);
            row.at("单渠道所需份数") = to_string(packs);
            row.at("单渠道理论总价") = product(price, packs);
            row.at("限购可行性") = feasibility(packs, type, limit);
        }
    }
    return result;
}
} // namespace hy
