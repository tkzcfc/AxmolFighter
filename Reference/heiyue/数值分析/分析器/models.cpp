#include "models.hpp"

#include <charconv>
#include <stdexcept>

namespace hy {
std::vector<long long> intList(const std::string& text) {
    const char* pos = text.data();
    const char* end = pos + text.size();
    const auto skipSpace = [&] {
        while (pos != end && (*pos == ' ' || *pos == '\t' || *pos == '\r' || *pos == '\n')) ++pos;
    };
    const auto invalid = [&] {
        return std::invalid_argument("Invalid JSON integer array at byte " + std::to_string(pos - text.data()));
    };

    std::vector<long long> values;
    skipSpace();
    if (pos == end || *pos != '[') throw invalid();
    ++pos;
    skipSpace();
    if (pos != end && *pos != ']') {
        for (;;) {
            long long value;
            const auto result = std::from_chars(pos, end, value);
            if (result.ec != std::errc{}) throw invalid();
            // from_chars 接受前导零，JSON 整数只允许单独的 0 或 -0。
            const char* digits = *pos == '-' ? pos + 1 : pos;
            if (*digits == '0' && result.ptr - digits > 1) throw invalid();
            values.push_back(value);
            pos = result.ptr;
            skipSpace();
            if (pos == end || *pos != ',') break;
            ++pos;
            skipSpace();
        }
    }
    if (pos == end || *pos != ']') throw invalid();
    ++pos;
    skipSpace();
    if (pos != end) throw invalid();
    return values;
}
} // namespace hy
