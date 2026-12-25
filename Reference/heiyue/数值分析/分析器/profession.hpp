#pragma once

#include "models.hpp"

namespace hy {

struct ProfessionRoster {
    Dataset careers, changes, roots;
};

struct ProfessionCombat {
    Dataset skills, paths;
};

ProfessionRoster professionRoster(const fs::path& root);
ProfessionCombat professionCombat(const fs::path& root, const Dataset& roots);
void professionReport(const fs::path& root);
void professionCommand(const fs::path& root, const Args& args);

} // namespace hy
