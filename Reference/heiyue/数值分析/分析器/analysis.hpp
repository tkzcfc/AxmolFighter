#pragma once

#include <filesystem>
#include <map>
#include <string>
#include <vector>

namespace hy {
namespace fs = std::filesystem;
using Row = std::map<std::string, std::string>;
using Table = std::vector<Row>;
using Args = std::vector<std::string>;

Table readCsv(const fs::path& file);
long long integer(const std::string& text);
double number(const std::string& text);

// args[0] 是命令名，不含程序名和 --root 选项。
void growth(const fs::path& root, const Args& args);
void stages(const fs::path& root, const Args& args);
void combat(const fs::path& root, const Args& args);
void stats(const fs::path& root, const Args& args);
void query(const fs::path& root, const Args& args);
} // namespace hy
