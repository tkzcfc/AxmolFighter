#include "profession.hpp"

#include <iostream>

namespace hy {
namespace {

// 以字符串保留原键、空值和小数精度；数据不能提前闭合 script 元素。
void jsonString(const std::string& value) {
    constexpr char hex[] = "0123456789abcdef";
    std::cout << '"';
    for (const char ch : value) {
        const auto byte = static_cast<unsigned char>(ch);
        if (ch == '"' || ch == '\\') std::cout << '\\' << ch;
        else if (byte < 0x20 || ch == '<' || ch == '>' || ch == '&')
            std::cout << "\\u00" << hex[byte >> 4] << hex[byte & 15];
        else std::cout << ch;
    }
    std::cout << '"';
}

void dataJson(const char* id, const Dataset& data) {
    std::cout << "<script type=\"application/json\" id=\"" << id << "\">{\"c\":[";
    for (std::size_t i = 0; i < data.columns.size(); ++i) {
        if (i) std::cout << ',';
        jsonString(data.columns[i]);
    }
    std::cout << "],\"r\":[";
    for (std::size_t i = 0; i < data.rows.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << '[';
        const auto& row = data.rows[i];
        for (std::size_t j = 0; j < data.columns.size(); ++j) {
            if (j) std::cout << ',';
            const auto it = row.find(data.columns[j]);
            if (it == row.end()) std::cout << "\"\"";
            else jsonString(it->second);
        }
        std::cout << ']';
    }
    std::cout << "]}</script>\n";
}

constexpr const char* page = R"HTML(<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>职业分支与技能对比 · 黑月数值分析</title>
<style>
:root{--ink:#15343c;--muted:#506a72;--paper:#f3f7f6;--line:#d7e3e1;--jade:#006f60;--wash:#e4f5ef;--gold:#974714;--blue:#3561ac;scroll-padding-top:76px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
main,nav,footer,.intro{width:min(1220px,93%);margin:auto}header{position:sticky;top:0;z-index:4;background:#fff;border-bottom:1px solid var(--line)}nav,.brand,.row,footer{display:flex;align-items:center;gap:12px}
nav{min-height:56px;gap:clamp(12px,2.6vw,34px);font-size:14px;font-weight:650;white-space:nowrap}.brand{margin-right:auto;gap:8px;font-size:16px}a{text-decoration:none;color:inherit}a:hover,summary:hover{color:var(--jade)}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(30px,4.4vw,52px);letter-spacing:-.035em;margin:7px 0 10px}h2{font-size:clamp(22px,2.5vw,29px);letter-spacing:-.02em}h3{font-size:18px}
.hero{color:white;background:radial-gradient(ellipse at 94% 135%,#1a7062,transparent 64%),#102f38;overflow:hidden}.intro{position:relative;isolation:isolate;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:clamp(26px,4vw,48px) 0}
.intro:after{content:'';position:absolute;right:0;top:-40%;width:45%;height:180%;background:repeating-linear-gradient(-60deg,transparent 0 32px,#bdefd810 33px 34px);transform:skew(-27deg);z-index:-1}.hero p{color:#d2e6e4}.label{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--jade)}.hero .label{color:#99e9cd}
#totals{display:flex;gap:clamp(15px,2.6vw,32px);flex:none}#totals div{display:flex;flex-direction:column-reverse;border-left:1px solid #76adab;padding-left:14px}#totals dt{color:#d4eee7;font-size:13px}#totals dd{font-size:32px;line-height:1.3;font-weight:700}
section{margin-block:32px}.row,footer{justify-content:space-between;flex-wrap:wrap}.note,small,dt,footer,label{color:var(--muted);font-size:13px}.note{margin:7px 0 14px;font-size:14px}.panel,.group{background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(15px,2.1vw,26px);min-width:0}
button,input,select{font:inherit;font-variant-numeric:inherit;color:inherit;background:#fff;border:1px solid #c9d9d6;border-radius:8px;min-width:0;max-width:100%;padding:8px 10px}button,summary{cursor:pointer;font-weight:650}button:hover{border-color:var(--jade);background:var(--wash)}:focus-visible{outline:3px solid var(--blue);outline-offset:-3px}
#branches{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:14px}.group{padding:14px}.group h3{display:flex;align-items:baseline;justify-content:space-between;padding:0 4px 6px}.group small{font-weight:500}
.branch{width:100%;display:block;margin-top:7px;text-align:left;padding:12px;border-color:var(--line);transition:background-color .16s}.branch b{font-size:17px}.branch small{display:block;margin-top:3px}.branch em{font-size:13px;font-style:normal;color:var(--jade)}[aria-pressed=true]{background:var(--wash);border-color:var(--jade);box-shadow:inset 3px 0 var(--jade)}
.pill{display:inline-block;font-size:13px;font-weight:650;padding:4px 9px;border-radius:6px;color:var(--jade);background:var(--wash)}.scroll{min-width:0;width:100%;overflow:auto;overscroll-behavior:contain;border:1px solid var(--line);border-radius:9px}
table{border-spacing:0;white-space:nowrap;width:100%;font-size:14px;text-align:right}th,td{padding:9px 12px;border-bottom:1px solid var(--line)}th{font-size:13px;color:var(--muted);position:sticky;top:0;background:var(--paper);z-index:1}td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:var(--paper)}th:first-child{z-index:2}tbody tr:last-child td{border:0}tbody tr:hover td,tr.selected td{background:var(--wash)}
.link{border:1px solid #c8dfd9;padding:4px 9px;font-size:14px;color:var(--jade);border-radius:6px}.up{color:var(--gold);font-weight:700}.arrow{color:#77928e;padding:0 4px}.empty{text-align:center;padding:24px 12px;color:var(--muted)}.unknown{color:var(--muted);font-size:13px;font-weight:500}
.facts,.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:16px 0}.facts{border-block:1px solid var(--line);padding:14px 0}dd{font-weight:650}.stats div{background:var(--wash);padding:10px;border-radius:8px}.stats dd{color:var(--jade);font-size:clamp(18px,2vw,23px)}
details{margin-top:12px}summary{padding:6px 0;font-size:14px}.explain{padding:14px 16px;border-left:3px solid var(--jade);background:var(--wash);margin-top:14px;font-size:14px}.explain p+p,#method p{margin-top:10px}
.compare{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.sample{padding:13px 0;border-top:1px solid var(--line)}.sample .row{gap:6px;font-size:14px}.track{display:flex;height:13px;gap:2px;overflow:hidden;background:#e5eeed;margin:9px 0 5px;border-radius:3px}.track i{background:var(--jade)}.track i:nth-child(even){background:#39a994}.track i.rest{background:transparent}.amount{color:var(--jade)}
.explorer{display:grid;grid-template-columns:290px minmax(0,1fr);gap:14px;align-items:start}.rail{padding:15px}.rail label,.rail input,.rail select{display:block;width:100%}.rail input,.rail select{margin:4px 0 10px;font-size:15px}.filters{display:grid;grid-template-columns:1fr 1fr;gap:6px}.rail .link{font-size:13px}.entries{display:grid;grid-template-columns:minmax(0,1fr);gap:5px;max-height:455px;overflow:auto;margin-top:10px;overscroll-behavior:contain}.entry{text-align:left;border-color:var(--line);padding:8px 10px;font-size:14px}.entry small{display:block;font-weight:500}.entry .row{gap:5px}
.search{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:14px 0 8px}.search input{font-size:14px;flex:1;min-width:min(210px,100%)}#hitTable .scroll{max-height:295px}#hitFacts .facts{margin:10px 0 0;border-bottom:0;padding-bottom:0}.trace{font-size:14px;background:var(--paper);padding:12px;border-radius:8px;margin-top:10px}.trace b{color:var(--jade)}
footer{padding-bottom:28px}footer a{color:var(--jade)}@media(max-width:1000px){.intro{flex-direction:column;align-items:start;gap:16px}#totals dd{font-size:24px}.facts,.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.group{padding:10px}.branch{padding:9px}.branch .row{gap:4px}.branch small{font-size:12px}.explorer{grid-template-columns:255px minmax(0,1fr)}}
@media(max-width:820px){.explorer,.compare,#branches{grid-template-columns:minmax(0,1fr)}.group{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}.group h3{grid-column:1/-1;padding:3px 4px}.branch{margin:0}.entries{max-height:205px;grid-template-columns:repeat(2,minmax(0,1fr))}.rail input,.rail select,.search input{font-size:16px}.intro:after{width:75%}section{margin-block:24px}}
@media(max-width:600px){nav{min-height:48px;font-size:12px;gap:10px}.brand{font-size:13px}.brand svg{display:none}.intro p{font-size:14px}.branch b{font-size:15px}.branch small{line-height:1.5}.branch em{font-size:12px}.entries{grid-template-columns:minmax(0,1fr);max-height:165px}.stats{gap:7px}.stats div{padding:8px}.stats dt{font-size:12px}.sample .row{font-size:13px}td,th{padding:8px}#totals div{padding-left:9px}.label{font-size:12px}}
@media(max-width:520px){#changePanel th:first-child,#changePanel td:first-child{position:static}}
@media(max-width:390px){nav{gap:6px}.brand{font-size:12px}.group{gap:5px;padding:7px}.branch{padding:7px}#totals{gap:10px}#totals dt{font-size:12px}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#careers">转职</a><a href="#compare">同耗对比</a><a href="#skills">技能检索</a><a href="#method">口径</a></nav></header>
<div class="hero"><div class="intro"><div><div class="label">职业分析　/　静态配置</div><h1>职业分支与技能对比</h1><p>转职会换掉哪些招式？同样的蓝耗和冷却，伤害与回能分在几段？</p></div><dl id="totals"></dl></div></div>
<main><noscript>请启用浏览器的 JavaScript 来查看内嵌数据。</noscript>
<section id="careers"><div class="label">01　/　转职路线</div><h2>从基础职业看六个分支</h2>
<p class="note">选择分支查看替换明细。每张卡的 SP 是全部展示替换芯片的合计；成本上升指 MP 或 CD 至少一项增加。</p>
<div id="branches"></div><div class="panel" id="changePanel" aria-live="polite"></div></section>
<section id="compare"><div class="label">02　/　同耗对比</div><h2>同样的耗蓝和冷却，命中结构有何不同？</h2>
<p class="note">面板倍率与命中倍率来自不同配置，不能互相换算。假设每条路径命中一次，色块按段序排列，宽度表示该段的普通倍率，两组共用刻度。点击叶键可核对动作、命中条件和取整值。</p>
<div class="compare" id="samples"></div></section>
<section id="skills"><div class="label">03　/　技能检索</div><h2>从技能叶追到命中键</h2>
<p class="note">挂树包括基础树和转职树；替换只收转职展示表中成对列出的新叶。叶键是方案节点，技能键指向战斗配置。</p>
<div class="explorer"><aside class="panel rail" aria-label="技能筛选">
<label for="query">职业、叶、技能、芯片或命中键</label><input type="search" id="query" placeholder="例如 10050 或 920100" autocomplete="off">
<div class="filters"><label>职业<select id="career"><option value="">全部职业</option></select></label><label>来源<select id="source"><option value="">全部来源</option><option>挂树</option><option>替换</option></select></label></div>
<div class="row"><small id="count" role="status"></small><button class="link" id="reset">重置筛选</button></div><div class="entries" id="entries"></div></aside>
<article id="skillPanel" class="panel" tabindex="-1"><div id="skillSummary" aria-live="polite"></div>
<div id="hits"><h3>候选命中路径</h3><div class="search"><label for="pathQuery">段内搜索</label><input type="search" id="pathQuery" placeholder="命中键、动作、特效或路径" autocomplete="off"><small id="pathCount" role="status"></small></div>
<div id="hitTable"></div><div id="hitFacts" aria-live="polite"></div></div></article></div></section>
<section id="method" class="panel"><div class="label">04　/　读数说明</div><h2>能比较什么，不能推断什么</h2>
<p><b>统一尺度。</b>公平模板只用于固定攻防血，不是玩家实际面板或转职奖励。覆盖时会剔除暴击到命中等属性，不清空未覆盖值。属性转换与同键装备的差异只在所核对的字段内成立。创角只列 1、2、4，觉醒入口排除 31、32。</p>
<p><b>从树到芯片。</b>解锁还要看前置叶。技能水晶 SP 用于芯片，和升级用的 P 点不同。技能样式沿用原叶的解锁与等级条件，同叶样式互斥；配置的自动学习标记、等级达标、展示清单都不能代替服务端下发的技能方案。</p>
<p><b>路径不等于连击。</b>固定方向 1，按技能步、动作与出效帧追踪直接、接续及子效路径。排除命中类型 −1、倍率非正或特效目标标记为 1 的记录，每条候选路径对同一目标只计一次。间隔 −1 表示同一特效实例对同一目标去重；间隔段指间隔为正的段，间隔和次数配置不能证明会重复命中。未模拟碰撞、循环、状态、距离或中断。无候选段不表示技能没有作用。</p>
<p><b>逐段取整合计 = Σ floor(标准量 × 该段普通倍率)。</b>标准量取公平模板物攻加 30 级技能伤害表基数。先逐段向下取整，再相加；不再乘技能面板。名义回能按候选命中的配置值相加，未乘回复修正或 Boss 倍率，不是净 EP 收益。PVP 倍率和冷却仅列配置，不是竞技场结算。</p>
<p><b>不做 DPS 排名。</b>不计目标防御、暴击、闪避、随机浮动、Buff、连携折扣和冷却修正，也不套用副本试算的 65% 输出窗口、4 秒循环或试炼耗蓝自损 5% 最大生命的假设。出效帧不是施放时长。空白显示为“未知”，不按 0 计算。</p></section>
</main><footer>离线单文件报告 · 数据与脚本均已内嵌<a href="#top">返回顶部 ↑</a></footer>
)HTML";

constexpr const char* script = R"HTML(<script>
(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    function dataset(id) {
        const {c,r} = JSON.parse($(id + '-data').textContent);
        return r.map(values => Object.fromEntries(c.map((name,i) => [name,values[i]])));
    }
    const careers = dataset('careers'), changes = dataset('changes');
    const skills = dataset('skills'), paths = dataset('paths');
    const escape = value => String(value).replace(/[&<>"']/g,c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const blank = v => v == null || String(v).trim() === '';
    const unknown = '<span class="unknown">未知</span>';
    const show = v => blank(v) ? unknown : escape(v);
    const numeric = v => !blank(v) && Number.isFinite(Number(v));
    const amount = v => numeric(v) ? escape(v).replace(/^(-?\d+)(\.\d+)?$/,(_,n,f) => n.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f || '')) : show(v);
    const stats = (pairs,cls='facts') => `<dl class="${cls}">${pairs.map(([key,value]) => `<div><dt>${escape(key)}</dt><dd>${value}</dd></div>`).join('')}</dl>`;
    const facts = (row,fields) => stats(fields.map(field => [field,show(row[field])]));
    const empty = text => `<div class="empty">${escape(text)}</div>`;
    const arrow = '<span class="arrow">→</span>';
    function table(label,headers,rows) {
        return `<div class="scroll" tabindex="0" role="region" aria-label="${escape(label)}"><table><thead><tr>${headers.map(h => `<th scope="col">${escape(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(cells => `<tr>${cells.map(v => `<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    }
    const byLeaf = new Map(skills.map(s => [s.叶,s]));
    function leafButton(leaf) {
        if (blank(leaf) || !byLeaf.has(leaf)) return show(leaf);
        return `<button class="link" data-leaf="${escape(leaf)}" aria-label="查看叶 ${escape(leaf)} 的技能与命中路径">${show(leaf)} ↗</button>`;
    }
    function pair(before,after) {
        const up = numeric(before) && numeric(after) && Number(after)>Number(before);
        return `${show(before)}${arrow}<span class="${up?'up':''}">${show(after)}</span>`;
    }
    const bases = new Map(careers.map(r => [r.基础职业,r.基础名称]));
    $('totals').innerHTML = [['挂树技能',skills.filter(s => s.来源==='挂树').length],['替换技能',skills.filter(s => s.来源==='替换').length],['候选命中段',paths.length]]
        .map(([name,n]) => `<div><dt>${name}</dt><dd>${n}</dd></div>`).join('');
    $('branches').innerHTML = Array.from(bases,([base,name]) => {
        const rows = careers.filter(r => r.基础职业===base);
        return `<div class="group"><h3>${show(name)}<small>基础职业 ${show(base)} · ${show(rows[0].基础叶数)} 叶</small></h3>` + rows.map(r =>
            `<button class="branch" data-branch="${escape(r.转职)}" aria-pressed="false"><span class="row"><b>${show(r.转职名称)}</b><em>${show(r.替换对数)} 对 · ${show(r.展示替换SP)} SP</em></span>
            <small>转职 ${show(r.转职)}　成本上升 ${show(r.任一增加)} 对</small></button>`).join('') + '</div>';
    }).join('');
    function selectBranch(r) {
        if (!r) { $('changePanel').innerHTML=empty('没有转职配置'); return; }
        document.querySelectorAll('[data-branch]').forEach(b => b.setAttribute('aria-pressed',String(b.dataset.branch===r.转职)));
        const list = changes.filter(x => x.基础职业===r.基础职业 && x.转职===r.转职);
        const rows = list.map(x => {
            return [leafButton(x.原叶)+arrow+leafButton(x.替换叶),show(x.SP),pair(x.原MP,x.替换MP),pair(x.原CD毫秒,x.替换CD毫秒),
                show(x.芯片),show(x.芯片等级),show(x.自动学习),show(x.原面板)+arrow+show(x.替换面板),show(x.原技能)+arrow+show(x.替换技能)];
        });
        $('changePanel').innerHTML = `<div class="row"><h3>${show(r.基础名称)} ${arrow} ${show(r.转职名称)}</h3><span class="pill">${show(r.转职等级)} 级转职 · 展示键 ${show(r.展示键)}</span></div>
            ${stats([['到转职级满足芯片等级',`${show(r.到转职级满足芯片等级)} / ${show(r.替换对数)} 对`],['展示替换 SP / 到级累计 SP',`${show(r.展示替换SP)} / ${show(r.到转职级累计SP)}`],['MP 增加 / CD 增加',`${show(r.MP增加)} 对 / ${show(r.CD增加)} 对`],['分支叶 / 预览芯片',`${show(r.分支叶数)} / ${show(r.分支预览芯片数)}`]])}
            <p class="note">原样式 → 替换样式。棕色表示耗蓝或冷却增加；SP 只列替换芯片的占用量。点击叶键查看技能，宽表可左右滑动。</p>
            ${rows.length ? table('转职前后明细',['原叶 → 替换叶','芯片 SP','MP','CD（毫秒）','芯片','芯片等级','自动学习','面板倍率','战斗技能键'],rows) : empty('此分支没有展示替换对')}
            <p class="note">初转：异能觉醒核心 ${show(r.初转物品)} × ${show(r.初转数量)}　换职：觉醒重置器 ${show(r.换职物品)} × ${show(r.换职数量)}。到级累计 SP 是经验表列和，不是可用余额，也不表示已学会全部展示技能。</p>
            <details><summary>转职页的新增与展示清单</summary><p>新增叶：${show(r.新增叶)}</p><p>展示叶：${show(r.展示叶)}</p><small>清单用途不同于分支实际挂树，不能相加。</small></details>
            <div class="explain"><b>共用公平模板</b>　公平键 ${show(r.公平键)} · HP ${amount(r.HP)} · ATK ${amount(r.ATK)} · DEF ${amount(r.DEF)} · 标准量 ${amount(r.标准量)}
            <p>与基础职业 1 对照：属性转换 ${show(r.转换条数)} 条，差异 ${show(r.转换差异)}；同键装备 ${show(r.同键装备数)} 件，差异 ${show(r.装备差异)}。这些是固定对照，不是转职后的属性增量。</p></div>`;
    }
    $('branches').addEventListener('click',e => {
        const b = e.target.closest('[data-branch]');
        if (b) selectBranch(careers.find(r => r.转职===b.dataset.branch));
    });
    selectBranch(careers[0]);

    const pathsFor = s => paths.filter(p => p.来源===s.来源 && p.职业===s.职业 && p.叶===s.叶);
    const examples = [['基础职业',['10050','20050','40050']],['逐影之心',['21010','21020']]];
    const maxRate = Math.max(0,...examples.flatMap(([,ids]) => ids.map(id => byLeaf.get(id)?.倍率和)).filter(numeric).map(Number));
    function bar(s) {
        const rows = pathsFor(s);
        if (!rows.length || !maxRate || !numeric(s.倍率和) || rows.some(p => !numeric(p.倍率))) return '';
        const segments = rows.map(p => `<i style="flex:${Number(p.倍率)}" title="第 ${escape(p.段序)} 段 · ${escape(p.倍率)} 倍"></i>`).join('');
        return `<div class="track" aria-hidden="true">${segments}<i class="rest" style="flex:${Math.max(0,maxRate-Number(s.倍率和))}"></i></div>`;
    }
    function sample(s) {
        const hasHits = pathsFor(s).length>0;
        return `<div class="sample"><div class="row"><span>${leafButton(s.叶)}　${show(s.职业名称)}</span><b>${show(s.候选段)} 段 · 回能 ${hasHits?show(s.名义回能):unknown}</b></div>
            ${bar(s)}<div class="row"><span>面板 ${show(s.面板)}　<span class="amount">倍率和 ${hasHits?show(s.倍率和):unknown}</span></span><span>逐段取整 ${hasHits?amount(s.逐段取整合计):unknown}</span></div></div>`;
    }
    $('samples').innerHTML = examples.map(([title,ids],index) => {
        const rows = ids.map(id => byLeaf.get(id));
        if (!rows.every(Boolean)) return `<article class="panel"><h3>${title}</h3>${empty('样本不完整，无法对比')}</article>`;
        const common = field => rows.every(s => s[field]===rows[0][field]) ? show(rows[0][field]) : '不同';
        const [a,b,c] = rows;
        const text = index===0 ? `同样是面板 ${show(a.面板)} 倍，${show(a.叶)} 与 ${show(c.叶)} 分别有 ${show(a.候选段)} 段和 ${show(c.候选段)} 段。${show(b.叶)} 的 ${show(b.接续段)} 个接续段还要等后续特效触发。`
            : `同为 ${common('解锁等级')} 级解锁。${show(a.叶)} 的 ${show(a.候选段)} 段合计回能 ${show(a.名义回能)}，${show(b.叶)} 的 ${show(b.候选段)} 段合计回能 ${show(b.名义回能)}。两者的间隔段分别为 ${show(a.间隔段)} 和 ${show(b.间隔段)} 段，不按间隔推算额外命中。`;
        return `<article class="panel"><div class="row"><h3>${title}</h3><span class="pill">${common('MP')} MP · ${common('CD毫秒')} 毫秒</span></div><p class="note">EP 消耗 ${common('EP')}　晶体 ${common('晶体')}　标准量 ${amount(rows[0].标准量)}</p>
            ${rows.map(sample).join('')}<div class="explain">${text}</div></article>`;
    }).join('');

    const jobs = new Map(skills.map(s => [s.职业,s.职业名称]));
    jobs.forEach((name,id) => $('career').add(new Option(`${id} ${name}`,id)));
    let current, currentPaths = [];
    const matches = (values,term) => !term || values.some(v => !blank(v) && v.toLowerCase().includes(term));
    function filterSkills(preferred) {
        const query = $('query').value.trim().toLowerCase();
        const hitLeaves = new Set(paths.filter(p => matches([p.命中键,p.角色动作,p.结算特效,p.路径],query)).map(p => p.叶));
        const rows = skills.filter(s => (!$('career').value || $('career').value===s.职业) && (!$('source').value || $('source').value===s.来源)
            && (hitLeaves.has(s.叶) || matches([s.职业名称,s.职业,s.叶,s.技能,s.原叶,s.芯片],query)));
        $('count').textContent = `${rows.length} / ${skills.length} 个技能`;
        $('entries').innerHTML = rows.map(s => `<button class="entry" data-skill="${escape(s.叶)}"><span class="row"><b>${show(s.叶)} · ${show(s.职业名称)}</b><span>${show(s.来源)}</span></span>
            <small>技能 ${show(s.技能)}　${show(s.候选段)} 个候选段</small></button>`).join('') || empty('无匹配技能，请更换关键词或重置筛选。');
        $('entries').scrollTop = 0;
        selectSkill(rows.includes(preferred) ? preferred : rows[0]);
        const active = $('entries').querySelector('[aria-pressed=true]');
        if (active) $('entries').scrollTop = active.getBoundingClientRect().top - $('entries').getBoundingClientRect().top - 4;
    }
    function selectSkill(s) {
        current = s;
        document.querySelectorAll('[data-skill]').forEach(b => b.setAttribute('aria-pressed',String(b.dataset.skill===s?.叶)));
        currentPaths = s ? pathsFor(s) : [];
        const query = $('query').value.trim().toLowerCase();
        $('pathQuery').value = currentPaths.some(p => matches([p.命中键,p.角色动作,p.结算特效,p.路径],query)) ? query : '';
        $('hits').hidden = !s;
        if (!s) { $('skillSummary').innerHTML=empty('请选择技能以查看详情'); return; }
        const hitValue = field => currentPaths.length ? amount(s[field]) : unknown;
        const chip = s.来源==='替换' ? `原叶 ${leafButton(s.原叶)} · 芯片 ${show(s.芯片)} · ${show(s.芯片等级)} 级 · ${show(s.SP)} SP` : `树 ${show(s.树)} · 解锁等级 ${show(s.解锁等级)}`;
        $('skillSummary').innerHTML = `<div class="row"><h3>${show(s.职业名称)} · 叶 ${show(s.叶)}</h3><span class="pill">${show(s.来源)} · 战斗技能 ${show(s.技能)}</span></div><p class="note">${chip}</p>
            ${stats([['候选段',show(s.候选段)],['普通倍率和',hitValue('倍率和')],['逐段取整合计',hitValue('逐段取整合计')],['名义回能',hitValue('名义回能')]],'stats')}
            ${stats([['面板 / 标准量',`${show(s.面板)} / ${amount(s.标准量)}`],['MP / EP / 晶体',`${show(s.MP)} / ${show(s.EP)} / ${show(s.晶体)}`],['CD（毫秒）',show(s.CD毫秒)],['PVP 配置倍率和 / CD',`${hitValue('PVP倍率和')} / ${show(s.PVP冷却毫秒)} ms`],
                ['方向数 / 技能步数',`${show(s.方向数)} / ${show(s.技能步数)}`],['动作数',show(s.动作数)],['直接 / 接续 / 子效段',`${show(s.直接段)} / ${show(s.接续段)} / ${show(s.子效段)}`],['间隔段',show(s.间隔段)]])}`;
        filterPaths();
    }
    function filterPaths() {
        const term = $('pathQuery').value.trim().toLowerCase();
        const rows = currentPaths.filter(p => matches(Object.values(p),term));
        $('pathQuery').disabled = !currentPaths.length;
        $('pathCount').textContent = `${rows.length} / ${currentPaths.length} 段`;
        $('hitFacts').innerHTML = '';
        if (!rows.length) {
            $('hitTable').innerHTML = empty(currentPaths.length ? '没有匹配的段，请清空段内搜索。' : '未找到候选命中路径，不能据此判定伤害为零。');
            return;
        }
        const cells = rows.map((p,i) => [`<button class="link" data-path="${i}">第 ${show(p.段序)} 段</button>`,
            ...['类型','命中键','倍率','取整伤害','名义回能','间隔毫秒','PVP倍率'].map(k => show(p[k]))]);
        $('hitTable').innerHTML = table('候选命中段，选择段序查看具体路径',['段序','类型','命中键','倍率','取整伤害','名义回能','间隔 ms','PVP 倍率'],cells);
        function selectPath(index) {
            const p = rows[index];
            $('hitTable').querySelectorAll('button').forEach((b,i) => {
                b.setAttribute('aria-pressed',String(i===index));
                b.closest('tr').classList.toggle('selected',i===index);
            });
            const equation = numeric(current.标准量) && numeric(p.倍率) && numeric(p.取整伤害) ? `floor(${amount(current.标准量)} × ${show(p.倍率)}) = ${amount(p.取整伤害)}` : unknown;
            $('hitFacts').innerHTML = `<div class="trace"><b>第 ${show(p.段序)} 段　${show(p.类型)}</b>　${equation}<br>特效路径：${show(p.路径)}</div>` +
                facts(p,['技能步','战斗技能','动作序','角色动作','出效帧','初始特效','结算特效','命中键','命中条件','次数','间隔毫秒','PVP倍率']);
        }
        $('hitTable').onclick = e => {
            const b = e.target.closest('[data-path]');
            if (b) selectPath(Number(b.dataset.path));
        };
        selectPath(0);
    }
    function reset(preferred) {
        for (const id of ['query','career','source']) $(id).value='';
        filterSkills(preferred);
    }
    $('query').addEventListener('input',() => filterSkills());
    for (const id of ['career','source']) $(id).addEventListener('change',() => filterSkills());
    $('reset').addEventListener('click',() => reset());
    $('pathQuery').addEventListener('input',filterPaths);
    $('entries').addEventListener('click',e => {
        const b = e.target.closest('[data-skill]');
        if (b) selectSkill(byLeaf.get(b.dataset.skill));
    });
    document.addEventListener('click',e => {
        const b = e.target.closest('[data-leaf]');
        if (!b) return;
        reset(byLeaf.get(b.dataset.leaf));
        $('skillPanel').focus({preventScroll:true});
        $('skillPanel').scrollIntoView({block:'start'});
    });
    reset(byLeaf.get('10050'));
})();
</script></body></html>
)HTML";

} // namespace

void professionReport(const fs::path& root) {
    const auto r = professionRoster(root);
    const auto c = professionCombat(root, r.roots);
    std::cout << page;
    dataJson("careers-data", r.careers);
    dataJson("changes-data", r.changes);
    dataJson("skills-data", c.skills);
    dataJson("paths-data", c.paths);
    std::cout << script;
}

} // namespace hy
