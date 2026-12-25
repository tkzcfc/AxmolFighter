#include "models.hpp"

#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <stdexcept>

namespace hy {
namespace {
using std::cout;
using std::string;
using std::to_string;
using Count = long long;
using Series = std::map<Count, const Row*>;
constexpr const char* names[] = {"日常", "挂机", "购满"};

struct Scenario {
    const Row* ledger = nullptr;
    Series gaps, gear, slot;
};
using Profile = std::map<string, Scenario>;
using Profiles = std::array<Profile,16>;

Count value(const Row& r, const char* key) { return integer(r.at(key)); }

string fmt(Count v) {
    auto s = to_string(v);
    for (auto i = s.size(); i > 3 + size_t(v < 0); i -= 3) s.insert(i-3, ",");
    return s;
}

string cell(const Row& r, const char* key) {
    return r.at(key).empty() ? "—" : fmt(value(r,key));
}

// 轮数缺失是有需求而无供给，与武装不使用强化因子等不适用字段分开显示。
string rounds(const Row& r, const char* key) {
    return r.at(key).empty() ? "<span class='red'>无供给</span>" : cell(r,key);
}

Profiles index(const Table& ledger, const Table& gaps, const Table& costs) {
    Profiles profiles;
    for (const auto& r : ledger) {
        auto& p = profiles.at(value(r,"VIP"));
        if (!p.emplace(r.at("场景"),Scenario{&r,{},{},{}}).second)
            throw std::runtime_error("Duplicate budget scenario");
    }
    auto scenario = [&](const Row& r) -> Scenario& {
        return profiles.at(value(r,"VIP")).at(r.at("场景"));
    };
    for (const auto& r : gaps)
        if (!scenario(r).gaps.emplace(value(r,"起级"),&r).second)
            throw std::runtime_error("Duplicate coverage interval");
    for (const auto& r : costs) {
        auto& s = scenario(r);
        if (r.at("系统") != "八件同步" && r.at("系统") != "武装升级")
            throw std::runtime_error("Unknown upgrade system");
        auto& steps = r.at("系统") == "八件同步" ? s.gear : s.slot;
        if (!steps.emplace(value(r,"目标级"),&r).second)
            throw std::runtime_error("Duplicate upgrade target");
    }
    for (const auto& p : profiles) for (auto name : names) {
        const auto& s = p.at(name);
        if (s.gaps.size() != 15 || s.gear.size() != 380 || s.slot.size() != 279)
            throw std::runtime_error("Incomplete coverage data");
    }
    return profiles;
}

constexpr auto page = R"HTML(<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>资源收支与养成缺口 · 黑月数值分析</title>
<style>
:root{--ink:#122f37;--muted:#526a71;--paper:#f5f8f7;--line:#d8e2e2;--teal:#007767;--red:#bb4525;--blue:#335caf;scroll-padding-top:130px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.7 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}
nav,.picker,main,footer{width:min(1120px,92%);margin:auto}header{position:sticky;top:0;background:white;border-bottom:1px solid var(--line);z-index:3}
nav,nav a,summary,figcaption{display:flex;align-items:center;gap:1.5em}nav{height:58px;font-size:14px;font-weight:600}nav a:first-child{margin-right:auto;gap:10px;font-size:16px}
a{color:inherit;text-decoration:none}a:hover,summary:hover,.red{color:var(--red)}:focus-visible{outline:3px solid var(--blue);outline-offset:-2px}
.picker{display:grid;grid-template-columns:54px repeat(16,1fr);gap:6px;align-items:center;padding:0 0 12px;font-size:14px;font-weight:600}.picker label{text-align:center;background:var(--paper);border-radius:6px;line-height:32px;cursor:pointer}
.picker label:hover{background:#d9eee9}.choice{position:fixed;width:1px;height:1px;opacity:0;pointer-events:none}.view,.print{display:none}
h1,h2,h3,p,figure{margin:0}h1{font-size:clamp(30px,4vw,48px);letter-spacing:-.03em;line-height:1.3;margin:8px 0 22px}
h2{font-size:clamp(21px,3vw,26px);line-height:1.4}h2 span{font:600 .7em monospace;margin-right:14px}h3{font-size:18px;margin:22px 0 8px}
.intro{padding:34px 0 10px}.meta{letter-spacing:.05em;font-weight:600;font-size:14px}.meta,h2 span,.teal,footer a{color:var(--teal)}.blue{color:var(--blue)}
.stats,.charts{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.stats{border-block:1px solid var(--line);padding:18px 0;font-size:14px;color:var(--muted)}
.stats a+a{border-left:1px solid var(--line);padding-left:8%}.stats strong{display:block;color:var(--ink);font:650 clamp(26px,3vw,38px)/1.35 'Avenir Next',sans-serif;letter-spacing:-.03em}
.stats a:nth-child(2) strong{color:var(--red)}.stats a:hover strong{color:var(--teal)}section{margin-top:24px;background:white;border:1px solid var(--line);border-radius:14px;padding:clamp(16px,3vw,32px)}
p{margin:12px 0 18px}.charts{grid-template-columns:repeat(2,minmax(0,1fr));gap:26px;margin:16px 0}figcaption{justify-content:space-between;gap:4px;flex-wrap:wrap;font-weight:600}
.plot{display:block;width:100%;font-size:15px;fill:var(--muted)}.grid{stroke:var(--line)}.note,small,footer{font-size:14px;color:var(--muted);font-weight:400}.note{margin:12px 0}.finding{padding:12px 16px;background:#edf7f4;border-left:3px solid var(--teal);margin:16px 0}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap;text-align:right}th,td{padding:7px 9px;border-bottom:1px solid var(--line)}
th{font-size:13px;font-weight:600;color:var(--muted);background:var(--paper)}th:first-child,td:first-child{text-align:left}tr:hover td,.peak{background:#fff5eb}
.bar{width:26%}.bar svg{display:block;width:100%;min-width:100px;height:11px}.bill .bar{width:17%}details{border-top:1px solid var(--line);margin-top:12px}
summary{padding:12px 0;cursor:pointer;font-size:15px;font-weight:600;list-style:none;justify-content:space-between}summary::-webkit-details-marker{display:none}summary:after{content:'＋';color:var(--teal)}details[open]>summary:after{content:'−'}
footer{padding:26px 0 46px}footer a{float:right}.mobile{display:none}
@media screen and (max-width:840px){:root{scroll-padding-top:150px}body{font-size:15px}nav{height:50px;gap:8px;justify-content:space-between;font-size:13px}nav a:first-child{margin:0;font-size:14px;gap:5px}.picker{grid-template-columns:38px repeat(8,1fr);gap:4px;padding-bottom:8px}.picker b{grid-row:span 2}
.intro{padding:20px 0 0}.stats,.charts{grid-template-columns:1fr}.stats{gap:9px;padding:12px 0;font-size:13px}.stats a{display:grid;grid-template-columns:1fr auto;align-items:center}.stats a+a{border:none;padding:0}.stats strong{grid-row:1/3;grid-column:2;font-size:22px}
section{margin-top:18px}.plot{font-size:17px}.mobile{display:inline}th:first-child,td:first-child{position:sticky;left:0;background:var(--paper)}.finding{padding:10px 12px}}
@media screen and (max-width:355px){nav svg{display:none}.stats strong{font-size:19px}.stats{font-size:12px}}
@page{margin:12mm}@media print{body{font-size:10pt;background:white}main,footer{width:100%}header,.choice,.mobile,footer a,summary:after{display:none}.print{display:block}.intro{padding:0}h1{font-size:22pt;margin:3pt 0 7pt}h2{font-size:15pt}h3{font-size:11pt;margin:8pt 0 3pt}
.stats,.meta,.note,small,footer,summary{font-size:9pt}.stats strong{font-size:16pt}.stats,summary,footer{padding:5pt 0}section{margin:7pt 0;border:none;padding:0}#story details,.targets,#bill{break-before:page}
p,.finding,.charts,.note{margin:6pt 0}.finding{padding:4pt 8pt}.charts{gap:12pt}.plot{font-size:17px}.scroll{overflow:visible}th,td{font-size:8pt;line-height:1.35;padding:2pt}.bar svg{min-width:0}
details::details-content{content-visibility:visible;display:block}details{margin:0;break-inside:avoid}details .print{display:none}.targets details:first-child .print{display:block}.targets th,.targets td{line-height:1.18;padding:.55pt 2pt}.targets summary{padding:3pt 0}
h2,h3,summary{break-after:avoid}tr,figure,.finding,footer,.scroll{break-inside:avoid}}
)HTML";

// 单选框控制全篇同一 VIP，打印也只展开当前档，跨档账单始终完整保留。
void header(const Profiles& profiles) {
    cout << page;
    for (size_t i = 0; i < profiles.size(); ++i) {
        const auto id = "#vip" + to_string(i);
        cout << id << ":checked~main .v" << i << "{display:block}" << id << ":checked~header .l" << i << "{background:var(--teal);color:white}"
             << id << ":focus-visible~header .l" << i << "{outline:2px solid var(--blue);outline-offset:2px}"
             << id << ":checked~main .bill .r" << i << "{background:#edf7f4;font-weight:600}\n";
    }
    cout << "</style></head><body id='top'>";
    for (size_t i = 0; i < profiles.size(); ++i)
        cout << "<input class='choice' type='radio' name='vip' id='vip" << i << "' aria-label='VIP " << i << "'" << (i == 0 ? " checked" : "") << ">";
    cout << R"HTML(<header><nav aria-label="报告目录"><a href="#top"><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#story">主线缺口</a><a href="#gear">强化瓶颈</a><a href="#bill">加购账单</a></nav><div class="picker"><b>VIP</b>)HTML";
    for (size_t i = 0; i < profiles.size(); ++i)
        cout << "<label for='vip" << i << "' class='l" << i << "'>" << i << "</label>";
    cout << "</div></header><main><div class='intro'><div class='meta'>专题 18　/　单轮资源预算</div><h1>资源收支与养成缺口</h1>";
}

void table(const string& headings) {
    cout << "<div class='scroll' tabindex='0'><table><thead><tr><th>" << headings << "</tr></thead><tbody>";
}
constexpr auto endTable = "</tbody></table></div>";

void cells(const Row& row, std::initializer_list<const char*> keys) {
    for (auto key : keys) cout << "<td>" << cell(row,key);
}

void bar(Count first, Count second, Count scale, const char* color) {
    const auto width = [scale](Count n) { return to_string(scale ? 100.0*n/scale : 0.0) + "%"; };
    cout << "<td class='bar'><svg aria-hidden='true'><rect width='100%' height='11' fill='#edf2f2'/><rect height='11' width='" << width(first)
         << "' fill='var(--teal)'/><rect height='11' x='" << width(first) << "' width='" << width(second) << "' fill='var(--" << color << ")'/></svg>";
}

template<class Render>
void views(const Profiles& profiles, Render render) {
    for (size_t i = 0; i < profiles.size(); ++i) {
        cout << "<div class='view v" << i << "'><b class='print'>VIP " << i << "</b>";
        render(profiles[i]);
        cout << "</div>";
    }
}

auto shortfalls(const Series& gaps, const char* key) {
    return std::count_if(gaps.begin(),gaps.end(),[&](const auto& item) { return value(*item.second,key) > 0; });
}

const Row& peak(const Series& gaps) {
    return *std::max_element(gaps.begin(),gaps.end(),[](const auto& a, const auto& b) {
        return value(*a.second,"经验缺口") < value(*b.second,"经验缺口");
    })->second;
}

string range(const Row& r) { return cell(r,"起级") + " → " + cell(r,"终级"); }

string limit(const Row& r) {
    if (r.at("因子轮数").empty()) return "因子无供给";
    if (r.at("金币轮数").empty()) return "金币无供给";
    const auto gold = value(r,"金币轮数"), factors = value(r,"因子轮数");
    if (gold == factors) return "轮数相同";
    return gold > factors ? "金币" : "因子";
}

void summary(const Profile& p) {
    const auto& daily = p.at("日常").gaps;
    const auto& worst = peak(daily);
    const auto& gear = *p.at("挂机").gear.rbegin()->second;
    cout << "<div class='stats'><a href='#story'>日常 · 体力不足的区间<strong>" << shortfalls(daily,"体力缺口") << " / " << daily.size()
         << "</strong>各区间独立计算，每关打一次</a><a href='#story'>日常 · 单轮后最大经验缺口<strong>" << cell(worst,"经验缺口")
         << "</strong>" << range(worst) << " 级　/　" << cell(worst,"关数") << " 关</a><a href='#gear'>挂机 · 八件同步至 +" << cell(gear,"目标级")
         << "<strong>" << rounds(gear,"已建模资源轮数") << " 轮</strong>限制项：" << limit(gear) << "　/　不含突破材料</a></div>";
}

void intervals(const Series& gaps) {
    const auto& worst = peak(gaps);
    Count scale = 0;
    for (const auto& entry : gaps) scale = std::max(scale,value(*entry.second,"差额"));
    table("等级区间<th>需体力<th>体力缺口<th>主线后差额<th class='bar'>本轮补入 / 仍缺<th>经验缺口<th>补差轮数");
    for (const auto& item : gaps) {
        const auto& r = *item.second;
        cout << (&r == &worst ? "<tr class='peak'>" : "<tr>") << "<td>" << range(r) << "<td>" << cell(r,"体力")
             << "<td class='" << (value(r,"体力缺口") ? "red" : "teal") << "'>" << cell(r,"体力缺口") << "<td>" << cell(r,"差额");
        const auto missing = value(r,"经验缺口");
        bar(std::max(0LL,value(r,"差额"))-missing,missing,scale,"red");
        cout << "<td><b>" << fmt(missing) << "</b><td>" << rounds(r,"补差轮数") << "</tr>";
    }
    cout << endTable;
}

void story(const Profile& p) {
    const auto& daily = p.at("日常");
    const auto& r = peak(daily.gaps);
    cout << "<p>日常一轮有 <b class='teal'>" << cell(*daily.ledger,"毛体力") << " 体力</b>，每日任务和活跃箱分别给 " << cell(*daily.ledger,"日常经验")
         << " 和 " << cell(*daily.ledger,"活跃经验") << " 经验。逐段比较，有 <b class='red'>" << shortfalls(daily.gaps,"经验缺口")
         << "</b> 段还缺经验。毛体力是本轮来源合计，不是面板上限，也不计自然恢复。</p>";
    table("场景<th>毛体力<th>体力不足区间<th>经验合计<th>经验不足区间<th>最大经验缺口");
    for (auto name : names) {
        const auto& s = p.at(name);
        cout << "<tr><td>" << name << "<td>" << cell(*s.ledger,"毛体力") << "<td>" << shortfalls(s.gaps,"体力缺口") << " / " << s.gaps.size()
             << "<td>" << cell(*s.ledger,"经验合计") << "<td>" << shortfalls(s.gaps,"经验缺口") << " / " << s.gaps.size()
             << "<td>" << cell(peak(s.gaps),"经验缺口") << "</tr>";
    }
    cout << endTable << "<p class='finding'>以日常 <b>" << range(r) << " 级</b>为例：升级需 " << cell(r,"升级经验") << "，扣除关卡 " << cell(r,"关卡经验")
         << " 和前置任务 " << cell(r,"任务经验") << " 后还差 " << cell(r,"差额") << "。再补一轮 " << cell(r,"经验合计") << "，仍缺 <b>" << cell(r,"经验缺口")
         << "</b>。关卡经验已计入，不再把剩余体力换成经验。</p>"
         << "<h3>日常 · 每段单独分配一轮预算</h3><p class='note'>含起点关，不含终点关。<b class='teal'>■ 本轮补入</b> 与 <b class='red'>■ 剩余经验缺口</b> 合为主线后所缺经验，各行同一尺度。补差轮数从主线后差额算起，包含本轮。</p>";
    intervals(daily.gaps);
}

void storyDetails(const Profile& p) {
    const auto& daily = p.at("日常");
    table("等级区间<th>关数<th>升级经验<th>关卡经验<th>任务经验<th>日常 · 体力 / 经验<th>挂机 · 体力 / 经验<th>购满 · 体力 / 经验");
    for (const auto& [k,row] : daily.gaps) {
        cout << "<tr><td>" << range(*row);
        cells(*row,{"关数","升级经验","关卡经验","任务经验"});
        for (auto name : names) {
            const auto& gap = *p.at(name).gaps.at(k);
            cout << "<td>" << rounds(gap,"体力轮数") << " / " << rounds(gap,"补差轮数");
        }
        cout << "</tr>";
    }
    cout << endTable;
}

// 两图共享纵轴。缺供给的目标不画点，也不与相邻目标连线。
void curves(const Series& rows, const char* name, Count step) {
    const auto last = rows.rbegin()->first;
    const auto x = [last](Count k) { return 62 + 410.0*(k-1)/(last-1); };
    const auto& end = *rows.rbegin()->second;
    // 只标注末尾连续区间，以免向上取整造成的早期平局或多次交叉被误读成唯一切换点。
    const auto binding = limit(end);
    auto from = last;
    for (auto it = rows.rbegin(); it != rows.rend() && limit(*it->second) == binding; ++it)
        from = it->first;
    cout << "<figure><figcaption>" << name << "<small>+" << from;
    if (from != last) cout << " 至 +" << last;
    cout << "：" << binding << (binding == "金币" || binding == "因子" ? "所需轮数更多" : "") << "</small></figcaption>"
         << "<svg class='plot' viewBox='0 0 500 228' role='img'><title>" << name << "：升到 +" << last << "，金币需 " << cell(end,"金币轮数")
         << " 轮，因子需 " << cell(end,"因子轮数") << " 轮</title>";
    for (Count i = 0; i <= 4; ++i) {
        const auto y = 190 - i*42;
        cout << "<path class='grid' d='M62 " << y << "h410'/><text x='53' text-anchor='end' y='" << y+5 << "'>" << fmt(step*i) << "</text>";
    }
    for (Count k : {1,80,160,240,320,380}) cout << "<text x='" << x(k) << "' y='216' text-anchor='middle'>" << k << "</text>";
    for (bool gold : {true,false}) {
        const auto key = gold ? "金币轮数" : "因子轮数";
        cout << "<path stroke='var(--" << (gold ? "teal" : "blue") << ")' stroke-width='2.6' fill='none' " << (gold ? "" : "stroke-dasharray='6 4'") << " d='";
        bool start = true;
        for (const auto& [k,r] : rows) {
            if (r->at(key).empty()) { start = true; continue; }
            cout << (start ? 'M' : 'L') << x(k) << ' ' << 190-42.0*value(*r,key)/step;
            start = false;
        }
        cout << "'/>";
    }
    cout << "</svg></figure>";
}

void checkpoints(const Scenario& s) {
    table("八件同步<th>累计金币<th>金币缺口<th>攻 / 防因子需求<th>攻 / 防因子缺口<th>装置 / 突破石<th>限制项<th>已建模轮数");
    for (const auto& [k,r] : s.gear) {
        if (k != 1 && k != 380 && k % 50) continue;
        cout << "<tr><td>+" << k;
        cells(*r,{"累计金币","金币缺口"});
        cout << "<td>" << cell(*r,"累计攻击因子") << " / " << cell(*r,"累计防御因子") << "<td>" << cell(*r,"攻击因子缺口") << " / " << cell(*r,"防御因子缺口")
             << "<td>" << cell(*r,"累计突破装置") << " / " << cell(*r,"累计强化突破石") << "<td>" << limit(*r) << "<td>" << rounds(*r,"已建模资源轮数") << "</tr>";
    }
    cout << endTable;
    table("武装单槽<th>累计金币<th>金币缺口<th>金币轮数<th>所需武装阶<th>历阶安装件数");
    for (const auto& [k,r] : s.slot) {
        if (k != 2 && k != 280 && k % 50) continue;
        cout << "<tr><td>" << k << " 级";
        cells(*r,{"累计金币","金币缺口"});
        cout << "<td>" << rounds(*r,"金币轮数");
        cells(*r,{"所需武装阶","历阶安装件数"});
        cout << "</tr>";
    }
    cout << endTable;
}

void gear(const Profile& p) {
    const auto& hang = *p.at("挂机").gear.rbegin()->second;
    const auto& full = *p.at("购满").gear.rbegin()->second;
    cout << "<p>八件从零同步强化到 +380，要 <b>" << cell(hang,"累计金币") << " 金币</b>，攻击和防御因子分别要 " << cell(hang,"累计攻击因子") << "、"
         << cell(hang,"累计防御因子") << "。挂机场景需 <b>" << rounds(hang,"已建模资源轮数") << " 轮</b>，购满需 <b>" << rounds(full,"已建模资源轮数")
         << " 轮</b>。同一轮可同时获得金币和因子，所以比较轮数取大值，不相加。</p>";
    table("场景<th>基础金币 / 轮<th>攻 / 防因子每轮<th>金币轮数<th>因子轮数<th>限制项<th>八件 +380<th>武装 280 级");
    for (auto name : names) {
        const auto& s = p.at(name);
        const auto& end = *s.gear.rbegin()->second;
        cout << "<tr><td>" << name << "<td>" << cell(*s.ledger,"基础金币合计") << "<td>" << cell(*s.ledger,"攻击因子") << " / " << cell(*s.ledger,"防御因子")
             << "<td class='teal'>" << rounds(end,"金币轮数") << "<td class='blue'>" << rounds(end,"因子轮数") << "<td>" << limit(end)
             << "<td><b>" << rounds(end,"已建模资源轮数") << "</b><td>" << rounds(*s.slot.rbegin()->second,"金币轮数") << "</tr>";
    }
    cout << endTable << "<p class='note'>最后两列是分别投入全部预算的轮数。武装单槽从 1 级起，只算金币。正需求没有对应收入时标为“无供给”，不是 0 轮。</p>"
         << "<h3>八件同步 · 各目标级需要多少轮？</h3><p class='note'><b class='teal'>━ 金币</b>　<b class='blue'>┄ 因子</b>（攻防两项取较大轮数）。横轴为目标级，纵轴为从零起算的轮数，位置越高限制越大。</p><div class='charts'>";
    Count high = 0;
    for (auto r : {&hang,&full}) for (auto key : {"金币轮数","因子轮数"})
        if (!r->at(key).empty()) high = std::max(high,value(*r,key));
    for (auto name : {"挂机","购满"}) curves(p.at(name).gear,name,std::max(1LL,(high+399)/400)*100);
    const auto& slot = *p.at("挂机").slot.rbegin()->second;
    cout << "</div><p class='finding'>轮数之外，八件 +380 还需突破装置 " << cell(hang,"累计突破装置") << "、强化突破石 " << cell(hang,"累计强化突破石")
         << "。武装单槽 280 级需达到 " << cell(slot,"所需武装阶") << " 阶，历阶安装 " << cell(slot,"历阶安装件数")
         << " 件材料。这些只列需求，未计算来源，不能据此判断能否升到目标档。</p>";
}

void ledgerView(const Profile& p) {
    const auto& full = *p.at("购满").ledger;
    cout << "<p>当前 VIP " << cell(full,"VIP") << " 购满体力花 " << cell(full,"购体支出18002") << "，快挂花 " << cell(full,"快挂支出18002")
         << "，共 <b>" << cell(full,"支出18002") << " 黯晶</b>。本轮收入 " << cell(full,"收入18002") << "，净额 <b>" << cell(full,"净额18002")
         << "</b>。存钱罐另标 <b class='red'>" << cell(full,"存钱罐标价diamond") << " diamond</b>，不计入黯晶支出。</p>";
    table("场景<th>面板上限<th>购体次数<th>毛体力<th>存钱罐次数<th>挂机段数<th>快挂次数<th>黯晶收入<th>黯晶支出<th>黯晶净额");
    for (auto name : names) {
        cout << "<tr><td>" << name;
        cells(*p.at(name).ledger,{"面板上限","购体次数","毛体力","存钱罐次数","挂机段数","快挂次数","收入18002","支出18002","净额18002"});
        cout << "</tr>";
    }
    cout << endTable;
}

void goldDetails(const Profile& p) {
    table("场景<th>存钱罐金币<th>挂机金币<th>快挂金币<th>基础金币合计<th>快挂额外预览（不计）");
    for (auto name : names) {
        cout << "<tr><td>" << name;
        cells(*p.at(name).ledger,{"存钱罐金币","挂机金币","快挂金币","基础金币合计","快挂额外金币预览"});
        cout << "</tr>";
    }
    cout << endTable;
}

void bills(const Profiles& profiles) {
    Count maximum = 0, negative = 0;
    for (const auto& p : profiles) {
        const auto& r = *p.at("购满").ledger;
        maximum = std::max(maximum,value(r,"支出18002"));
        negative += value(r,"净额18002") < 0;
    }
    cout << "<h3>各 VIP 购满时的收支</h3><p class='note'>每档从未使用开始，按次累加标价。<b class='teal'>■ 购体</b> 与 <b class='blue'>■ 快挂</b> 均用黯晶（18002）。有 "
         << negative << " 档黯晶支出超过本轮收入。最后一列独立计价，不作换算。</p><div class='bill'>";
    table("VIP<th>购体次数<th>购体支出<th>快挂次数<th>快挂支出<th class='bar'>黯晶支出构成<th>总支出<th>收入<th>净额<th>存钱罐 diamond");
    for (const auto& p : profiles) {
        const auto& r = *p.at("购满").ledger;
        cout << "<tr class='r" << value(r,"VIP") << "'><td>" << cell(r,"VIP");
        cells(r,{"购体次数","购体支出18002","快挂次数","快挂支出18002"});
        bar(value(r,"购体支出18002"),value(r,"快挂支出18002"),maximum,"blue");
        cells(r,{"支出18002","收入18002"});
        cout << "<td class='" << (value(r,"净额18002") < 0 ? "red" : "teal") << "'>" << cell(r,"净额18002") << "<td>" << cell(r,"存钱罐标价diamond") << "</tr>";
    }
    cout << endTable << "</div>";
}
} // namespace

void flowReport(const fs::path& root) {
    const auto ledger = economy(root,{});
    const auto gaps = coverage(root,ledger,true);
    const auto costs = coverage(root,ledger,false);
    const auto profiles = index(ledger.rows,gaps.rows,costs.rows);
    header(profiles);
    views(profiles,summary);
    cout << "<p class='note'><b>日常</b>：假设功能已开，按时领两餐、完成每日任务 10 次、领满 160 分经验箱且经验未截断、在线 60 分钟，存钱罐只用开头连续免费次数。"
            "<b>挂机</b>：再加界限第 100 层一次 12 小时挂机和首次快挂。<b>购满</b>：保留这次挂机，快挂改为用满基础次数，购体和存钱罐也用满。三种场景分别计算。</p>"
            "<p class='note'>缺口只扣一轮。轮数 = 原需求 ÷ 单轮供给，向上取整；不代表天数、实际到账或可达性。<span class='mobile'>宽表可左右滑动。</span></p></div>"
            "<section id='story'><h2><span>01</span>体力够打一遍，经验就够升级吗？</h2>";
    views(profiles,story);
    // 折叠状态由所有档位共用，切换 VIP 时保留读者已打开的明细。
    cout << "<details><summary>核对各段经验来源与三种场景的轮数</summary>";
    views(profiles,storyDetails);
    cout << "</details></section><section id='gear'><h2><span>02</span>八件同步强化，金币和因子哪个更紧缺？</h2>";
    views(profiles,gear);
    cout << "<div class='targets'>";
    for (auto name : names) {
        cout << "<details><summary>" << name << " · 目标档需求与单轮缺口</summary>";
        views(profiles,[name](const Profile& p) { checkpoints(p.at(name)); });
        cout << "</details>";
    }
    cout << "</div></section><section id='bill'><h2><span>03</span>用满次数，黯晶花在哪里？</h2>";
    views(profiles,ledgerView);
    cout << "<details><summary>核对基础金币，另看快挂额外预览</summary>";
    views(profiles,goldDetails);
    cout << "<p class='note'>基础金币还包括每日任务与在线奖励。快挂额外金币仅供预览，不计入基础金币或升级预算。</p></details>";
    bills(profiles);
    cout << "</section></main><footer><a href='#top'>回到顶部 ↑</a>来源：单轮资源收支、主线区间覆盖与养成投入覆盖。只比较已列资源，不假设额外掉落或货币兑换。</footer></body></html>\n";
}
} // namespace hy
