#include "models.hpp"
#include "progression.hpp"

#include <algorithm>
#include <array>
#include <iostream>
#include <optional>
#include <stdexcept>
#include <string_view>

namespace hy {
namespace {
using Count = long long;
using std::cout;
using std::string;
using std::string_view;
using std::to_string;

constexpr int dayCount = 30;
constexpr std::array milestones{1, 3, 7, 15, 30};

struct Scenario {
    const char* name;
    const char* hint;
    const char* dash;
};

constexpr std::array<Scenario, 4> scenarios{{
    {"仅主线", "每日 2 餐、200 体力；不计其他外部经验。", "none"},
    {"日常", "与挂机采用相同的每日外部经验和体力。", "8 4"},
    {"挂机", "与日常同经验同体力；计入挂机资源。", "2 4"},
    {"挂机＋材料", "挂机另加人为设定的每日 8 个突破装置，不加强化突破石。", "10 4 2 4"},
}};
constexpr std::array resourceNames{"金币", "攻击因子", "防御因子", "突破装置", "强化突破石"};

struct RoleStats { Count attack, defense, hp; };

struct NextStage {
    Count copy, level, levelGap, stamina, staminaGap, recommended;
    std::optional<Count> xpGap;
    bool aboveCap;
    string missingTasks, missingCopies;
};

struct Material { Count required, owned, missing; };
struct NextUpgrade {
    Count target;
    std::array<Material, resourceNames.size()> resources;
};

struct Day {
    Count startingLevel, level, levelCap, xp, xpBar, outsideXp, stageXp, taskXp, discardedXp;
    Count staminaIn, staminaSpent, staminaAfterMain, staminaKept;
    Count newClears, clears, enhancement, newEnhancements, standardPower;
    std::optional<Count> firstNewCopy, lastCopy;
    RoleStats standard, gain;
    std::optional<NextStage> nextStage;
    std::optional<NextUpgrade> nextUpgrade;
};

using Timeline = std::array<Day, dayCount>;
using Report = std::array<Timeline, scenarios.size()>;

Count value(const Row& row, const string& key) { return integer(row.at(key)); }

std::optional<Count> optionalValue(const Row& row, const char* key) {
    return row.at(key).empty() ? std::nullopt : std::optional<Count>{value(row, key)};
}

Day projectDay(const Row& row, const Table& route) {
    Day d{};
    d.startingLevel = value(row, "期初等级");
    d.level = value(row, "期末等级");
    d.levelCap = value(row, "等级上限");
    d.xp = value(row, "期末本级经验");
    d.xpBar = value(row, "期末本级经验条");
    d.outsideXp = value(row, "日常经验") + value(row, "活跃经验") + value(row, "每日额外经验");
    d.stageXp = value(row, "关卡经验");
    d.taskXp = value(row, "任务经验");
    d.discardedXp = value(row, "弃置经验");
    d.staminaIn = value(row, "毛体力");
    d.staminaSpent = value(row, "主线体力支出");
    d.staminaAfterMain = value(row, "主线后体力");
    d.staminaKept = value(row, "期末体力");
    d.newClears = value(row, "当日通关");
    d.clears = value(row, "累计通关");
    if (d.newClears) d.firstNewCopy = value(route.at(d.clears - d.newClears), "原键");
    if (d.clears) d.lastCopy = value(route.at(d.clears - 1), "原键");
    d.enhancement = value(row, "八件同步强化级");
    d.newEnhancements = value(row, "当日同步强化步数");
    d.standardPower = value(row, "标准战力");
    d.standard = {value(row, "标准攻"), value(row, "标准防"), value(row, "标准生命")};
    d.gain = {value(row, "强化增攻"), value(row, "强化增防"), value(row, "强化增生命")};

    if (const auto copy = optionalValue(row, "下关副本")) {
        d.nextStage = NextStage{
            *copy, value(row, "下关所需等级"), value(row, "下关差等级"), value(row, "下关所需体力"),
            value(row, "下关差体力"), value(row, "下关推荐战力"), optionalValue(row, "下关差到级经验"),
            value(row, "下关等级超上限") != 0, row.at("下关缺任务"), row.at("下关缺前置副本")};
    }
    if (const auto target = optionalValue(row, "下步强化目标")) {
        d.nextUpgrade = NextUpgrade{*target, {}};
        for (size_t i = 0; i < resourceNames.size(); ++i) {
            const string name = resourceNames[i];
            d.nextUpgrade->resources[i] = {value(row, "下步所需" + name), value(row, "期末" + name),
                                           value(row, "下步缺" + name)};
        }
    }
    return d;
}

Report project(const Dataset& data, const Table& route) {
    Report report{};
    std::array<std::array<bool, dayCount>, scenarios.size()> seen{};
    for (const auto& row : data.rows) {
        const auto scenario = std::find_if(scenarios.begin(), scenarios.end(), [&](const Scenario& s) {
            return row.at("场景") == s.name;
        });
        if (scenario == scenarios.end() || value(row, "VIP") != 0)
            throw std::runtime_error("Unexpected simulation report scenario or VIP");
        const auto s = static_cast<size_t>(scenario - scenarios.begin());
        const auto day = value(row, "天");
        if (day < 1 || day > dayCount || seen[s][day - 1])
            throw std::runtime_error("Unexpected or repeated simulation report day");
        seen[s][day - 1] = true;
        report[s][day - 1] = projectDay(row, route);
    }
    for (const auto& flags : seen)
        if (std::find(flags.begin(), flags.end(), false) != flags.end())
            throw std::runtime_error("Incomplete simulation report timeline");
    return report;
}

string escape(string_view text) {
    string out;
    for (const char c : text) {
        switch (c) {
            case '&': out += "&amp;"; break;
            case '<': out += "&lt;"; break;
            case '>': out += "&gt;"; break;
            case '"': out += "&quot;"; break;
            case '\'': out += "&#39;"; break;
            default: out += c;
        }
    }
    return out;
}

string fmt(Count value) {
    auto text = to_string(value);
    for (auto i = text.size(); i > 3 + size_t(value < 0); i -= 3) text.insert(i - 3, ",");
    return text;
}

string ids(string_view value) {
    string out;
    for (char c : value) {
        if (c == '|') out += "、";
        else out += c;
    }
    return escape(out);
}

string copyId(const std::optional<Count>& copy) { return copy ? to_string(*copy) : "—"; }
string padded(int value) { return (value < 10 ? "0" : "") + to_string(value); }

constexpr auto opening = R"HTML(<!doctype html>
<html lang="zh-CN" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>开荒 30 天 · 黑月成长轨迹</title>
<style>
:root{color-scheme:light;--paper:#f5f4ed;--sheet:#fffefa;--ink:#172822;--muted:#526157;--line:#dadfd5;--dark:#102620;--mint:#c9f561;--green:#345615;--soft:#edf3df;--focus:#6a33a2;--serif:Georgia,"Songti SC","Noto Serif CJK SC","SimSun",serif;--body:"Avenir Next","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
*,*::before,*::after{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.65 var(--body);font-variant-numeric:tabular-nums}h1,h2,h3,h4,p,figure,dl,dd{margin:0}a{color:inherit}button,select{font:inherit;color:inherit}button{cursor:pointer}button:disabled{cursor:default;opacity:.42}[hidden]{display:none!important}
.wrap{width:min(1240px,calc(100% - 96px));margin-inline:auto}.skip{position:absolute;z-index:4;inset:8px auto auto 8px;background:var(--mint);color:var(--dark);padding:8px 14px;transform:translateY(-150%)}.skip:focus{transform:none}:focus-visible{outline:3px solid var(--focus);outline-offset:3px}.top :focus-visible{outline-color:var(--mint)}
.s0{--track:#263b48}.s1{--track:#9b480c}.s2{--track:#087664}.s3{--track:#6945a4}
.top{overflow:hidden;background:var(--dark);color:#f2f7eb}.mast{min-height:66px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px 22px;border-bottom:1px solid #416154}.wordmark{display:flex;align-items:center;gap:10px;font-size:14px;font-weight:700;letter-spacing:.09em}.wordmark svg{width:23px;height:23px;color:var(--mint)}.mast nav{display:flex;flex-wrap:wrap;gap:8px 25px}.mast a{color:#dae8dc;text-decoration:none;font-size:13px}.mast a:hover{color:var(--mint);text-decoration:underline;text-underline-offset:4px}
.hero{position:relative;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(240px,.65fr);align-items:end;gap:44px;padding-block:44px 54px}.hero::after{content:"";position:absolute;pointer-events:none;inset:0 -5% 0 38%;background:repeating-linear-gradient(-31deg,transparent 0 31px,#b4dc8d19 32px,transparent 33px 49px);mask-image:linear-gradient(90deg,transparent,#000 55%);z-index:0}.hero>*{z-index:1}.eyebrow,.overline{font:700 12px/1.4 var(--body);letter-spacing:.12em}.eyebrow{color:var(--mint)}.overline{color:var(--green)}.hero h1{font:700 clamp(46px,7.5vw,100px)/1.02 var(--serif);letter-spacing:-.065em;margin:13px 0 19px}.hero h1 span{color:var(--mint);white-space:nowrap}.hero p{color:#cfded1;max-width:41em}.pulse{border-top:1px solid #99b385;padding:15px 16px 17px;background:#152e24e8;border-left:1px solid #4c694e;justify-self:end;max-width:340px}.pulse b{display:block;color:#f4faeb;font-size:23px;font-weight:650;margin:5px 0}.pulse p{font-size:14px}
main{padding-bottom:24px}.section{padding-block:31px 29px;border-bottom:1px solid var(--line);scroll-margin-top:12px}.section-hd{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.64fr);align-items:end;gap:13px 36px;margin-bottom:18px}.section-hd h2{font:700 clamp(28px,3.5vw,44px)/1.18 var(--serif);letter-spacing:-.045em;margin-top:4px}.section-hd p,.quiet,.scope p{color:var(--muted);font-size:14px}.scenario-grid,.mile-grid,.plot-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.scenario,.plate,.plot,.readout{border:1px solid var(--line);background:var(--sheet);min-width:0}.scenario{padding:14px 16px 13px;display:flex;flex-direction:column;border-top:3px solid var(--track)}.tag{display:inline-flex;align-items:center;gap:7px;color:var(--track);font-size:12px;font-weight:750;letter-spacing:.05em}.scenario h3{font-size:18px;font-weight:750;margin:3px 0 4px}.scenario p{color:var(--muted);font-size:13px;min-height:3.3em;margin-bottom:9px}.scenario-lv{font:700 clamp(31px,4.4vw,53px)/1.04 var(--serif);letter-spacing:-.06em;margin:auto 0 10px}.scenario-lv small{font-size:.47em;letter-spacing:0}.pair,.mini{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.pair div{border-top:1px solid var(--line);padding-top:5px}.pair dt,.mini dt,.details-stats dt{color:var(--muted);font-size:12px}.pair dd{font-size:17px;font-weight:700}.jump{font-weight:700;font-size:12px;align-self:flex-start;text-underline-offset:.23em;margin-top:7px;color:var(--green)}
.plot-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.plot{padding:12px 12px 10px}.plot figcaption{display:flex;gap:12px;align-items:baseline;justify-content:space-between;flex-wrap:wrap}.plot figcaption b{font-size:16px}.plot figcaption small{color:var(--muted);font-size:12px}.axis{display:block;width:100%;height:auto;margin:4px 0 2px;overflow:visible}.axis text{font:12px var(--body);fill:#536058}.axis .grid{stroke:var(--line);stroke-width:1;vector-effect:non-scaling-stroke}.axis .track{fill:none;stroke:var(--track);stroke-width:2.2;vector-effect:non-scaling-stroke;stroke-linecap:round;stroke-linejoin:round}.key{list-style:none;margin:0;padding:6px 0 0;border-top:1px solid var(--line);display:grid;gap:5px;font-size:12px;min-height:4.8em}.key li{display:flex;align-items:flex-start;gap:7px;line-height:1.45}.swatch{flex:none;margin-top:5px}.swatch line{stroke:var(--track);stroke-width:2.2;stroke-linecap:round}.overlap{color:var(--muted);display:inline-block;margin-left:.35em}
.switches,.detail-controls{margin:2px 0 13px;display:flex;gap:7px;align-items:center;flex-wrap:wrap}.switches button,.detail-controls button,.detail-controls select{background:var(--sheet);border:1px solid #a4b0a3;border-radius:3px;min-height:42px;padding:5px 11px}.switches button:hover:not([aria-pressed=true]),.detail-controls button:hover:not(:disabled){background:var(--soft)}.switches button[aria-pressed=true]{background:var(--dark);color:#fff;border-color:var(--dark);font-weight:700}.milestone-day{font:700 17px/1.2 var(--body);margin:4px 0 8px}.mile-panel+.mile-panel{margin-top:16px}.plate{border-top:3px solid var(--track);padding:10px 12px}.plate h4{display:flex;align-items:baseline;justify-content:space-between;gap:3px 10px;flex-wrap:wrap;font-size:15px;margin-bottom:6px}.plate h4 small{font-size:14px;color:var(--track);white-space:nowrap}.statgroup{border-top:1px solid var(--line);padding:6px 0 4px}.statgroup:last-child{margin-top:3px;background:var(--soft);border:none;padding:6px 7px}.statgroup b{font-size:12px}.mini div{display:flex;flex-wrap:wrap;justify-content:space-between;column-gap:4px}.mini dd{font-weight:650;font-size:12px}
.detail-controls{gap:9px 12px;margin-bottom:15px}.detail-controls label{font-weight:700;display:flex;align-items:center;gap:6px 8px}.detail-controls select{max-width:100%}.day-controls{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.day-controls button{min-width:42px;font-size:20px;line-height:1}.day-card{border:1px solid var(--line);background:var(--sheet);padding:clamp(12px,2vw,21px);border-top:3px solid var(--track);margin-bottom:10px}.day-heading{display:flex;align-items:center;justify-content:space-between;gap:6px 18px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:11px}.day-heading h3{font:700 24px/1.25 var(--serif)}.details-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px 12px;margin-bottom:12px}.details-stats dd{font-size:18px;font-weight:700}.details-stats small{display:block;font:12px/1.4 var(--body);color:var(--muted)}
.readouts{display:grid;grid-template-columns:1fr 1fr;gap:9px}.readout{padding:10px 11px}.readout h4{font:700 16px/1.35 var(--body);margin:0 0 5px}.readout p,.readout ul{font-size:13px;color:var(--muted)}.readout ul{padding-left:1.3em;margin:5px 0}.readout strong{color:var(--ink)}.readout .reason{border-left:3px solid var(--track);padding-left:9px}.sources{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px 10px;margin-top:6px}.sources dt{color:var(--muted);font-size:12px}.sources dd{font-weight:700;font-size:13px}.readout meter{width:100%;height:10px;display:block;margin:4px 0 7px;accent-color:var(--green)}
.materials,.log-table{width:100%;border-collapse:collapse;font-size:12px;text-align:right;line-height:1.4}.materials th,.materials td,.log-table th,.log-table td{padding:4px 5px;border-bottom:1px solid var(--line)}.materials th:first-child,.log-table th:first-child{text-align:left}.materials thead,.log-table thead{background:var(--soft)}.materials .gap{font-weight:750;color:#893a17}.log{margin:8px 0 10px;padding:7px 10px;border:1px solid var(--line);background:var(--sheet)}.log summary{padding:6px 0;cursor:pointer;font-weight:700}.log-table tbody tr:hover,.log-table tbody tr:focus-within{background:var(--soft)}.log-table thead th,.materials thead th{font-weight:700}.log-table a{font-weight:700;color:var(--green);text-underline-offset:.19em;display:inline-block;padding:5px 0}
.scope{display:grid;grid-template-columns:1fr 1fr;gap:12px 24px}.scope p{padding-left:10px;border-left:2px solid #b5c396}.scope strong{color:var(--ink)}footer{min-height:50px;display:flex;align-items:flex-start;justify-content:space-between;gap:12px;color:var(--muted);font-size:12px;padding-bottom:22px}.print-only{display:none}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}
@media screen and (max-width:1060px){.wrap{width:calc(100% - 56px)}.hero{gap:28px}.mile-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media screen and (max-width:790px){.wrap{width:calc(100% - 36px)}.hero{grid-template-columns:minmax(0,1fr);gap:18px;padding-block:31px}.pulse{justify-self:start}.section-hd{grid-template-columns:1fr;gap:5px}.scenario-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.plot-grid{grid-template-columns:1fr}.plot{padding:12px 14px}.axis{max-width:580px;margin-inline:auto}.key{min-height:auto}}
@media screen and (max-width:465px){.wrap{width:calc(100% - 24px)}.mast{align-items:flex-start;justify-content:center;flex-direction:column;padding-block:9px;gap:3px}.mast nav{gap:8px 17px}.mast nav a{padding-block:5px}.hero h1{font-size:clamp(40px,12.6vw,58px)}.section{padding-block:23px}.scenario{padding:9px 9px 10px}.scenario-grid,.mile-grid{gap:7px}.scenario h3{font-size:16px}.scenario p{min-height:5em}.scenario-lv{font-size:34px}.plate{padding:8px}.mini{grid-template-columns:minmax(0,1fr);row-gap:1px}.details-stats{gap:7px}.details-stats dd{font-size:15px}.readouts,.scope{grid-template-columns:1fr}.readout{padding:8px}.materials th,.materials td,.log-table th,.log-table td{padding-inline:3px}.jump{padding-block:4px}.switches{gap:4px}.switches button{font-size:13px;padding-inline:7px}}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}.hero>*{animation:arrive .45s ease-out both}.hero .pulse{animation-delay:.12s}@keyframes arrive{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}}
@page{margin:12mm}@media print{body{background:white;color:#161616;font-size:9pt}.wrap{width:100%}.top{color:#111;background:white}.top .mast,.hero::after,.jump,.switches,.detail-controls,.log,.skip,footer a,#no-script-note{display:none!important}html:not([data-enhanced]) .day-card:not([data-day='30']){display:none}.hero{padding:0 0 10pt;gap:16pt;grid-template-columns:1fr .7fr}.hero h1{font-size:32pt;margin:4pt 0}.hero h1 span,.hero p,.pulse p,.pulse b,.eyebrow{color:#111}.pulse{background:white;padding:4pt 6pt}.section{padding-block:10pt}.section-hd{margin-bottom:6pt;gap:8pt}.section-hd h2{font-size:19pt}.section-hd p,.quiet,.scope p{font-size:8pt}.scenario-grid,.mile-grid,.plot-grid{gap:5pt}.scenario,.plot,.plate,.readout{padding:5pt}.scenario h3{font-size:10pt}.scenario p{font-size:8pt;min-height:0}.scenario-lv{font-size:23pt}.plot figcaption b{font-size:9pt}.plot figcaption small,.key{font-size:7pt}.key{min-height:0}.mile-panel[hidden]{display:block!important}.mile-panel+.mile-panel{margin-top:7pt}.mile-panel,.scenario,.plot,.readout,.day-heading{break-inside:avoid}.milestone-day,h2{break-after:avoid}html[data-enhanced] .print-only{display:block}.day-card{padding:7pt}.day-card .print-only{font-size:8pt}.day-card h3{font-size:14pt}.readout p,.readout li,.materials,.mini dd,.mini dt{font-size:8pt}}
</style>
</head>
<body>
<a class="skip" href="#main">跳到报告正文</a>
<header class="top"><div class="wrap">
<div class="mast"><div class="wordmark"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M19 14a8 8 0 0 1-9-9 8.5 8.5 0 1 0 9 9Z" stroke="currentColor" stroke-width="1.8"/><path d="M16 3v7m-3.5-3.5h7" stroke="currentColor" stroke-width="1.4"/></svg>黑月数值分析</div>
<nav aria-label="报告目录"><a href="#comparison">成长曲线</a><a href="#milestones">属性里程碑</a><a href="#daily">每日追踪</a><a href="#scope">模拟口径</a></nav></div>
<div class="hero"><div><p class="eyebrow">开荒推演　/　VIP 0　/　四种情景</p><h1>开荒 <span>30 天</span><br>成长轨迹</h1><p>从 Lv.1 出发，比较普通主线首通、角色等级与八件同步强化。看相同的经验和体力如何走出相同进度，又在哪里拉开强化差距。</p></div>
)HTML";

constexpr auto closing = R"HTML(
<section class="section" id="scope"><div class="section-hd"><div><div class="overline">05 / 阅读口径</div><h2>模拟算了什么</h2></div><p>用相同口径比较四种供给，不把推演结果当成实玩记录。</p></div><div class="scope">
<p><strong>主线首通。</strong>只累计普通主线连续首通，不计扫荡、重试或其他难度；条件和体力满足时，假定首通成功。推荐战力不是入场门槛。</p>
<p><strong>属性参考。</strong>标准攻、防、生命、战力是等级标准值，不是实际面板；同步强化只列独立的攻、防、生命增量，不把两组数相加作为战力。</p>
<p><strong>模拟日。</strong>编号是预算和结算轮次，不是实测用时。体力缺口按当日推完主线时计算，跨日结转可能受上限影响。</p>
<p><strong>材料假设。</strong>挂机＋材料额外投放突破装置是为了看强化对资源的敏感度，不是已验证的掉落或固定产出。</p>
</div></section></main>
<footer class="wrap"><span>黑月数值分析 · VIP 0 开荒模拟 / 每日结算</span><a href="#top">回到顶部 ↑</a></footer>
<script>
(() => {
  const $ = id => document.getElementById(id);
  const milestones = Array.from(document.querySelectorAll('.mile-panel'));
  const switches = Array.from(document.querySelectorAll('[data-mile]'));
  function showMilestone(day) {
    milestones.forEach(panel => { panel.hidden = panel.dataset.day !== day; });
    switches.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.mile === day)));
    $('mile-status').textContent = `已显示第 ${day} 天的四种情景属性`;
  }
  switches.forEach(button => button.addEventListener('click', () => showMilestone(button.dataset.mile)));
  showMilestone(switches[switches.length - 1].dataset.mile);
  $('mile-controls').hidden = false;

  const scenario = $('scenario-choice');
  const day = $('day-choice');
  const prev = $('previous-day');
  const next = $('next-day');
  const cards = Array.from(document.querySelectorAll('.day-card'));
  const logs = Array.from(document.querySelectorAll('.log'));
  function showDay() {
    cards.forEach(card => { card.hidden = card.dataset.scenario !== scenario.value || card.dataset.day !== day.value; });
    logs.forEach(log => { log.hidden = log.dataset.scenario !== scenario.value; });
    prev.disabled = day.selectedIndex <= 0;
    next.disabled = day.selectedIndex >= day.options.length - 1;
    $('day-status').textContent = `已显示${scenario.selectedOptions[0].textContent}第 ${day.value} 天`;
  }
  scenario.addEventListener('change', showDay);
  day.addEventListener('change', showDay);
  const shiftDay = delta => {
    const source = delta > 0 ? next : prev;
    day.selectedIndex += delta;
    showDay();
    if (source.disabled) day.focus();
  };
  prev.addEventListener('click', () => shiftDay(-1));
  next.addEventListener('click', () => shiftDay(1));
  document.querySelectorAll('[data-jump-scenario]').forEach(link => link.addEventListener('click', event => {
    event.preventDefault();
    scenario.value = link.dataset.jumpScenario;
    showDay();
    scenario.focus({preventScroll:true});
    $('daily').scrollIntoView();
  }));
  document.querySelectorAll('[data-jump-day]').forEach(link => link.addEventListener('click', event => {
    event.preventDefault();
    day.value = link.dataset.jumpDay;
    showDay();
    $(`detail-${scenario.value}-${day.value}`).focus();
  }));
  showDay();
  $('detail-controls').hidden = false;
  $('no-script-note').hidden = true;
  document.documentElement.dataset.enhanced = '';
})();
</script>
</body></html>
)HTML";

void sectionHeader(string_view id, string_view index, string_view title, string_view description) {
    cout << "<section class='section' id='" << id << "'><div class='section-hd'><div><div class='overline'>"
         << index << "</div><h2>" << title << "</h2></div><p>" << description << "</p></div>\n";
}

void datum(string_view name, const string& value) {
    cout << "<div><dt>" << name << "</dt><dd>" << value << "</dd></div>";
}

int firstDay(const Timeline& timeline, Count Day::*metric, Count threshold) {
    const auto match = std::find_if(timeline.begin(), timeline.end(), [&](const Day& d) { return d.*metric >= threshold; });
    return match == timeline.end() ? 0 : static_cast<int>(match - timeline.begin()) + 1;
}

void hero(const Report& report) {
    cout << opening;
    constexpr Count referenceLevel = 30;
    const int day = firstDay(report[1], &Day::level, referenceLevel);
    const bool threeTogether = day && day == firstDay(report[2], &Day::level, referenceLevel) &&
                                day == firstDay(report[3], &Day::level, referenceLevel);
    cout << "<aside class='pulse'><div class='eyebrow'>同经验与体力 · 不同材料</div>";
    if (threeTogether) {
        const auto& milestone = report[1].at(day - 1);
        cout << "<b>三种情景在第 " << day << " 天达到 Lv." << referenceLevel << "</b>"
             << "<p>日常、挂机、挂机＋材料同日达到该等级。";
        if (milestone.firstNewCopy && report[2].at(day - 1).firstNewCopy == milestone.firstNewCopy &&
            report[3].at(day - 1).firstNewCopy == milestone.firstNewCopy) {
            cout << "当天从副本 " << *milestone.firstNewCopy << " 开始首通";
            if (milestone.lastCopy != milestone.firstNewCopy && report[2].at(day - 1).lastCopy == milestone.lastCopy &&
                report[3].at(day - 1).lastCopy == milestone.lastCopy)
                cout << "，推进至 " << *milestone.lastCopy;
            cout << "。";
        }
        cout << "</p>";
    } else {
        cout << "<b>从同一等级起步</b><p>先看等级和首通，再对照装备材料把八件同步强化推到哪里。</p>";
    }
    cout << "</aside></div></div></header><main id='main' class='wrap' tabindex='-1'>\n";
}

void snapshots(const Report& report) {
    sectionHeader("overview", "01 / 四种情景", "第 30 天结算", "首通末关是副本编号，不是通关数。同步强化等级指八个部位一起提升到的级别。");
    cout << "<div class='scenario-grid'>";
    for (size_t i = 0; i < scenarios.size(); ++i) {
        const auto& d = report[i].back();
        cout << "<article class='scenario s" << i << "'><span class='tag'>情景 " << padded(static_cast<int>(i) + 1)
             << "</span><h3>" << scenarios[i].name << "</h3><p>" << scenarios[i].hint
             << "</p><div class='scenario-lv'><small>Lv.</small> " << d.level << "</div><dl class='pair'>";
        datum("首通末关", copyId(d.lastCopy));
        datum("同步强化", "+" + fmt(d.enhancement));
        cout << "</dl><a class='jump' href='#daily' data-jump-scenario='" << i << "' aria-label='查看" << scenarios[i].name
             << "每日追踪'>每日追踪 ↘</a></article>\n";
    }
    cout << "</div></section>\n";
}

using Curves = std::array<std::array<Count, dayCount>, scenarios.size()>;

Count tickStep(Count maximum) {
    const Count approx = (maximum + 3) / 4;
    Count unit = 1;
    while (approx > unit * 10) unit *= 10;
    for (Count multiplier : {1, 2, 3, 4, 5, 10})
        if (multiplier * unit >= approx) return multiplier * unit;
    return unit;
}

void plot(const Report& report, Count Day::*metric, string_view title, string_view unit, int number) {
    Curves curves{};
    Count maximum = 1;
    std::array<std::vector<size_t>, scenarios.size()> groups;
    for (size_t i = 0; i < scenarios.size(); ++i) {
        for (int d = 0; d < dayCount; ++d) {
            curves[i][d] = report[i][d].*metric;
            maximum = std::max(maximum, curves[i][d]);
        }
        const auto match = std::find(curves.begin(), curves.begin() + i, curves[i]);
        groups[static_cast<size_t>(match - curves.begin())].push_back(i);
    }
    const Count step = tickStep(maximum), top = (maximum + step - 1) / step * step;
    constexpr int left = 34, right = 335, upper = 12, lower = 126;
    auto x = [](int day) { return left + (right - left) * day / (dayCount - 1); };
    auto y = [top](Count value) { return lower - (lower - upper) * value / top; };

    cout << "<figure class='plot'><figcaption><b>" << title << "</b><small>" << unit
         << "</small></figcaption><svg class='axis' viewBox='0 0 352 152' role='img' aria-labelledby='chart-title-"
         << number << " chart-description-" << number << "'>\n<title id='chart-title-" << number << "'>" << title
         << "随模拟日变化</title><desc id='chart-description-" << number << "'>横轴为第 1 至第 30 天。";
    for (size_t i = 0; i < scenarios.size(); ++i)
        cout << scenarios[i].name << "第 30 天：" << report[i].back().*metric << "。";
    if (std::any_of(groups.begin(), groups.end(), [](const auto& group) { return group.size() > 1; }))
        cout << "重合情景见图例，逐日数值见每日追踪。";
    cout << "</desc>\n";

    for (Count tick = 0; tick <= top; tick += step) {
        cout << "<path class='grid' d='M" << left << ' ' << y(tick) << 'H' << right << "'/><text x='28' y='"
             << y(tick) + 4 << "' text-anchor='end'>" << tick << "</text>";
    }
    for (int day : {1, 7, 15, 22, dayCount}) {
        cout << "<path class='grid' d='M" << x(day - 1) << ' ' << upper << 'V' << lower << "'/><text x='"
             << x(day - 1) << "' y='146' text-anchor='middle'>" << day << "</text>";
    }
    // 相同序列只绘一条线；图例保留所有情景，不让绘制顺序掩盖含义。
    for (size_t i = 0; i < groups.size(); ++i) {
        if (groups[i].empty()) continue;
        const auto& c = curves[i];
        cout << "<path class='track s" << i << "' stroke-dasharray='" << scenarios[i].dash << "' d='M"
             << x(0) << ' ' << y(c.front());
        for (int day = 1; day < dayCount; ++day) {
            if (c[day] != c[day - 1] || day == dayCount - 1) cout << 'H' << x(day);
            if (c[day] != c[day - 1]) cout << 'V' << y(c[day]);
        }
        cout << "'/><circle class='s" << i << "' style='fill:var(--track)' cx='" << x(dayCount - 1)
             << "' cy='" << y(c.back()) << "' r='3'/>\n";
    }
    cout << "</svg><ul class='key' aria-label='图例'>";
    for (size_t i = 0; i < groups.size(); ++i) {
        if (groups[i].empty()) continue;
        cout << "<li><svg class='swatch s" << i << "' width='24' height='5' viewBox='0 0 24 5' aria-hidden='true'>"
             << "<line x1='1' x2='23' y1='2.5' y2='2.5' stroke-dasharray='" << scenarios[i].dash << "'/></svg><span>";
        for (size_t j = 0; j < groups[i].size(); ++j) {
            if (j) cout << "、";
            cout << scenarios[groups[i][j]].name;
        }
        if (groups[i].size() > 1) cout << " <span class='overlap'>全程重合</span>";
        cout << "</span></li>";
    }
    cout << "</ul></figure>\n";
}

void comparisons(const Report& report) {
    sectionHeader("comparison", "02 / 走势对照", "三条成长轨迹", "横轴均为模拟日。完全一致的情景只画一条线，图例列出所有重合情景；普通主线按连续首通数绘制。");
    cout << "<div class='plot-grid'>";
    plot(report, &Day::level, "角色等级", "当日结算等级", 1);
    plot(report, &Day::clears, "普通主线累计首通", "累计副本数", 2);
    plot(report, &Day::enhancement, "八件同步强化", "八件均达到的强化级", 3);
    cout << "</div></section>\n";
}

void attributes(const RoleStats& stats, string_view prefix) {
    datum("攻击", string(prefix) + fmt(stats.attack));
    datum("防御", string(prefix) + fmt(stats.defense));
    datum("生命", string(prefix) + fmt(stats.hp));
}

void milestoneSection(const Report& report) {
    sectionHeader("milestones", "03 / 属性对照", "五个属性里程碑", "等级对应的标准值不是角色实际面板。下列强化增量只归于八件同步强化，两组属性分开阅读。");
    cout << "<div class='switches' id='mile-controls' role='group' aria-label='选择属性里程碑日' hidden>";
    for (int day : milestones)
        cout << "<button type='button' aria-controls='mile-" << day << "' aria-pressed='false' data-mile='"
             << day << "'>第 " << day << " 天</button>";
    cout << "</div><p class='sr-only' id='mile-status' role='status'></p>\n";
    for (int day : milestones) {
        cout << "<div class='mile-panel' id='mile-" << day << "' data-day='" << day << "'>"
             << "<h3 class='milestone-day'>第 " << day << " 天</h3><div class='mile-grid'>";
        for (size_t i = 0; i < scenarios.size(); ++i) {
            const auto& d = report[i][day - 1];
            cout << "<article class='plate s" << i << "'><h4>" << scenarios[i].name << "<small>Lv." << d.level
                 << "</small></h4><div class='statgroup'><b>等级标准参考</b><dl class='mini'>";
            attributes(d.standard, "");
            datum("战力", fmt(d.standardPower));
            cout << "</dl></div><div class='statgroup'><b>同步强化 +" << d.enhancement << " 的增量</b><dl class='mini'>";
            attributes(d.gain, "+");
            cout << "</dl></div></article>";
        }
        cout << "</div></div>\n";
    }
    cout << "</section>\n";
}

void routeReadout(const std::optional<NextStage>& entry) {
    cout << "<div class='readout'><h4>下一关 · 主线阻塞</h4>";
    if (!entry) {
        cout << "<p><strong>普通主线已完成。</strong>没有下一关。</p></div>";
        return;
    }
    const auto& next = *entry;
    cout << "<p><strong>副本 " << next.copy << "</strong>";
    if (next.recommended) cout << " · 推荐战力 " << fmt(next.recommended) << "（仅参考）";
    cout << "</p><ul class='reason'>";
    if (next.levelGap) {
        cout << "<li><strong>等级：</strong>需 Lv." << next.level << "，差 " << next.levelGap << " 级";
        if (next.xpGap) cout << "、" << fmt(*next.xpGap) << " 经验";
        if (next.aboveCap) cout << "；要求超出等级上限";
        cout << "</li>";
    }
    if (next.staminaGap)
        cout << "<li><strong>体力：</strong>需 " << fmt(next.stamina) << "，差 " << fmt(next.staminaGap) << "</li>";
    if (!next.missingTasks.empty()) cout << "<li><strong>任务条件：</strong>缺 " << ids(next.missingTasks) << "</li>";
    if (!next.missingCopies.empty()) cout << "<li><strong>前置副本：</strong>缺 " << ids(next.missingCopies) << "</li>";
    cout << "</ul></div>";
}

void upgradeReadout(const std::optional<NextUpgrade>& step) {
    cout << "<div class='readout'><h4>下步强化 · 材料缺口</h4>";
    if (!step) {
        cout << "<p><strong>已达模拟上限。</strong>无下一步强化。</p></div>";
        return;
    }
    cout << "<p>目标：<strong>八件同步 +" << step->target
         << "</strong>，只列本步用到的资源。</p><table class='materials'><caption class='sr-only'>下一步同步强化的材料需求与缺口</caption><thead><tr>"
            "<th scope='col'>资源</th><th scope='col'>所需</th><th scope='col'>持有</th><th scope='col'>缺口</th>"
            "</tr></thead><tbody>";
    for (size_t i = 0; i < resourceNames.size(); ++i) {
        const auto& m = step->resources[i];
        if (!m.required) continue;
        cout << "<tr><th scope='row'>" << resourceNames[i] << "</th><td>" << fmt(m.required) << "</td><td>" << fmt(m.owned)
             << "</td><td" << (m.missing ? " class='gap'>" : ">") << (m.missing ? fmt(m.missing) : "齐备") << "</td></tr>";
    }
    cout << "</tbody></table></div>";
}

void dayCard(const Day& d, size_t scenario, int day) {
    cout << "<article class='day-card s" << scenario << "' data-scenario='" << scenario << "' data-day='" << day
         << "' aria-labelledby='detail-" << scenario << '-' << day << "'><div class='day-heading'><h3 id='detail-" << scenario
         << '-' << day << "' tabindex='-1'>第 " << day << " 天 · " << scenarios[scenario].name << "</h3>"
         << "<span class='tag'>当日结算</span></div><dl class='details-stats'>";
    datum("角色等级", "Lv." + fmt(d.level) + "<small>当日 +" + fmt(d.level - d.startingLevel) + " 级</small>");
    string clears = fmt(d.clears) + " 关<small>当日 +" + fmt(d.newClears) + " · 末关 " + copyId(d.lastCopy) + "</small>";
    if (d.firstNewCopy && d.firstNewCopy != d.lastCopy)
        clears += "<small>当日从副本 " + copyId(d.firstNewCopy) + " 推进</small>";
    datum("累计首通", clears);
    datum("八件同步强化", "+" + fmt(d.enhancement) + "<small>当日 +" + fmt(d.newEnhancements) + " 步</small>");
    cout << "</dl><div class='readouts'>";
    routeReadout(d.nextStage);
    upgradeReadout(d.nextUpgrade);
    cout << "<div class='readout'><h4>等级经验</h4><p><strong>" << fmt(d.xp) << " / " << fmt(d.xpBar)
         << "</strong> 本级经验 · " << (d.level == d.levelCap ? "已达等级上限" : "距下一级 " + fmt(d.xpBar - d.xp) + " 经验")
         << "</p><meter aria-label='本级经验进度' min='0' max='" << d.xpBar << "' value='" << d.xp
         << "'></meter><dl class='sources'>";
    datum("外部", fmt(d.outsideXp));
    datum("关卡", fmt(d.stageXp));
    datum("任务", fmt(d.taskXp));
    if (d.discardedXp) datum("未计入", fmt(d.discardedXp));
    cout << "</dl></div><div class='readout'><h4>体力结算</h4><dl class='sources'>";
    datum("当日新入", fmt(d.staminaIn));
    datum("主线消耗", fmt(d.staminaSpent));
    datum("主线后剩余", fmt(d.staminaAfterMain));
    datum("结转次日", fmt(d.staminaKept));
    if (d.staminaAfterMain > d.staminaKept) datum("超上限弃置", fmt(d.staminaAfterMain - d.staminaKept));
    cout << "</dl></div></div></article>\n";
}

void dayLog(const Timeline& timeline, size_t scenario) {
    cout << "<details class='log' data-scenario='" << scenario << "'><summary>" << scenarios[scenario].name
         << " · 展开 30 天速查表</summary><table class='log-table'><caption class='sr-only'>" << scenarios[scenario].name
         << "每一天的结算</caption><thead><tr>"
            "<th scope='col'>天</th><th scope='col'>等级</th><th scope='col'>累计首通</th><th scope='col'>同步强化</th>"
            "</tr></thead><tbody>";
    for (int day = 1; day <= dayCount; ++day) {
        const auto& d = timeline[day - 1];
        cout << "<tr><th scope='row'><a data-jump-day='" << day << "' href='#detail-" << scenario << '-' << day
             << "'>第 " << day << " 天</a></th><td>Lv." << d.level << "</td><td>" << d.clears
             << "</td><td>+" << d.enhancement << "</td></tr>";
    }
    cout << "</tbody></table></details>\n";
}

void daily(const Report& report) {
    sectionHeader("daily", "04 / 每日查看", "逐日追踪", "选择情景和日期查看当天首通、卡关缘由，以及升下一步强化还缺什么。");
    cout << "<div class='detail-controls' id='detail-controls' hidden><label>情景 <select id='scenario-choice'>";
    for (size_t i = 0; i < scenarios.size(); ++i)
        cout << "<option value='" << i << "'>" << scenarios[i].name << "</option>";
    cout << "</select></label><div class='day-controls'><button id='previous-day' type='button' aria-label='前一天'>←</button>"
            "<label>模拟日 <select id='day-choice'>";
    for (int day = 1; day <= dayCount; ++day)
        cout << "<option value='" << day << '\'' << (day == dayCount ? " selected" : "") << ">第 " << day << " 天</option>";
    cout << "</select></label><button id='next-day' type='button' aria-label='后一天'>→</button></div></div>"
            "<p class='sr-only' id='day-status' role='status'></p><p class='print-only quiet'>仅打印当前选择的当日明细。</p>"
            "<p class='quiet' id='no-script-note'>全部明细已展开。可用下列速查表跳转到指定日期。</p>\n";
    for (size_t i = 0; i < scenarios.size(); ++i) dayLog(report[i], i);
    for (size_t i = 0; i < scenarios.size(); ++i)
        for (int day = 1; day <= dayCount; ++day) dayCard(report[i][day - 1], i, day);
    cout << "</section>\n";
}

void render(const Report& report) {
    hero(report);
    snapshots(report);
    comparisons(report);
    milestoneSection(report);
    daily(report);
    cout << closing;
}
} // namespace

void simulationReport(const fs::path& root) {
    const auto data = simulation(root, false, {});
    const auto progression = loadProgression(root);
    render(project(data, progression.main));
}
} // namespace hy
