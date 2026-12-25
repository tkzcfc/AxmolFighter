#include "architecture.hpp"

#include <iostream>

namespace hy {
namespace {

// 保留原键、空值与小数精度，避免数据中的标签提前闭合 script。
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

void dataJson(const std::string& id, const Dataset& data) {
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
<title>数值体系与逐章预算 · 黑月数值分析</title>
<style>
:root{--ink:#14343d;--muted:#506972;--paper:#f2f6f5;--line:#d5e2df;--jade:#006e60;--mint:#e0f4ed;--gold:#994010;--sand:#fff0de;--blue:#315fa1;scroll-padding-top:74px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
nav,.intro,main,footer{width:min(1200px,93%);margin:auto}header{position:sticky;top:0;z-index:3;background:white;border-bottom:1px solid var(--line)}nav,.brand,.row,footer,.legend,.steps,#periods{display:flex;align-items:center;gap:12px}
nav{min-height:56px;gap:clamp(12px,2.5vw,32px);font-size:14px;font-weight:650;white-space:nowrap}.brand{margin-right:auto;gap:8px;font-size:16px}a{color:inherit;text-decoration:none}a:hover,footer a{color:var(--jade)}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(29px,4.1vw,50px);letter-spacing:-.035em;margin:6px 0 10px}h2{font-size:clamp(21px,2.45vw,28px);letter-spacing:-.02em}h3{font-size:18px}
.hero{background:radial-gradient(ellipse at 85% 125%,#157663,transparent 59%),#102f38;color:white;overflow:hidden}.intro{position:relative;isolation:isolate;padding:clamp(24px,3.5vw,44px) 0 58px}.intro p{color:#d2e6e4}.stairs{position:absolute;right:-2%;top:0;height:100%;z-index:-1}
.label{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--jade);margin-bottom:4px}.hero .label{color:#9feaca}.row,footer{justify-content:space-between;flex-wrap:wrap}.note,small,dt,footer,label,.legend{color:var(--muted);font-size:13px}.note{margin:7px 0 14px;font-size:14px}
section{margin-block:30px}.pair,.facts,.key,#controls{display:grid;gap:14px}.pair{grid-template-columns:repeat(2,minmax(0,1fr))}.panel{min-width:0;background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(15px,2vw,24px)}#controls{position:relative;margin:-30px 0 0;box-shadow:0 7px 22px #123c370a;padding-block:18px;grid-template-columns:1.4fr 1fr auto;align-items:end;gap:22px}label,#periodLabel{font-weight:650}
button,select{color:var(--ink);background:white;font:inherit;font-weight:650;font-variant-numeric:inherit;border:1px solid #baccce;border-radius:8px;min-width:0;max-width:100%;padding:8px 10px;cursor:pointer}button:enabled:hover,select:hover{border-color:var(--jade);background:var(--mint)}button:disabled{opacity:.45;cursor:default}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
#periods,.steps{gap:6px;margin-top:4px}#periods button,.steps select{flex:1;height:44px}.steps button{height:44px;width:44px;font-size:18px;line-height:1}.steps select{font-size:16px}#periods button[aria-pressed=true]{color:white;background:var(--jade);border-color:var(--jade)}#reset{color:var(--jade);height:44px;padding-inline:22px}.link{color:var(--jade);font-size:13px;padding:6px 11px;border:1px solid #c5d8d4;border-radius:7px;font-weight:650}.link:hover{background:var(--mint)}
.chip{display:inline-block;font-weight:650;color:var(--jade);background:var(--mint);font-size:13px;border-radius:6px;padding:4px 9px}.headline{display:flex;align-items:baseline;gap:8px}.headline b{font-size:clamp(30px,3vw,38px);font-weight:700;line-height:1.25;color:var(--jade)}.headline span{color:var(--muted);font-size:15px}.stack{height:13px;display:flex;border-radius:4px;overflow:hidden;margin:14px 0}.stack i,.key dt:before,.legend i,.tile span{background:var(--tone)}.key{grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.key dt:before{content:'';display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}.key dd{font-size:21px;font-weight:700}.facts{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:14px}.facts dd{font-size:16px;font-weight:650}.sub{font-size:14px;color:var(--muted);margin-top:7px}.strip{border-top:1px solid var(--line);margin-top:14px;padding-top:12px}.hint{border-left:3px solid var(--jade);background:var(--mint);padding:10px 14px;margin-top:14px;font-size:14px}.issue{color:var(--gold);font-weight:700}.ok{color:var(--jade);font-weight:700}
.both{--tone:#007363}.main{--tone:#365e99}.gear{--tone:#986114}.miss{--tone:#a34231}.legend{flex-wrap:wrap;gap:7px 13px}.legend span{display:inline-flex;gap:4px;align-items:center}.legend i,.tile span{color:white;font-size:12px;font-style:normal;text-align:center;border-radius:3px;line-height:21px}.legend i{width:21px}.tile span{display:block;width:100%}.chapterMap{margin-top:14px}.tiles{display:grid;grid-template-columns:repeat(37,minmax(0,1fr));gap:3px;margin-top:12px}.tile{padding:2px;display:grid;gap:2px;align-items:center;border-radius:6px;font-size:13px;border-color:transparent}.tile[aria-pressed=true]{border-color:var(--ink);box-shadow:0 0 0 1px var(--ink);background:#ebf1f1}.tile:enabled:hover{border-color:var(--ink)}.slot{font-weight:650}.status{display:inline-block;border-radius:6px;padding:4px 10px;font-size:13px;font-weight:650;background:var(--tone);color:white}.caption{display:block;margin-top:9px}
table{width:100%;border-spacing:0;text-align:right;font-size:14px}th,td{padding:11px 8px;border-bottom:1px solid var(--line);vertical-align:middle}thead th{font-size:13px;color:var(--muted);font-weight:600;background:var(--paper)}tr>:first-child{text-align:left;padding-left:10px}tbody tr:hover{background:#f6faf8}.budget{margin-top:14px}.budget table{margin-top:14px}.budget td:last-child,.budget th:last-child{width:17%;text-align:left}.constraint{padding:2px 5px;border-radius:5px;color:var(--jade);font-size:13px;border-color:#c9dfda;margin:2px;min-width:28px}.constraint[aria-pressed=true]{background:var(--jade);color:white;border-color:var(--jade)}.bar{height:5px;display:block;background:#e4edeb;border-radius:3px;margin-top:4px}.bar i{background:var(--tone);height:100%;display:block;border-radius:inherit}.stat{margin-top:14px}.stat th,.stat td{padding-inline:6px}.baseline .facts{grid-template-columns:repeat(2,minmax(0,1fr))}.baseline .facts dd{font-size:17px}.baseline .chip{max-width:100%}#method p{margin-top:10px}footer{padding-bottom:28px}
@media(max-width:1120px){.tiles{grid-template-columns:repeat(19,minmax(0,1fr));gap:5px}.stairs{right:-7%;opacity:.7}.panel{padding:17px}.budget th,.budget td{padding-inline:5px}.pair{gap:10px}}
@media(max-width:930px){.stairs{right:-14%;opacity:.45}#controls{gap:10px;grid-template-columns:1.3fr 1fr auto}#reset{padding-inline:12px}.key,.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.tiles{grid-template-columns:repeat(13,minmax(0,1fr))}
.budget table,.budget tbody{display:block}.budget thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.budget tbody tr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;border-top:1px solid var(--line);padding:13px 0}.budget tbody th,.budget tbody td,.budget td:last-child{text-align:left;padding:0;width:auto;border:none;font-size:15px}.budget tbody th{align-self:center}.budget td:before{content:attr(data-title);display:block;font-weight:500;color:var(--muted);font-size:12px}.constraint{min-width:32px;padding:4px 6px}}
@media(max-width:780px){.pair{grid-template-columns:minmax(0,1fr)}.stairs{right:-24%;opacity:.27}section{margin-block:24px}.row{gap:8px}#controls{grid-template-columns:1fr auto}#controls>div:first-child{grid-column:1/-1}.key{grid-template-columns:repeat(4,minmax(0,1fr))}.facts{grid-template-columns:repeat(3,minmax(0,1fr))}.tiles{grid-template-columns:repeat(10,minmax(0,1fr))}.legend{gap:6px 9px}}
@media(max-width:560px){nav{min-height:48px;gap:10px;font-size:12px}.brand{font-size:13px}.brand svg{display:none}.intro p{font-size:14px}.label{font-size:12px}.panel{padding:14px}.stairs{opacity:.17}.key,.facts,.budget tbody tr{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.tiles{grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}.legend{font-size:12px}.link{padding:5px 8px}.baseline .facts dd{font-size:15px}.stat th,.stat td{font-size:13px;padding:8px 4px}.steps button{width:39px}#periods button{padding-inline:3px;font-size:14px}.steps select{padding-inline:5px}.constraint{margin:2px}.headline b{font-size:26px}}
@media(max-width:390px){nav{gap:6px}.brand{font-size:12px}.panel{padding:12px}.tiles{grid-template-columns:repeat(6,minmax(0,1fr))}#controls{gap:8px}#periods,.steps{gap:4px}#periods button{font-size:13px}.steps button{width:33px;padding:5px}#reset{padding-inline:8px}.stat th,.stat td{font-size:12px;padding-inline:2px}.legend{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.summary .row{gap:4px}}
@media(max-width:930px){.budget td:last-child{grid-column:1/-1}.budget td:last-child:before{display:inline-block;margin-right:8px}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#overview">达标</a><a href="#budget">预算</a><a href="#anchor">基准</a><a href="#method">口径</a></nav></header>
<div class="hero"><div class="intro">
<svg class="stairs" viewBox="0 0 440 230" aria-hidden="true"><g fill="none" stroke="#a7ead8"><path d="M0 60H440M0 95H440M0 130H440M0 165H440M0 200H440" opacity=".24" stroke-dasharray="2 5"/>
<path d="M25 204 380 41" stroke="#f6c590" stroke-width="2" stroke-dasharray="6 5"/><path d="M25 204H70V146H128V124H193V91H262V73H325V41H408" stroke-width="3"/>
<g fill="#155451" stroke-width="3"><circle cx="70" cy="146" r="5"/><circle cx="128" cy="124" r="5"/><circle cx="193" cy="91" r="5"/><circle cx="262" cy="73" r="5"/><circle cx="325" cy="41" r="5"/><circle cx="380" cy="41" r="8" stroke="#f6c590"/></g></g></svg>
<div class="label">26　/　成长与资源规划</div><h1>数值体系与逐章预算</h1><p>每天发放相同数量的资源，只按最后一章算，前面的章节能按时达标吗？</p></div></div>
<main><noscript>请启用浏览器的 JavaScript 查看内嵌数据。</noscript>
<section id="controls" class="panel" aria-label="选择规划周期和章节">
<div><small id="periodLabel">规划周期</small><div id="periods" role="group" aria-labelledby="periodLabel"></div></div>
<div><label for="chapter">查看章首</label><div class="steps"><button id="prev" aria-label="上一章">←</button><select id="chapter"></select><button id="next" aria-label="下一章">→</button></div></div>
<button id="reset">重置</button></section>
<section id="overview"><div class="label">01　/　两套恒定日供</div><h2 id="overviewTitle"></h2>
<p class="note">每章首关首通、八件同步强化达到目标级，两项都不晚于目标日才算均达标。两套方案都从第 1 天起固定供给，不是到每章才调一次。</p>
<div id="summaries" class="pair summary"></div>
<article class="panel chapterMap"><div class="row"><h3>哪些章首没赶上？</h3><div id="legend" class="legend"></div></div>
<p class="sub">数字是章号。上格为「仅终点」，下格为「逐章」。选择章号查看两套方案的日期和资源缺口。</p>
<div class="tiles" id="tiles" role="group" aria-label="各章按期达标结果"></div><div id="selection" class="hint row" role="status"></div></article></section>
<section id="budget"><div class="row"><div><div class="label">02　/　章首预算</div><h2 id="budgetTitle"></h2></div><a class="link" href="#controls">更换周期或章节 ↑</a></div>
<p class="note" id="schedule"></p><div class="pair" id="replay"></div>
<article class="panel budget"><div class="row"><h3>七种资源 · 日供与累计缺口</h3><span class="chip" id="budgetChip"></span></div>
<p class="sub">「本章」只看所选章首，「截至本章」取从第 1 章到这里的最高下界。蓝条与绿条只在同一资源内比较。点击约束章号，查看决定逐章日供的章节。</p>
<div id="resources"></div><div class="hint" id="constraintNote"></div></article></section>
<section id="anchor"><div class="row"><div><div class="label">03　/　原始基准</div><h2 id="anchorTitle"></h2></div><a class="link" href="#overview">选其他章 ↑</a></div>
<p class="note">这两栏只跟随章节，不随规划周期变化。日末养成来自 VIP0「挂机＋材料」365 天模拟；攻防来自首关标准面板，二者不相加。</p>
<div class="pair baseline"><article id="growth" class="panel"></article><article id="combat" class="panel"></article></div></section>
<section id="method" class="panel"><div class="label">04　/　读数说明</div><h2>从基准首通日到每日供给</h2>
<p><b>定目标。</b>用各章首关在基准模拟中的首次通关日定位进度。目标日 = 向上取整（本章基准日 × 规划周期 ÷ 末章基准日）。同日跨过多章时，日末通关数和强化档位可以相同。目标强化取首通当天日末的八件同步等级，不是副本准入条件。</p>
<p><b>算供给。</b>每种资源的本章日供下界 = 向上取整（累计需求 ÷ 目标日）。仅终点用末章的下界，逐章取所有章首的最大值。达到正最大值的章节都是约束章；需求始终为 0 时不列约束章。日供差是逐章减仅终点，累计缺口只列按仅终点方案到本章目标日仍缺的总量，不把两种差额相加。</p>
<p><b>分开重放。</b>经验需求已扣除章前首通和前置任务奖励，并考虑沿途的最大缺口；体力包含当前首关。主线按日入账、交任务、试下一关，满足入场条件即假设获胜，不检查推荐战力。体力有结转上限，供给下界不代替重放。强化从 +0 逐级累计八件的五种成本，同时积累，取最晚覆盖日。强化不会反过来解锁主线。</p>
<p><b>看结果。</b>主线重放 365 天，强化覆盖日按累计成本计算，不截到 365 天。只有两项都在 365 天内达成，才取较晚的一天作为联合达成日，不加总等待。期限余量 = 目标日 − 联合达成日，正值表示提前，负值表示逾期。目标日通关与强化是到期时的进度，不是周期结束值。空白以「—」表示，不当作 0。</p>
<p><b>读攻防。</b>只比较推荐键与任务开放级对应的标准面板。按图必经房逐批向上取整再加总整轮；生存房不估清场轮数。固定任务级防御，用峰值单击探针估算满血受击后仍存活的次数。轮伤差额与生命差额是对齐推荐表现的最低值减任务级标准值，正值表示还需补足。它们不计入供给，也不预测真实玩家的通关日期。</p>
</section></main><footer>离线单文件报告 · 数据与脚本均已内嵌<a href="#top">返回顶部 ↑</a></footer>
)HTML";

constexpr const char* script = R"HTML(<script>
(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    function dataset(id) {
        const {c,r} = JSON.parse($(id+'-data').textContent);
        return r.map(values => Object.fromEntries(c.map((name,i) => [name,values[i]])));
    }
    const anchors = dataset('anchors');
    const plans = new Map();
    for (const node of document.querySelectorAll('script[id^="budgets-"]')) {
        const budgets = dataset(node.id.replace(/-data$/,''));
        const days = budgets[0].周期天数;
        plans.set(days,{budgets,replay:dataset(`replay-${days}`)});
    }
    const schemes = ['仅终点','逐章'];
    const states = {'均达标':['both','双'],'仅主线达标':['main','主'],'仅强化达标':['gear','强'],'均未达标':['miss','缺']};
    const esc = v => String(v).replace(/[&<>"']/g,c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const blank = v => v == null || String(v).trim()==='';
    const show = v => blank(v)?'—':esc(v);
    const amount = v => show(v).replace(/^(-?\d+)(\.\d+)?$/,(_,n,f) => n.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f || ''));
    const signed = v => (!blank(v) && Number(v)>0 ? '+' : '')+amount(v);
    const grade = v => blank(v)?'—':'+'+amount(v);
    const day = v => blank(v)?'—':`第 ${amount(v)} 日`;
    const span = v => blank(v)?'—':signed(v)+' 天';
    const names = v => show(v).replace(/\|/g,'、');
    const facts = (pairs,cls='facts') => `<dl class="${cls}">${pairs.map(([name,value,style='']) => `<div><dt>${name}</dt><dd class="${style}">${value}</dd></div>`).join('')}</dl>`;
    const table = (label,headers,rows,cls='') => `<table class="${cls}" aria-label="${esc(label)}"><thead><tr>${headers.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows.map(([name,...values]) => `<tr><th scope="row">${name}</th>${values.map((v,i) => `<td data-title="${headers[i+1]}">${v}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
    const chapter = $('chapter');
    let period;
    for (const a of anchors) chapter.add(new Option(`第 ${a.章} 章`,a.章));
    $('periods').innerHTML = [...plans.keys()].map(n => `<button data-period="${esc(n)}">${show(n)} 天</button>`).join('');
    $('legend').innerHTML = Object.entries(states).map(([name,[cls,mark]]) => `<span><i class="${cls}">${mark}</i>${name}</span>`).join('');

    function summary(scheme,rows) {
        const counts = Object.keys(states).map(name => [name,rows.filter(r => r.期限状态===name).length,states[name][0]]);
        const hits = counts[0][1];
        const note = scheme==='仅终点'?'只按末章目标日和累计需求定日供。':'每种资源都取 37 个章首中最高的日供下界。';
        return `<article class="panel"><div class="row"><h3>${scheme}</h3><div class="headline"><b>${hits}</b><span>/ ${rows.length} 章按期均达标</span></div></div>
            <p class="sub">${note}</p><div class="stack" aria-hidden="true">${counts.map(([,n,cls]) => `<i class="${cls}" style="width:${100*n/rows.length}%"></i>`).join('')}</div>
            <dl class="key">${counts.map(([label,count,cls]) => `<div class="${cls}"><dt>${label}</dt><dd>${count}</dd></div>`).join('')}</dl>
            <small class="caption">未同时达标：${rows.length-hits} 章</small></article>`;
    }
    function status(r) {
        return `<span class="status ${states[r.期限状态][0]}">${show(r.期限状态)}</span>`;
    }
    function replayCard(r) {
        return `<article class="panel"><div class="row"><h3>${show(r.方案)}</h3>${status(r)}</div>
            ${facts([['主线首通日',day(r.主线首通日)],['强化覆盖日',day(r.强化覆盖日)],['联合达成日',day(r.联合达成日)],['期限余量',span(r.期限余量),blank(r.期限余量)?'':Number(r.期限余量)<0?'issue':'ok'],['目标日通关',amount(r.目标日通关)+' 关'],['目标日强化',grade(r.目标日强化)]])}</article>`;
    }
    function selectPeriod(days) {
        period=days;
        $('periods').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed',String(b.dataset.period===days)));
        const {replay} = plans.get(days);
        $('overviewTitle').textContent = `${days} 天内，多少章能按期完成两项目标？`;
        $('summaries').innerHTML = schemes.map(name => summary(name,replay.filter(r => r.方案===name))).join('');
        $('tiles').innerHTML = anchors.map(a => {
            const statuses = schemes.map(name => replay.find(r => r.章===a.章 && r.方案===name).期限状态);
            const label = `第 ${a.章} 章：仅终点${statuses[0]}，逐章${statuses[1]}`;
            return `<button class="tile" data-chapter="${esc(a.章)}" title="${esc(label)}" aria-label="${esc(label)}">${show(a.章)}${statuses.map(s => `<span class="${states[s][0]}">${states[s][1]}</span>`).join('')}</button>`;
        }).join('');
        selectChapter(chapter.value);
    }
    function resources(rows) {
        const bar = (v,total,cls) => `${amount(v)}<span class="bar ${cls}" aria-hidden="true"><i style="width:${Number(total)>0?Number(v)/Number(total)*100:0}%"></i></span>`;
        const links = v => blank(v)?'—':v.split('|').map(c => `<button class="constraint" data-chapter="${esc(c)}" aria-pressed="${chapter.value===c}" aria-label="查看约束章第 ${esc(c)} 章">${show(c)}</button>`).join('');
        const cells = rows.map(r => [show(r.资源),amount(r.累计需求),amount(r.本章日供下界),amount(r.截至本章日供下界),
            bar(r.仅终点日供,r.逐章日供,'main'),bar(r.逐章日供,r.逐章日供,'both'),
            `<span class="${Number(r.日供差)>0?'ok':''}">${signed(r.日供差)}</span>`,
            `<span class="${Number(r.仅终点累计缺口)>0?'issue':''}">${amount(r.仅终点累计缺口)}</span>`,links(r.约束章)]);
        $('resources').innerHTML = table('本章七资源预算',['资源','累计需求','本章日供下界','截至本章下界','仅终点日供','逐章日供','日供差','仅终点累计缺口','约束章'],cells);
        const increased = rows.filter(r => Number(r.日供差)>0);
        const short = rows.filter(r => Number(r.仅终点累计缺口)>0);
        const bind = rows.filter(r => !blank(r.约束章) && r.约束章.split('|').includes(chapter.value));
        $('budgetChip').textContent = `逐章方案提高 ${increased.length} 项日供`;
        const list = rows => rows.map(r => show(r.资源)).join('、');
        $('constraintNote').innerHTML = (short.length ? `仅终点方案到本章目标日仍缺 <b>${list(short)}</b>。` : '仅终点方案到本章目标日没有累计资源缺口，是否按期仍要看重放。')+
            (bind.length ? `第 ${show(chapter.value)} 章约束了 <b>${list(bind)}</b> 的全周期日供。` : '本章没有决定全周期日供的资源。');
    }
    function baseline(a) {
        $('anchorTitle').textContent = `第 ${a.章} 章 · 首通日末养成与首关攻防`;
        $('growth').innerHTML = `<div class="row"><h3>首通当天的日末进度</h3><span class="chip">${day(a.首通日)}</span></div>
            ${facts([['距前章首通',blank(a.距前章天数)?'—':amount(a.距前章天数)+' 天'],['日末等级',amount(a.日末等级)],['日末累计通关',amount(a.日末通关)+' 关'],['八件同步强化',grade(a.日末强化)]])}
            ${facts([['强化增攻',signed(a.强化增攻)],['强化增防',signed(a.强化增防)],['强化增生命',signed(a.强化增生命)],['下步限制',names(a.下步限制)]],'facts strip')}
            <p class="hint">日末强化 ${grade(a.日末强化)} 用作本章规划目标，不是进章要求。若当天继续首通，日末累计通关会超过首关序号 ${show(a.首关序号)}。</p>
            <h3 class="strip">沿途累计需求</h3>${facts(['沿途经验下界','累计体力','累计金币','累计攻击因子','累计防御因子','累计突破装置','累计强化突破石'].map(k => [k,amount(a[k])]))}`;
        const survival = a.首房规则==='生存';
        $('combat').innerHTML = `<div class="row"><h3>首关标准面板对照</h3><span class="chip">首房 · ${show(a.首房规则)}</span></div>
            ${facts([['任务开放级',show(a.任务开放级)],['直接等级',show(a.直接等级)],['推荐键',show(a.推荐键)],['推荐 ÷ 任务级标准',blank(a.推荐除任务级标准)?'—':amount(a.推荐除任务级标准)+'×']])}
            ${table('任务级与推荐面板',['指标','任务级标准','推荐标准'],[['战力',amount(a.任务级标准战力),amount(a.推荐战力)],['所需整轮',amount(a.任务级整轮),amount(a.推荐整轮)],['可承探针（次）',amount(a.任务级可承探针),amount(a.推荐可承探针)]],'stat')}
            <h3 class="strip">对齐推荐表现</h3>${facts([['轮伤差额',signed(a.轮伤差额)],['生命差额',signed(a.生命差额)]])}
            <p class="hint">${survival?'生存房不按击杀血量反推轮伤，整轮和轮伤差额留空。':'轮伤对齐推荐整轮，生命对齐推荐可承探针次数。'}差额为正表示任务级标准面板还需补足，负值表示有余量。</p>
            <p class="sub">推荐键不是直接等级条件。没有直接等级字段也不代表没有任务前置。</p>`;
    }
    function selectChapter(id) {
        chapter.value=id;
        $('prev').disabled = chapter.selectedIndex===0;
        $('next').disabled = chapter.selectedIndex===anchors.length-1;
        $('tiles').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed',String(b.dataset.chapter===id)));
        const a = anchors.find(r => r.章===id), plan = plans.get(period);
        const rows = plan.budgets.filter(r => r.章===id), target = rows[0];
        const replay = schemes.map(name => plan.replay.find(r => r.章===id && r.方案===name));
        $('selection').innerHTML = `<b>第 ${show(id)} 章 · 目标 ${day(target.目标日)}</b>${replay.map(r => `<span>${show(r.方案)} ${status(r)}</span>`).join('')}<a class="link" href="#budget">查看本章预算 ↓</a>`;
        $('budgetTitle').textContent = `第 ${id} 章 · 首副本 ${a.首副本} 与强化 +${target.目标强化}`;
        $('schedule').textContent = `基准第 ${target.基准日} 日首通，末章基准日为第 ${anchors[anchors.length-1].首通日} 日。按 ${period} 天规划，向上取整后本章目标日为第 ${target.目标日} 日。期限余量为正表示提前，负数表示逾期。`;
        $('replay').innerHTML = replay.map(replayCard).join('');
        resources(rows);
        baseline(a);
    }
    $('periods').onclick = e => {
        const b = e.target.closest('[data-period]');
        if (b) selectPeriod(b.dataset.period);
    };
    $('tiles').onclick = $('resources').onclick = e => {
        const b = e.target.closest('[data-chapter]');
        if (!b) return;
        const constraint = b.classList.contains('constraint');
        selectChapter(b.dataset.chapter);
        if (constraint) $('budget').scrollIntoView({block:'start'});
    };
    chapter.onchange = () => selectChapter(chapter.value);
    $('prev').onclick = () => selectChapter(anchors[chapter.selectedIndex-1].章);
    $('next').onclick = () => selectChapter(anchors[chapter.selectedIndex+1].章);
    function reset() {
        chapter.value='5';
        selectPeriod('186');
    }
    $('reset').onclick = reset;
    reset();
})();
</script></body></html>
)HTML";

} // namespace

void architectureReport(const fs::path& root) {
    const auto base = architectureBase(root);
    std::cout << page;
    dataJson("anchors-data", base.anchors);
    for (int days : architecturePeriods) {
        const auto plan = architecturePlan(root, base, days);
        const auto suffix = std::to_string(days) + "-data";
        dataJson("budgets-" + suffix, plan.budgets);
        dataJson("replay-" + suffix, plan.replay);
    }
    std::cout << script;
}

} // namespace hy
