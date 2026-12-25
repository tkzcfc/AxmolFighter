#include "models.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <locale>
#include <sstream>
#include <stdexcept>

namespace hy {
namespace {
using std::cout;
using std::string;
using Key = long long;
using Series = std::map<Key, const Row*>;
constexpr auto efficiency = "每万金币新增攻击";

// 模型还包含单件、百分比与技能等其他口径，先按名称选行，再读相应的数值列。
Series select(const Table& rows, const string& group, const string& name, const string& key,
              Key first, Key last) {
    Series result;
    for (const auto& r : rows) {
        if (r.at(group) != name) continue;
        const auto k = integer(r.at(key));
        if (k >= first && k <= last && !result.emplace(k, &r).second)
            throw std::runtime_error("Duplicate model report key: " + name);
    }
    if (result.empty()) throw std::runtime_error("Missing model report series: " + name);
    return result;
}

string html(const string& s) {
    if (s.empty()) return "—";
    string out;
    for (char ch : s) {
        switch (ch) {
            case '&': out += "&amp;"; break;
            case '<': out += "&lt;"; break;
            case '>': out += "&gt;"; break;
            case '"': out += "&quot;"; break;
            case '\'': out += "&#39;"; break;
            default: out += ch;
        }
    }
    return out;
}

string fmt(double value, int digits = 0, bool commas = true) {
    std::ostringstream out;
    out.imbue(std::locale::classic());
    out << std::fixed << std::setprecision(digits) << value;
    auto text = out.str();
    if (commas) {
        const auto end = text.find('.');
        for (auto i = std::min(end, text.size()); i > 3 + size_t(text.front() == '-'); i -= 3)
            text.insert(i - 3, ",");
    }
    return text;
}

string cell(const Row& r, const string& field, int digits = 0) {
    const auto& s = r.at(field);
    return s.empty() ? "—" : fmt(number(s), digits);
}

double raw(const Series& rows, Key k) { return number(rows.at(k)->at("原值")); }

constexpr auto page = R"HTML(<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>成长公式与养成收益 · 黑月数值分析</title>
<style>
:root{--ink:#122f37;--muted:#526a71;--paper:#f5f8f7;--line:#d8e2e2;--teal:#007767;--red:#bb4525;--blue:#335caf;scroll-padding-top:78px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.7 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}
main,nav,footer{width:min(1120px,92%);margin:auto}header{position:sticky;top:0;background:white;border-bottom:1px solid var(--line);z-index:2}
nav,nav a,summary,figcaption{display:flex;align-items:center;gap:1.5em}nav{height:62px;font-size:14px;font-weight:600}nav a:first-child{margin-right:auto;gap:10px;font-size:16px}
a{color:inherit;text-decoration:none}a:hover,summary:hover,.red{color:var(--red)}:focus-visible{outline:3px solid var(--blue);outline-offset:-2px}
h1,h2,h3,p,figure{margin:0}h1{font-size:clamp(30px,4vw,48px);letter-spacing:-.03em;line-height:1.3;margin:8px 0 24px}
h2{font-size:clamp(21px,3vw,26px);line-height:1.4}h2 span{font:600 .7em monospace;margin-right:14px}h3{font-size:18px;margin:22px 0 8px}
.intro{padding:40px 0 12px}.meta{letter-spacing:.05em;font-weight:600;font-size:14px}.meta,h2 span,.teal,footer a{color:var(--teal)}.blue{color:var(--blue)}
.stats,.plots{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.stats{border-block:1px solid var(--line);padding:20px 0;font-size:14px;color:var(--muted)}
.stats a+a{border-left:1px solid var(--line);padding-left:8%}.stats strong{display:block;color:var(--ink);font:650 clamp(26px,3vw,38px)/1.35 'Avenir Next',sans-serif;letter-spacing:-.03em}
.stats a:first-child strong{color:var(--red)}.stats a:hover strong{color:var(--teal)}section{margin-top:26px;background:white;border:1px solid var(--line);border-radius:14px;padding:clamp(16px,3vw,32px)}
section>p{margin:12px 0 20px}.plots{grid-template-columns:repeat(2,minmax(0,1fr));gap:26px;margin:22px 0}figcaption{justify-content:space-between;gap:4px;flex-wrap:wrap;font-weight:600}
svg.plot{display:block;width:100%;font-size:15px;fill:var(--muted)}.grid{stroke:var(--line);stroke-width:1}.rule{stroke:var(--muted);stroke-dasharray:4 4}
.note,small,footer{font-size:14px;color:var(--muted);font-weight:400}.note{margin:12px 0}.finding{padding:13px 18px;background:#edf7f4;border-left:3px solid var(--teal);margin:18px 0}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap;text-align:right}th,td{padding:7px 10px;border-bottom:1px solid var(--line)}
th{font-size:13px;font-weight:600;color:var(--muted);background:var(--paper)}th:first-child,td:first-child{text-align:left}tr:hover td,.highlight{background:#fff5eb}
td small{display:block;font-size:12px}.bar{width:27%}.bar svg{display:block;width:100%;min-width:110px;height:11px}details{border-top:1px solid var(--line);margin-top:10px}
summary{padding:12px 0;cursor:pointer;font-size:15px;font-weight:600;list-style:none;justify-content:space-between}summary::-webkit-details-marker{display:none}summary:after{content:'＋';color:var(--teal)}details[open]>summary:after{content:'−'}
footer{padding:26px 0 46px}footer a{float:right}.mobile{display:none}
@media screen and (max-width:800px){:root{scroll-padding-top:94px}body{font-size:15px}nav{height:auto;flex-wrap:wrap;justify-content:space-between;gap:4px;padding:8px 0}nav a:first-child{width:100%}
.intro{padding:22px 0 0}.stats,.plots{grid-template-columns:1fr}.stats{gap:10px;padding:12px 0;font-size:13px}.stats a{display:grid;grid-template-columns:1fr auto;align-items:center}.stats a+a{border:none;padding:0}.stats strong{grid-row:1/3;grid-column:2;font-size:23px}
section{margin-top:18px}svg.plot{font-size:17px}.mobile{display:inline}th:first-child,td:first-child{position:sticky;left:0;background:var(--paper)}.finding{padding:10px 12px}}
@page{margin:13mm}@media print{body{font-size:10pt;background:white}main,footer{width:100%}header,.mobile,footer a,summary:after{display:none}.intro{padding:0}h1{font-size:24pt;margin:4pt 0 8pt}h2{font-size:15pt}h3{font-size:12pt;margin:10pt 0 4pt}
.stats,.meta,.note,small,footer,summary{font-size:9pt}.stats strong{font-size:17pt}.stats,summary,footer{padding:6pt 0}section{margin:12pt 0;border:none;padding:0}section+section{break-before:page}
section>p,.finding,.plots,.note{margin:7pt 0}.finding{padding:5pt 9pt}.plots{gap:12pt}svg.plot{font-size:17px}.scroll{overflow:visible}th,td,td small{font-size:8pt;line-height:1.4;padding:2pt}.bar svg{min-width:0}
details::details-content{content-visibility:visible;display:block}details:not([open])>.scroll{display:block}h2,h3,summary{break-after:avoid}tr,figure,.finding,footer{break-inside:avoid}}
</style></head><body id="top"><header><nav aria-label="报告目录">
<a href="#top"><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#growth">成长公式</a><a href="#attributes">属性来源</a><a href="#cost">投入收益</a></nav></header>
<main><div class="intro"><p class="meta">静态配置研究　/　经验、战力与养成投入</p><h1>成长公式与养成收益</h1><div class="stats">)HTML";

// 成长图保留原单位；收益跨多个数量级，两张收益图共用对数刻度。
void plot(const Series& rows, const string& caption, const string& color,
          const std::vector<Key>& ticks, bool yield) {
    const auto first = ticks.front(), last = ticks.back();
    const auto field = yield ? efficiency : "原值";
    const auto x = [&](Key k) { return fmt(74 + 396.0 * (k-first)/(last-first), 2, false); };
    double peak = 0;
    std::map<Key,double> values;
    for (Key k = first; k <= last; ++k) {
        const auto& text = rows.at(k)->at(field);
        if (text.empty()) continue;
        const double v = number(text);
        if (yield && v <= 0) continue;
        values.emplace(k,v);
        peak = std::max(peak, v);
    }
    if (peak <= 0) throw std::runtime_error("No plottable values: " + caption);
    const double step = std::pow(10., std::floor(std::log10(peak/4)));
    const double top = yield ? 4 : 4 * std::ceil(peak / (4 * step)) * step;
    const auto y = [&](double v) { return fmt(198 - 168 * (yield ? std::log10(v)-1 : v) / (yield ? 3 : top), 2, false); };
    cout << "<figure class='" << color << "'><figcaption>" << caption << "<small>" << first << " → " << last
         << "</small></figcaption><svg class='plot' viewBox='0 0 500 238' role='img'><title>" << caption << "，"
         << cell(*rows.at(first),field,yield ? 2 : 0) << " 至 " << cell(*rows.at(last),field,yield ? 2 : 0) << "</title>";
    for (int i = yield ? 1 : 0; i <= 4; ++i) {
        const double v = yield ? std::pow(10.,i) : top*i/4;
        cout << "<path class='grid' d='M74 " << y(v) << "h396'/><text x='65' text-anchor='end' y='" << y(v) << "' dy='.34em'>"
             << (v >= 10000 ? fmt(v/10000) + "万" : fmt(v)) << "</text>";
    }
    // 空项在图上留断点，不补零，也不跨过空项连线。
    for (auto it = values.begin(); it != values.end();) {
        const Key begin = it->first;
        Key end;
        string path;
        do {
            end = it->first;
            path += x(end) + "," + y(it->second) + " ";
            ++it;
        } while (it != values.end() && it->first == end+1);
        cout << "<polygon points='" << x(begin) << ",198 " << path << x(end) << ",198' fill='currentColor' opacity='.07'/>"
             << "<polyline fill='none' stroke='currentColor' stroke-width='2.5' stroke-linejoin='round' points='" << path << "'/>";
    }
    if (!yield) cout << "<path class='rule' d='M" << x(50) << " 30v168'/>";
    for (auto k : ticks) {
        cout << "<text text-anchor='middle' x='" << x(k) << "' y='224'>" << k << "</text>";
        if (!values.count(k)) continue;
        cout << "<circle cx='" << x(k) << "' cy='" << y(values.at(k))
             << "' r='4' fill='white' stroke='currentColor' stroke-width='2'><title>" << k << "：" << fmt(values.at(k),yield ? 2 : 0) << "</title></circle>";
    }
    cout << "</svg></figure>";
}

void table(const string& headings) {
    cout << "<div class='scroll' tabindex='0'><table><thead><tr><th>" << headings << "</tr></thead><tbody>";
}
constexpr auto endTable = "</tbody></table></div>";

void fits(const Table& segments, const string& name, Key end) {
    cout << "<details><summary>" << name << " · 分段系数与误差</summary>";
    table("起键 – 止键<th>斜率 a<th>截距 b<th>最大绝对误差");
    for (const auto& [k, r] : select(segments,"曲线",name,"起键",0,end)) {
        cout << "<tr><td>" << k << " – " << html(r->at("止键"));
        for (auto col : {"斜率","截距","最大绝对误差"}) cout << "<td>" << html(r->at(col));
        cout << "</tr>";
    }
    cout << endTable << "</details>";
}

void growthSection(const Series& exp, const Series& power, const Table& segments) {
    const auto& linear = *select(segments,"曲线","经验条","起键",10,10).at(10);
    double total = 0;
    for (Key k = 1; k < 150; ++k) total += raw(exp,k);
    cout << "<section id='growth'><h2><span>01</span>50 之后，哪条曲线变陡了？</h2>"
         << "<p>从 40 到 50，再从 50 到 60，经验条每十级";
    const auto before = raw(exp,50)-raw(exp,40), after = raw(exp,60)-raw(exp,50);
    if (before == after) cout << "都增加 <b class='teal'>" << fmt(before);
    else cout << "分别增加 <b class='teal'>" << fmt(before) << "、" << fmt(after);
    cout << "</b> 点。同期标准战力每十键的增量从 <b class='red'>" << fmt(raw(power,50)-raw(power,40))
         << "</b> 变为 <b class='red'>" << fmt(raw(power,60)-raw(power,50)) << "</b>。变化的是标准表的增速，不是升级时发放的战力。</p><div class='plots'>";
    const std::vector<Key> ticks{10,20,30,40,50,60,70};
    plot(exp,"本级经验条 · 按角色等级","teal",ticks,false);
    plot(power,"标准战力 · 按推荐键","red",ticks,false);
    cout << "</div><p class='note'>虚线标出 50。两图分别按原值绘制，纵轴单位不同；推荐键不是入场等级，也不是玩家面板。</p>"
         << "<p class='finding'>10–" << html(linear.at("止键")) << " 级的经验条拟合为 <b>E(L) = " << html(linear.at("斜率"))
         << " × L " << (number(linear.at("截距")) < 0 ? "− " : "+ ") << fmt(std::abs(number(linear.at("截距"))))
         << "</b>，最大绝对误差为 " << html(linear.at("最大绝对误差")) << "。从 1 级零经验刚到 150 级要 <b>" << fmt(total)
         << "</b> 点，只累加 1–149 级；填满 150 级经验条还要 " << cell(*exp.at(150),"原值") << " 点。</p>";
    cout << "<details><summary>每十级看一次原值与增量</summary>";
    table("等级 / 键<th>本级经验条<th>较十级前增加<th>标准战力<th>较十键前增加");
    for (Key k = 10; k <= 150; k += 10) {
        cout << (k == 60 ? "<tr class='highlight'>" : "<tr>") << "<td>" << k;
        for (const auto* series : {&exp,&power})
            cout << "<td>" << fmt(raw(*series,k)) << "<td>" << (series->count(k-10) ? fmt(raw(*series,k)-raw(*series,k-10)) : "—");
        cout << "</tr>";
    }
    cout << endTable << "</details>";
    const auto worst = std::max_element(power.begin(),power.end(),[](const auto& a, const auto& b) {
        return std::abs(number(a.second->at("残差"))) < std::abs(number(b.second->at("残差")));
    });
    const auto& point = *worst->second;
    cout << "<h3>分段直线能否替代查表？</h3><p>每段用 <b>拟合值 = a × 键 + b</b>，残差为原值减拟合值。标准战力键 0–150 中，绝对残差最大的一处在键 "
         << worst->first << "：原值 " << cell(point,"原值") << "，拟合值 " << cell(point,"拟合值",6) << "，残差 " << html(point.at("残差"))
         << "。查具体档位以原值为准，不跨段外推。</p><p class='note'>下表含上限外配置。角色上限为 150，经验条 171–240 是默认值；标准键可超过角色上限。部位 1 金币指单件升到目标级的当次费用，非累计。<span class='mobile'>宽表可左右滑动。</span></p>";
    fits(segments,"经验条",240);
    fits(segments,"标准战力",200);
    fits(segments,"部位1金币",400);
    cout << "</section>";
}

struct Source {
    string label, unit;
    Series tiers;
    std::vector<Key> samples;
};

void attributesSection(const std::vector<Source>& sources, const Series& costs) {
    const auto& gear = sources.front().tiers;
    const auto attack = [&](Key k) { return number(gear.at(k)->at("攻击")); };
    const auto gold = [&](Key k) { return number(costs.at(k)->at("累计金币")); };
    double maximum = 0;
    for (const auto& s : sources) maximum = std::max(maximum,number(s.tiers.at(s.samples.back())->at("攻击")));
    cout << "<section id='attributes'><h2><span>02</span>八件强化的攻击点数，多少来自 +200 之后？</h2>"
         << "<p>八件都从 +200 升到 +380，强化攻击从 " << fmt(attack(200)) << " 增至 <b>" << fmt(attack(380))
         << "</b>，这 180 级贡献了目标强化攻击的 <b class='teal'>" << fmt(100*(attack(380)-attack(200))/attack(380),1)
         << "%</b>，也用掉了从零升到 +380 所需金币的 <a href='#cost'><b>" << fmt(100*(gold(380)-gold(200))/gold(380),1)
         << "%</b></a>。每档是已有点数，求净增只减起点，不把各档相加。</p>";
    table("来源 / 范围<th>示例档位<th class='bar'>攻击对照<th>攻击<th>防御<th>生命");
    for (const auto& s : sources) {
        const auto k = s.samples.back();
        const auto& r = *s.tiers.at(k);
        cout << "<tr><td><b>" << s.label << "</b><small>" << html(r.at("对象")) << "</small><td>" << k << s.unit
             << "<td class='bar'><svg aria-hidden='true'><rect width='100%' height='11' fill='#edf2f2'/><rect height='11' fill='var(--teal)' width='"
             << fmt(100*number(r.at("攻击"))/maximum,2) << "%'/></svg>";
        for (auto col : {"攻击","防御","生命"}) cout << "<td>" << cell(r,col);
        cout << "</tr>";
    }
    cout << endTable << "<p class='note'>横条只比攻击点数，四行独立取档，不代表同一玩家。装备强化不含本体；全身强化按角色下发的等级另查，不能由八件同级推定。+381 至 +400 有配置，但未证实能从当前突破界面到达。</p>"
         << "<p class='finding'><b>武装按槽位计算。</b>升级取单槽该级的属性。进阶按本阶尚未装入新材料计算，只含历阶材料和截至该阶的额外属性。更换武装不重复计算槽位。</p>"
         << "<details><summary>查看四种来源的起点与中间档</summary>";
    table("来源<th>档位<th>攻击<th>防御<th>生命");
    for (const auto& s : sources) {
        for (auto k : s.samples) {
            cout << "<tr><td>" << s.label << "<td>" << k << s.unit;
            for (auto col : {"攻击","防御","生命"}) cout << "<td>" << cell(*s.tiers.at(k),col);
            cout << "</tr>";
        }
    }
    cout << endTable << "</details></section>";
}

Key rebounds(const Series& costs) {
    Key count = 0;
    const Row* prev = nullptr;
    for (const auto& entry : costs) {
        const auto* row = entry.second;
        if (row->at(efficiency).empty()) { prev = nullptr; continue; }
        if (prev && integer(row->at("新增攻击"))*integer(prev->at("本级金币")) >
                    integer(prev->at("新增攻击"))*integer(row->at("本级金币"))) ++count;
        prev = row;
    }
    return count;
}

void stepTable(const Series& steps, const string& name) {
    const auto first = steps.begin()->first, last = steps.rbegin()->first;
    cout << "<h3>" << name << " · " << first-1 << " → " << last << " 级</h3><p class='note'>累计 " << cell(*steps.at(last),"累计金币")
         << " 金币。单步每万金币新增攻击从 " << cell(*steps.at(first),efficiency,2) << " 变为 " << cell(*steps.at(last),efficiency,2)
         << "，其间有 <b>" << rebounds(steps) << "</b> 次比上一步高。</p>";
    table("升级步骤<th>本级金币<th>累计金币<th>新增攻击<th>新增防御<th>新增生命<th>攻击 / 万金币");
    for (const auto& [k,r] : steps) {
        if (k != first && k != last && k != 21 && k % 20 != 0) continue;
        cout << (k == 21 ? "<tr class='highlight'>" : "<tr>") << "<td>" << k-1 << " → " << k;
        for (auto col : {"本级金币","累计金币","新增攻击","新增防御","新增生命"}) cout << "<td>" << cell(*r,col);
        cout << "<td><b>" << cell(*r,efficiency,2) << "</b></tr>";
    }
    cout << endTable;
}

void costSection(const Series& gear, const Series& slot) {
    cout << "<section id='cost'><h2><span>03</span>越往后升，每万金币增加的攻击就越少吗？</h2>"
         << "<p>整体走低，但并非每一步都下降。八件同步从 +19 到 +20，每万金币增加 " << cell(*gear.at(20),efficiency,2)
         << " 攻击；从 +20 到 +21，单步金币从 " << cell(*gear.at(20),"本级金币") << " 增至 " << cell(*gear.at(21),"本级金币")
         << "，新增攻击从 " << cell(*gear.at(20),"新增攻击") << " 增至 " << cell(*gear.at(21),"新增攻击") << "，每万金币收益反而回升到 <b>"
         << cell(*gear.at(21),efficiency,2) << "</b>。</p><div class='plots'>";
    plot(gear,"八件同步 · 攻击 / 万金币","teal",{1,80,160,240,320,380},true);
    plot(slot,"武装单槽 · 攻击 / 万金币","blue",{2,60,120,180,240,280},true);
    cout << "</div><p class='note'>横轴为升级目标级，纵轴用对数刻度，每向上一格为原来的 10 倍。逐级绘图，表格列出首步、每 20 级和升到 21 级的当步数据，不是每 20 级的合计。</p>"
         << "<p class='finding'><b>每万金币新增攻击 = 本步新增攻击 ÷ 本步金币 × 10,000。</b>八件按逐级成功计算，不含全身奖励；武装从已有的 1 级起算，只计升级。强化因子、突破装置与突破石、武装进阶材料都未折算成金币，不能据此判断哪条路线更划算。</p>";
    stepTable(gear,"八件同步强化");
    stepTable(slot,"武装单槽升级");
    cout << "</section></main><footer><a href='#top'>回到顶部 ↑</a>复查数据：formula points 与 formula segments（曲线）、attribute（属性）、investment（投入）。空项以 — 表示。<br>配置只描述给定条件下的数值，不预测实际战力、战斗伤害或养成天数。</footer></body></html>\n";
}
} // namespace

void modelReport(const fs::path& root) {
    const auto points = formula(root,false), segments = formula(root,true);
    const auto attrs = attribute(root), costs = investment(root);
    const auto exp = select(points.rows,"曲线","经验条","键",1,150);
    const auto power = select(points.rows,"曲线","标准战力","键",0,150);
    const auto gear = select(costs.rows,"系统","八件同步","目标级",1,380);
    const auto slot = select(costs.rows,"系统","武装升级","目标级",2,280);
    const std::vector<Source> sources{
        {"装备强化","级",select(attrs.rows,"来源","装备强化","档位",1,380),{1,100,200,300,380}},
        {"全身强化","级",select(attrs.rows,"来源","全身强化","档位",0,380),{0,100,200,300,380}},
        {"武装升级","级",select(attrs.rows,"来源","武装升级","档位",1,280),{1,70,140,210,280}},
        {"武装进阶","阶",select(attrs.rows,"来源","武装进阶","档位",0,27),{0,1,10,20,27}}};
    cout << page << "<a href='#growth'>标准战力 · 十键增量之比<strong>" << fmt((raw(power,60)-raw(power,50))/(raw(power,50)-raw(power,40)),2)
         << "×</strong>50 → 60 对比 40 → 50</a><a href='#attributes'>八件强化 · 攻击点数<strong>" << cell(*sources.front().tiers.at(380),"攻击")
         << "</strong>同步至 +380，不含全身强化</a><a href='#cost'>八件同步 · 单步收益回升<strong>" << rebounds(gear) << " 次</strong>按每万金币新增攻击比较</a></div></div>";
    growthSection(exp,power,segments.rows);
    attributesSection(sources,gear);
    costSection(gear,slot);
}
} // namespace hy
