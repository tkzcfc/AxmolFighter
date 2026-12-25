#pragma once

#include "models.hpp"

namespace hy {

struct FeatureData {
    Dataset paths, systems, links;
};

FeatureData featureData(const fs::path& root);
void featureReport(const FeatureData& data);
void featureCommand(const fs::path& root, const Args& args);

} // namespace hy
