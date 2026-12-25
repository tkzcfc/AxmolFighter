#include "models.hpp"

#include <algorithm>
#include <charconv>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>
#include <stdexcept>
#include <utility>

namespace hy {
namespace {
template<class T>
bool parseNumber(const std::string& text, T& value) {
    const char* first = text.data();
    const char* last = first + text.size();
    if (first != last && *first == '+') {
        ++first;
        if (first == last || *first == '-') return false;
    }
    const auto result = std::from_chars(first, last, value);
    return result.ec == std::errc{} && result.ptr == last && std::isfinite(value);
}

void validateColumns(const Args& columns, const std::string& source) {
    if (columns.empty()) throw std::runtime_error(source + "missing CSV header");
    std::set<std::string> names;
    for (const auto& name : columns) {
        if (name.find_first_not_of(" \t\r\n") == std::string::npos)
            throw std::runtime_error(source + "empty column name");
        if (!names.insert(name).second)
            throw std::runtime_error(source + "duplicate column: " + name);
    }
}

// 外层按逻辑记录计数；引号内的换行（包括 CRLF）是字段内容。
Args record(std::istream& in, const std::string& location) {
    constexpr int eof = std::char_traits<char>::eof();
    Args fields;
    for (;;) {
        auto& field = fields.emplace_back();
        int ch = in.get();
        if (ch == '"') {
            for (;;) {
                ch = in.get();
                if (ch == eof) throw std::runtime_error(location + "unterminated quoted field");
                if (ch == '"') {
                    ch = in.get();
                    if (ch != '"') break;
                }
                field.push_back(static_cast<char>(ch));
            }
        } else {
            while (ch != eof && ch != ',' && ch != '\r' && ch != '\n') {
                if (ch == '"') throw std::runtime_error(location + "quote in unquoted field");
                field.push_back(static_cast<char>(ch));
                ch = in.get();
            }
        }
        if (ch == ',') continue;
        if (ch == '\n' || ch == eof) return fields;
        if (ch == '\r' && in.get() == '\n') return fields;
        throw std::runtime_error(location + "expected comma, LF, CRLF or end of file");
    }
}

Dataset loadCsv(const fs::path& file) {
    std::ifstream in(file, std::ios::binary);
    if (!in) throw std::runtime_error("Cannot open CSV: " + file.u8string());
    in.exceptions(std::ios::badbit);
    char prefix[3];
    in.read(prefix, sizeof prefix);
    if (std::string(prefix, in.gcount()) != "\xEF\xBB\xBF") {
        in.clear();
        in.seekg(0);
    }
    const auto source = file.u8string() + ": ";
    if (in.peek() == std::char_traits<char>::eof())
        throw std::runtime_error(source + "missing CSV header");
    Dataset csv;
    csv.columns = record(in, source + "header: ");
    validateColumns(csv.columns, source);
    while (in.peek() != std::char_traits<char>::eof()) {
        const auto location = source + "record " + std::to_string(csv.rows.size() + 2) + ": ";
        auto fields = record(in, location);
        if (fields.size() != csv.columns.size())
            throw std::runtime_error(location + "expected " + std::to_string(csv.columns.size()) +
                                     " columns, got " + std::to_string(fields.size()));
        auto& row = csv.rows.emplace_back();
        for (std::size_t i = 0; i < fields.size(); ++i)
            row.emplace(csv.columns[i], std::move(fields[i]));
    }
    return csv;
}

fs::path csvPath(const fs::path& root, const std::string& path) {
    const auto relative = fs::u8path(path);
    if (relative.has_root_path() || relative.extension() != ".csv")
        throw std::invalid_argument("Expected a relative .csv path");
    const auto base = fs::canonical(root);
    const auto file = fs::canonical(base / relative);
    const auto within = file.lexically_relative(base);
    if (within.empty() || *within.begin() == ".." || file.extension() != ".csv" || !fs::is_regular_file(file))
        throw std::invalid_argument("Expected a CSV file inside the data root");
    return file;
}

Dataset filteredCsv(const fs::path& root, const Args& args, std::size_t filterStart) {
    if (args.size() < filterStart) throw std::invalid_argument("Missing CSV path or field");
    auto csv = loadCsv(csvPath(root, args.at(1)));
    const auto checkColumn = [&](const std::string& name) {
        if (std::find(csv.columns.begin(), csv.columns.end(), name) == csv.columns.end())
            throw std::invalid_argument("Unknown column: " + name);
    };
    if (filterStart == 3) checkColumn(args.at(2));
    std::vector<std::pair<std::string, std::string>> filters;
    for (std::size_t i = filterStart; i < args.size(); ++i) {
        const auto pos = args[i].find('=');
        if (pos == std::string::npos || pos == 0)
            throw std::invalid_argument("Expected column=value: " + args[i]);
        const auto name = args[i].substr(0, pos);
        checkColumn(name);
        filters.emplace_back(name, args[i].substr(pos + 1));
    }
    auto& rows = csv.rows;
    rows.erase(std::remove_if(rows.begin(), rows.end(), [&](const Row& row) {
        for (const auto& [key, value] : filters)
            if (row.at(key) != value) return true;
        return false;
    }), rows.end());
    if (rows.empty()) throw std::runtime_error("No matching rows");
    return csv;
}

void printRecord(const Args& columns, const Row* row) {
    for (std::size_t i = 0; i < columns.size(); ++i) {
        if (i) std::cout << ',';
        const auto& text = row ? row->at(columns[i]) : columns[i];
        // 单列空字符串也要加引号，否则部分 CSV 读取器会忽略整行。
        if (columns.size() == 1 && text.empty()) {
            std::cout << "\"\"";
        } else if (text.find_first_of(",\"\r\n") == std::string::npos) {
            std::cout << text;
        } else {
            std::cout << '"';
            for (char ch : text) {
                if (ch == '"') std::cout << '"';
                std::cout << ch;
            }
            std::cout << '"';
        }
    }
    std::cout << '\n';
}

void printRecords(const Dataset& data) {
    printRecord(data.columns, nullptr);
    for (const auto& row : data.rows) printRecord(data.columns, &row);
}
} // namespace

Table readCsv(const fs::path& file) {
    return loadCsv(file).rows;
}

long long integer(const std::string& text) {
    long long value;
    if (!parseNumber(text, value)) throw std::invalid_argument("Invalid integer: " + text);
    return value;
}

double number(const std::string& text) {
    double value;
    if (!parseNumber(text, value)) throw std::invalid_argument("Invalid number: " + text);
    return value;
}

void printDataset(const Dataset& data) {
    // 全表检查通过后再写标准输出，避免重定向得到不完整的结果。
    validateColumns(data.columns, "Dataset: ");
    for (std::size_t i = 0; i < data.rows.size(); ++i) {
        const auto& row = data.rows[i];
        if (row.size() != data.columns.size())
            throw std::runtime_error("Dataset row " + std::to_string(i + 1) + ": wrong column count");
        for (const auto& name : data.columns) {
            if (!row.count(name))
                throw std::runtime_error("Dataset row " + std::to_string(i + 1) + ": missing column: " + name);
        }
    }
    printRecords(data);
}

void query(const fs::path& root, const Args& args) {
    printRecords(filteredCsv(root, args, 2));
}

void stats(const fs::path& root, const Args& args) {
    const auto csv = filteredCsv(root, args, 3);
    const auto& name = args.at(2);
    std::vector<double> values;
    std::size_t empty = 0;
    for (const auto& row : csv.rows) {
        const auto& text = row.at(name);
        double value;
        if (text.empty()) ++empty;
        else if (parseNumber(text, value)) values.push_back(value);
    }
    const auto count = values.size();
    std::cout << "字段=" << name << " 匹配=" << csv.rows.size() << " 数值=" << count
              << " 空值=" << empty << " 非数字跳过=" << csv.rows.size() - empty - count << '\n';
    if (!count) return;
    std::sort(values.begin(), values.end());
    const double a = values[(count - 1) / 2], b = values[count / 2];
    const double median = (a < 0 && b > 0) ? (a + b) / 2 : a + (b - a) / 2;
    // 先按最大绝对值缩放，避免多个有限数直接相加溢出。
    const double scale = std::max(std::abs(values.front()), std::abs(values.back()));
    long double sum = 0, correction = 0;
    if (scale != 0) {
        for (long double value : values) {
            const auto term = value / scale;
            const auto next = sum + term;
            correction += std::abs(sum) >= std::abs(term) ? (sum - next) + term : (term - next) + sum;
            sum = next;
        }
    }
    std::cout << std::setprecision(15) << "最小值=" << values.front() << " 最大值=" << values.back()
              << " 中位数=" << median << " 均值=" << (sum + correction) / count * scale << '\n';
}
} // namespace hy
