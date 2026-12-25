#pragma once

#include "analysis.hpp"

namespace hy {
struct Progression {
    Table main;
    Table chapters;
    Table gaps;
};

Progression loadProgression(const fs::path& root);
void report(const Progression& data);

// summary 同时需要探索行，复用同一次 CSV 读取。
namespace detail {
Table readDifficulty(const fs::path& root);
Progression buildProgression(const fs::path& root, const Table& difficulty);
} // namespace detail
} // namespace hy
