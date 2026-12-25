#pragma once

#include "analysis.hpp"

namespace hy {
struct Dataset {
    Args columns;
    Table rows;
};

void printDataset(const Dataset& data);
std::vector<long long> intList(const std::string& text);

struct Upgrade {
    long long part, level, attack, defense, hp, gold, attackFactor, defenseFactor, grade;
};

std::vector<Upgrade> upgrades(const fs::path& root);
Dataset formula(const fs::path& root, bool segments);
Dataset attribute(const fs::path& root);
Dataset investment(const fs::path& root);
void modelReport(const fs::path& root);
Dataset economy(const fs::path& root, const Args& options);
Dataset simulation(const fs::path& root, bool milestones, const Args& options);
void simulationReport(const fs::path& root);
Dataset coverage(const fs::path& root, const Dataset& ledger, bool gates);
Dataset exchange(const fs::path& root);
void flowReport(const fs::path& root);
} // namespace hy
