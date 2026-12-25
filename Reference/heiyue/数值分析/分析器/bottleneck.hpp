#pragma once

#include "models.hpp"

namespace hy {
struct BottleneckTimeline {
    Dataset arrivals, stalls;
};

Dataset bottleneckGates(const fs::path& root);
BottleneckTimeline bottleneckTimeline(const fs::path& root, int days);
void bottleneckCommand(const fs::path& root, const Args& args);
void bottleneckReport(const fs::path& root);
} // namespace hy
