#pragma once

#include "models.hpp"

#include <utility>

namespace hy {

struct DungeonOptions {
  long long window = 65, hits = 1, reserve = 0, level = 0;
};

enum class DungeonReference { ByOptions, ChapterTaskLevel };
enum class DungeonAxis { Attack, Defense, Health, EnemyHealth, ProbeRate };

struct DungeonAdjustment {
  DungeonAxis axis;
  int percent;
};

struct DungeonRoutes {
  Dataset entries, waves;
  // 与输入调整逐项对应，仅收录任务级章首；普通入口及波次始终为未调整结果。
  std::vector<Table> adjustedStarts;
};

bool isDungeonChapterStart(const Row& entry);
std::pair<long long, long long> dungeonCycle(const Table& chain, double standard,
                                            double defenseRatio, long long hits);
DungeonRoutes dungeonRoutes(const fs::path& root, const DungeonOptions& options,
                            DungeonReference strategy = DungeonReference::ByOptions,
                            const std::vector<DungeonAdjustment>& adjustments = {});
Dataset dungeonBoss(const fs::path& root, const DungeonOptions& options);
void dungeonReport(const fs::path& root);
void dungeonCommand(const fs::path& root, const Args& args);

}  // namespace hy
