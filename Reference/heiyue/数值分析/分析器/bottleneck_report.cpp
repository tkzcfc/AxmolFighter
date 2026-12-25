#include "bottleneck.hpp"

#include <iostream>

namespace hy {
namespace {

// 保留原键、小数精度和空字段，避免数据中的标签提前闭合 script。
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
<title>章节门槛与停留窗口 · 黑月数值分析</title>
<style>
:root{--ink:#14343d;--muted:#506972;--paper:#f2f6f5;--line:#d5e2df;--jade:#006e60;--mint:#e3f5ef;--gold:#a44914;--sand:#fff0de;--blue:#315fa1;scroll-padding-top:76px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
nav,.intro,main,footer{width:min(1180px,93%);margin:auto}header{position:sticky;top:0;z-index:5;background:white;border-bottom:1px solid var(--line)}nav,.brand,.row,.intro,footer,.controls,.tabs{display:flex;align-items:center;gap:12px}
nav{min-height:56px;gap:clamp(12px,2.5vw,32px);font-size:14px;font-weight:650;white-space:nowrap}.brand{margin-right:auto;gap:8px;font-size:16px}a{text-decoration:none;color:inherit}a:hover,footer a{color:var(--jade)}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(29px,4.1vw,50px);letter-spacing:-.035em;margin:6px 0 10px}h2{font-size:clamp(21px,2.5vw,29px);letter-spacing:-.02em}h3{font-size:18px}
.hero{background:radial-gradient(ellipse at 98% 125%,#157663,transparent 61%),#102f38;color:white;overflow:hidden}.intro{justify-content:space-between;position:relative;isolation:isolate;padding:clamp(24px,4vw,46px) 0;gap:20px}.intro p{color:#d2e6e4}.ridge{position:absolute;right:-8%;bottom:0;width:64%;height:100%;z-index:-1}
.label{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--jade);margin-bottom:4px}.hero .label{color:#9feaca}#totals{display:flex;gap:clamp(12px,2.8vw,32px);flex:none}#totals div{display:flex;flex-direction:column-reverse;border-left:1px solid #7da9a6;padding-left:12px}#totals dt{color:#d4eee7}#totals dd{font-size:31px;line-height:1.25}
section{margin-block:32px}.row,footer{justify-content:space-between;flex-wrap:wrap}.note,small,dt,footer,label,.empty{color:var(--muted);font-size:13px}.note{margin:7px 0 14px;font-size:14px}.panel{min-width:0;background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(15px,2vw,24px)}.pair,.explorer{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
button,select{color:inherit;background:white;font:inherit;font-weight:650;font-variant-numeric:inherit;border:1px solid #bdd0cc;border-radius:8px;min-width:0;max-width:100%;padding:8px 12px;cursor:pointer}button:enabled:hover,select:hover{border-color:var(--jade);background:var(--mint)}button:disabled{opacity:.4;cursor:default}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.controls,.tabs{gap:6px;flex-wrap:wrap}.controls button{width:42px;font-size:19px;padding:5px}.controls select{font-size:16px}.strip{border-top:1px solid var(--line);padding-top:12px;margin-top:14px}.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(118px,100%),1fr));gap:10px 12px}dd{font-weight:650}.facts+small,.plot+small{display:block;margin-top:9px}
.chip,.jump{display:inline-block;color:var(--jade);background:var(--mint);padding:4px 9px;border-radius:6px;font-size:13px;font-weight:650}.open{color:var(--gold);background:var(--sand)}.jump{border-color:#bcded2;background:#fff;padding:7px 10px}.value{color:var(--tone);font-size:clamp(25px,2.7vw,33px);line-height:1.25;font-weight:700}.gap{--tone:var(--gold)}.ratio{--tone:var(--jade)}
.plot{position:relative;margin:14px 6px 0;height:110px;color:var(--tone)}.plot svg{display:block;width:100%;height:88px;cursor:crosshair;overflow:visible}.plot text{fill:var(--muted)}.axis{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}.axis b{color:var(--tone)}.chartline{stroke:currentColor;stroke-width:2.2;fill:none;vector-effect:non-scaling-stroke;stroke-linejoin:round}
#combat{margin-top:14px}.budget{display:grid;grid-template-columns:1.2fr repeat(3,1fr);gap:12px;align-items:center;text-align:right;border-bottom:1px solid var(--line);padding:11px 0}.budget>:first-child{text-align:left}.budget.head{font-size:13px;color:var(--muted);padding-bottom:7px}.budget strong{font-size:18px}.bar{display:block;height:6px;margin-top:3px;background:#ebf0ef;border-radius:3px}.bar i{display:block;background:var(--tone);height:100%;border-radius:inherit}.task{--tone:var(--blue)}.recommend{--tone:var(--jade)}.marker{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--tone);margin-right:5px}.budget small{display:block}#combat .facts{margin-top:13px}.hint{border-left:3px solid var(--jade);background:var(--mint);padding:10px 14px;margin-top:14px;font-size:14px}
.arrival{padding:17px 20px}.arrival .facts{grid-template-columns:repeat(3,minmax(0,1fr));margin-top:12px}.arrival .row{gap:6px}.arrival .strip{font-size:14px}.arrival strong{color:var(--gold)}.timeline{height:12px;margin:14px 4px 4px;position:relative;background:repeating-linear-gradient(to right,#e4ecea 0 calc(25% - 1px),white calc(25% - 1px) 25%);border-radius:3px}.timeline i{position:absolute;top:0;height:100%;min-width:2px;border-radius:2px;background:#c66622}.timeline b{position:absolute;top:-2px;width:6px;height:16px;background:var(--jade);border-radius:3px;transform:translateX(-50%)}.legend{display:inline-flex;gap:5px;align-items:center;margin-right:9px}.legend:before{content:'';width:13px;height:8px;background:#c66622;border-radius:2px}.first:before{background:var(--jade);width:5px;height:13px}
.tabs button[aria-pressed=true]{background:var(--jade);border-color:var(--jade);color:white}.explorer{grid-template-columns:minmax(280px,.83fr) minmax(0,1.4fr);align-items:start}.rail{padding:14px}.rail label{display:flex;align-items:center;gap:6px;cursor:pointer}input{accent-color:var(--jade);width:16px;height:16px;margin:0}#list{max-height:395px;overflow:auto;display:grid;gap:6px;grid-template-columns:minmax(0,1fr);margin-top:12px;padding:3px}.entry{font-size:14px;text-align:left;border-color:var(--line);padding:10px}.entry .row{gap:4px}.entry small{display:block;font-weight:500;margin-top:4px}.entry[aria-pressed=true]{background:var(--mint);border-color:var(--jade);box-shadow:inset 3px 0 var(--jade)}.empty{text-align:center;padding:24px 6px}
#detail .facts{margin-top:12px}#detail h3+small{display:block;margin-top:5px}.reasons{margin-top:16px;padding:10px 14px;background:var(--paper);border-radius:8px}.reasons div{display:grid;grid-template-columns:5.5em 1fr;align-items:baseline}.reasons div+div{border-top:1px solid var(--line);margin-top:8px;padding-top:8px}.short dd{font-size:19px;color:var(--gold)}#method p{margin-top:12px}footer{padding-bottom:28px}
@media(max-width:930px){.intro{flex-direction:column;align-items:start;gap:16px}#totals dd{font-size:24px}.ridge{width:90%}#charts .facts{grid-template-columns:repeat(2,minmax(0,1fr))}.arrival{padding:14px}.explorer{grid-template-columns:290px minmax(0,1fr)}}
@media(max-width:760px){.pair,.explorer{grid-template-columns:minmax(0,1fr)}.panel{padding:15px}section{margin-block:24px}.tabs select{font-size:16px}#list{max-height:215px}.tabs{width:100%}.tabs select{flex:auto}.controls{width:100%}.controls select{flex:auto}.controls button{width:46px}.ridge{width:110%}}
@media(max-width:560px){nav{min-height:48px;gap:10px;font-size:12px}.brand{font-size:13px}.brand svg{display:none}.intro p{font-size:14px}.row{gap:8px}.budget{grid-template-columns:1fr .8fr .9fr 1.4fr;gap:6px;font-size:13px}.budget strong{font-size:14px}.budget .marker{display:none}.budget.head,.budget small,.arrival dt{font-size:12px}.facts{gap:9px}.arrival .facts{grid-template-columns:repeat(2,minmax(0,1fr))}.tabs button{padding:9px 12px}.label{font-size:12px}.arrival .facts div:last-child{grid-column:1/-1}}
@media(max-width:390px){nav{gap:6px}.brand{font-size:12px}.panel{padding:12px}#totals div{padding-left:8px}.tabs button{padding:9px 8px}.tabs select{padding-inline:6px}.budget strong{font-size:13px}.reasons{padding:9px}.reasons div{grid-template-columns:4.5em 1fr}.controls button{width:40px}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#gates">门槛</a><a href="#arrivals">到达</a><a href="#stalls">停留</a><a href="#method">口径</a></nav></header>
<div class="hero"><div class="intro">
<svg class="ridge" viewBox="0 0 660 200" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#99e9cd" opacity=".17"><path id="line" d="M0 220L135 150 213 170 330 61 396 98 516 30 560 46 660 -15"/><use href="#line" y="14"/><use href="#line" y="28"/><use href="#line" y="42"/><use href="#line" y="56"/><use href="#line" y="70"/><use href="#line" y="84"/><use href="#line" y="98"/><use href="#line" y="112"/><use href="#line" y="126"/></g></svg>
<div><div class="label">普通主线　/　配置与模拟</div><h1>章节门槛与停留窗口</h1><p>进章还差多少经验？换一套资源供给，主线与强化分别停在哪里？</p></div><dl id="totals"></dl></div></div>
<main><noscript>请启用浏览器的 JavaScript 查看内嵌数据。</noscript>
<section id="gates"><div class="row"><div><div class="label">01　/　首关配置</div><h2>经验门槛与推荐战力</h2></div>
<div class="controls"><button id="prev" aria-label="上一章">←</button><select id="chapter" aria-label="选择章节"></select><button id="next" aria-label="下一章">→</button></div></div>
<p class="note" id="gateInfo" role="status"></p><div id="charts" class="pair"></div><article class="panel" id="combat"></article></section>
<section id="arrivals"><div class="row"><div><div class="label">02　/　逐日模拟</div><h2 id="arrivalTitle"></h2></div><a class="jump" href="#gates">切换章节 ↑</a></div>
<p class="note">达到入场条件就假设首通，不检查战力。只记录日终仍停在本章首关前的情况，未到本章不等于被本章拦住。<br>
<span class="legend">章首停留</span><span class="legend first">首关首通</span> 横轴为第 1 至 365 日，细标记设有最小宽度，准确日期见各场景。</p>
<div id="windows" class="pair"></div></section>
<section id="stalls"><div class="row"><div><div class="label">03　/　逐段回查</div><h2>主线与强化停留记录</h2></div>
<div class="tabs"><select id="scene" aria-label="选择场景"></select><button data-kind="主线" aria-pressed="true">主线</button><button data-kind="强化" aria-pressed="false">强化</button></div></div>
<p class="note">只列日末仍未通过的关卡或未达到的强化档位。停留天数是连续日末记录数，不是实际等待时长。主线与强化可能同时停留，不能把两者相加。</p>
<div class="explorer"><aside class="panel rail" aria-label="停留记录选择"><div class="row"><small id="count" role="status"></small><label><input id="unresolved" type="checkbox">只看期末未解除</label></div><div id="list"></div></aside>
<article id="detail" class="panel" aria-live="polite" tabindex="-1"></article></div></section>
<section class="panel" id="method"><div class="label">04　/　读数说明</div><h2>配置、战斗预算与日终记录分开看</h2>
<p><b>经验差额。</b>从 1 级起，到任务开放级所需累计经验，减去章前各关一次首通的展示经验和前置任务链经验。正值表示还缺经验，负值表示账面有余；不含日常收入，不是当日余额。直接等级空白不代表没有任务条件。推荐键只查标准面板，不是入场等级。</p>
<p><b>攻防试算。</b>只算首副本的图必经房。四秒一轮，普攻六击、技能三段各中一次，逐击取整，按批向上取整再加总整轮。输出窗口 65%，不预留受击；防守按波算，不计等待。按 KO 清场的批次只算 Boss 血量，生存房不推算击杀需求。峰值探针取敌方按 1 倍系数试算的最大单击；可承次数指满血受击后仍存活的次数，不是实际命中或通关预测。</p>
<p><b>四种 VIP0 供给。</b>1 级、零经验和零资源起步，每天都领两餐共 200 体力。除「仅主线」外，每日固定获得 32,000 经验。两种挂机从第 1 天按界限 100 层、挂机 720 分钟及免费快挂一次结算，不额外给经验。「挂机＋材料」另假设每天补 8 个突破装置，四案都不补强化突破石。</p>
<p><b>日终结算。</b>先入账和升级，再按顺序交任务、尝试首通。需接取的任务不必先交，非关卡目标按假设自动交。主线结束后体力结转上限 150，再做八件同步强化，最高 +380。强化不回填主线条件。推演假设满足入场条件即获胜，不是实际玩家成长日历。</p>
<p><b>停留与解除。</b>同一目标连续出现在日终才归入同一段；解除日不计入停留，期末仍停留只说明第 365 日尚未解除。到级与任务开放可能共用同一笔经验，缺口不能相加。空白以「—」表示，代表不适用或没有记录，数字 0 仍按 0 显示。</p></section>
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
    const gates = dataset('gates'), arrivals = dataset('arrivals'), stalls = dataset('stalls');
    const scenes = [...new Set(arrivals.map(r => r.场景))];
    const esc = v => String(v).replace(/[&<>"']/g,c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const blank = v => v == null || String(v).trim() === '';
    const show = v => blank(v) ? '—' : esc(v);
    const numeric = v => !blank(v) && Number.isFinite(Number(v));
    const amount = v => show(v).replace(/^(-?\d+)(\.\d+)?$/,(_,n,f) => n.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f || ''));
    const signed = v => (numeric(v) && Number(v)>0 ? '+' : '') + amount(v);
    const grade = v => numeric(v) && !String(v).startsWith('+') ? '+'+amount(v) : show(v);
    const day = v => blank(v) ? '—' : `第 ${show(v)} 日`;
    const range = (a,b) => blank(a) || blank(b) ? '—' : a===b ? day(a) : `第 ${show(a)}–${show(b)} 日`;
    const items = pairs => pairs.map(([name,val]) => `<div><dt>${esc(name)}</dt><dd>${val}</dd></div>`).join('');
    const facts = (pairs,cls='facts') => `<dl class="${cls}">${items(pairs)}</dl>`;
    $('totals').innerHTML = items([['普通章节',gates.length],['供给场景',scenes.length],['观察天数',show(arrivals[0].观察天数)]]);
    const chapter = $('chapter');
    for (const g of gates) chapter.add(new Option(`第 ${g.章} 章 · 副本 ${g.首副本}`,g.章));
    chapter.value = '26';

    // 两条曲线各用独立纵轴。战力比取对数，以保留前几章高倍率下的后段变化。
    function plot(key,index,ratio) {
        const transform = ratio ? Math.log : Number;
        const values = gates.map(g => numeric(g[key]) && (!ratio || Number(g[key])>0) ? transform(g[key]) : null);
        const valid = values.filter(v => v!==null);
        const min = Math.min(0,...valid), max = Math.max(0,...valid);
        const x = i => 500*i/(gates.length-1), y = v => 82-76*(v-min)/(max-min || 1);
        const path = values.map((v,i) => v===null ? '' : `${i && values[i-1]!==null?'L':'M'}${x(i)} ${y(v)}`).join(' ');
        const ticks = values.map((v,i) => v===null ? '' : `<circle cx="${x(i)}" cy="${y(v)}" r="${i===index?5:2.3}" fill="currentColor"/>`).join('');
        return `<div class="plot"><svg data-plot viewBox="0 0 500 88" preserveAspectRatio="none" aria-hidden="true">
            <path d="M0 ${y(0)}H500" stroke="#90aaa5" stroke-dasharray="4 4"/><path d="M${x(index)} 0V88" stroke="currentColor" opacity=".48"/>
            <path class="chartline" d="${path}"/>${ticks}</svg><div class="axis"><span>第 1 章</span><b>当前：第 ${show(gates[index].章)} 章</b><span>第 ${show(gates[gates.length-1].章)} 章</span></div></div>`;
    }
    function chartCards(g,index) {
        return `<article class="panel gap"><div class="row"><h3>账面经验差额</h3><span class="value">${signed(g.账面差额)}</span></div>
            <small>较前章变化 ${signed(g.较前章差额变化)}　·　正值为缺口，负值为结余</small>
            ${plot('账面差额',index,false)}<small>虚线为 0 经验。点击曲线切换章节。</small>
            ${facts([['到级累计经验',amount(g.到级经验)],['减：章前首通',amount(g.章前首通经验)],['减：前置任务',amount(g.前置任务经验)]],'facts strip')}</article>
            <article class="panel ratio"><div class="row"><h3>推荐 ÷ 任务级标准</h3><span class="value">${blank(g.推荐除任务级标准)?'—':amount(g.推荐除任务级标准)+'×'}</span></div>
            <small>推荐键 ${show(g.推荐键)}　·　任务开放级 ${show(g.任务开放级)}，不是玩家实际面板</small>
            ${plot('推荐除任务级标准',index,true)}<small>虚线为 1 倍，纵轴用对数刻度。推荐战力不是入场条件。</small>
            ${facts([['推荐战力',amount(g.推荐战力)],['任务级标准战力',amount(g.任务级标准战力)]],'facts strip')}</article>`;
    }
    function combat(g) {
        const cell = (key,other) => {
            const v = g[key];
            if (!numeric(v)) return `<div>${show(v)}</div>`;
            const peak = Math.max(Number(v),numeric(g[other])?Number(g[other]):0);
            return `<div><strong>${amount(v)}</strong><span class="bar"><i style="width:${peak ? Number(v)/peak*100 : 0}%"></i></span></div>`;
        };
        const row = (name,key,other,cls) => `<div class="budget ${cls}"><b><span class="marker"></span>${name}<small>面板键 ${show(key)}</small></b>
            ${['整轮','可承探针','峰值探针'].map(k => cell(name+k,other+k)).join('')}</div>`;
        return `<div class="row"><h3>首关攻防预算</h3><span class="chip">首房 · ${show(g.首房规则)}</span></div>
            <p class="note">${show(g.口径)}。每列独立比较两套标准面板，整轮越少、可承探针次数越多越有利。</p>
            <div class="budget head"><span>标准面板</span><span>所需整轮</span><span>可承探针（次）</span><span>峰值探针（伤害）</span></div>
            ${row('任务级',g.任务开放级,'推荐','task')}${row('推荐',g.推荐键,'任务级','recommend')}
            ${facts([['计入敌 HP',amount(g.计入敌HP)],['试算 HP',amount(g.试算HP)],['追加波数',amount(g.追加波数)],['生存秒',amount(g.生存秒)]])}
            ${blank(g.生存秒)?'':`<p class="hint">生存目标为 ${amount(g.生存秒)} 秒，也可提前清场。不把敌方 HP 当作必须击杀的血量，试算 HP 与整轮留空。</p>`}`;
    }
    function timeline(r) {
        const pos = d => (Number(d)-1)*100/Number(r.观察天数);
        const band = numeric(r.首次停留日) && numeric(r.末次停留日) ? `<i style="left:${pos(r.首次停留日)}%;width:${pos(Number(r.末次停留日)+1)-pos(r.首次停留日)}%"></i>` : '';
        const mark = numeric(r.首通日) ? `<b style="left:${pos(r.首通日)}%"></b>` : '';
        return `<div class="timeline" aria-hidden="true">${band}${mark}</div>`;
    }
    function arrivalCard(r) {
        const stalled = numeric(r.首次停留日);
        const linked = stalled && stalls.find(s => s.场景===r.场景 && s.类别==='主线' && s.目标===r.首副本 && s.起日===r.首次停留日 && s.止日===r.末次停留日);
        const status = `<span class="chip ${blank(r.首通日) && stalled?'open':''}">${show(r.章首状态)}</span>`;
        return `<article class="panel arrival"><div class="row"><h3>${show(r.场景)}</h3>${status}</div>${timeline(r)}
            ${facts([['首关首通',day(r.首通日)],['章末通关',day(r.章末通关日)],['章首停留天数',amount(r.章首停留天数)]])}
            <div class="strip"><div class="row"><span>章首停留　<strong>${range(r.首次停留日,r.末次停留日)}</strong></span>
            ${linked ? `<button class="jump" data-stall="${stalls.indexOf(linked)}">查看这段停留 ↓</button>`:''}</div>
            ${stalled ? `<div>末次阻塞：${show(r.末次阻塞)}</div>`:''}
            ${facts([['末次差到级经验',amount(r.末次差到级经验)],['末次任务差经验',amount(r.末次任务差经验)],['末次差体力',amount(r.末次差体力)]])}</div>
            <div class="strip"><small>第 ${show(r.观察天数)} 日末　等级 ${amount(r.期末等级)}　通关 ${amount(r.期末通关)}　强化 ${grade(r.期末强化)}</small></div></article>`;
    }
    function selectChapter(index) {
        const g = gates[index];
        chapter.selectedIndex = index;
        $('prev').disabled = index===0;
        $('next').disabled = index===gates.length-1;
        $('gateInfo').textContent = `首副本 ${g.首副本}　·　stage_id ${g.stage_id}　·　首关序号 ${g.首关序号}　·　本章 ${g.本章关数} 关　｜　任务 ${g.任务键}　·　任务开放级 ${g.任务开放级}　·　直接等级 ${blank(g.直接等级)?'—':g.直接等级}`;
        $('charts').innerHTML = chartCards(g,index);
        $('combat').innerHTML = combat(g);
        $('arrivalTitle').textContent = `第 ${g.章} 章 · 到达与章首停留`;
        $('windows').innerHTML = arrivals.filter(r => r.章===g.章).map(arrivalCard).join('');
    }
    chapter.onchange = () => selectChapter(chapter.selectedIndex);
    $('prev').onclick = () => selectChapter(chapter.selectedIndex-1);
    $('next').onclick = () => selectChapter(chapter.selectedIndex+1);
    $('charts').onclick = e => {
        const svg = e.target.closest('[data-plot]');
        if (!svg) return;
        const rect = svg.getBoundingClientRect();
        const t = Math.min(1,Math.max(0,(e.clientX-rect.left)/rect.width));
        selectChapter(Math.round(t*(gates.length-1)));
    };

    const scene = $('scene');
    for (const name of scenes) scene.add(new Option(name,name));
    scene.value = '挂机＋材料';
    let kind = '主线', records = [];
    const target = r => r.类别==='主线' ? `副本 ${show(r.目标)}` : `强化 ${grade(r.目标)}`;
    const state = r => r.期末仍停留==='1' ? '<span class="chip open">期末仍停留</span>' : `<span class="chip">${day(r.解除日)}解除</span>`;
    function inspect(i) {
        const r = records[i];
        $('list').querySelectorAll('button').forEach((b,j) => b.setAttribute('aria-pressed',String(j===i)));
        if (!r) { $('detail').innerHTML = '<p class="empty">没有可查看的停留记录。</p>'; return; }
        const fields = r.类别==='主线' ? ['差到级经验','差任务经验','差体力'] : ['缺金币','缺攻击因子','缺防御因子','缺突破装置','缺强化突破石'];
        $('detail').innerHTML = `<div class="row"><h3>${show(r.场景)} · ${target(r)}</h3>${state(r)}</div>
            ${facts([['日终停留窗口',range(r.起日,r.止日)],['停留天数',amount(r.停留天数)],['解除日',day(r.解除日)]])}
            <dl class="reasons"><div><dt>起始原因</dt><dd>${show(r.首日原因)}</dd></div><div><dt>段末原因</dt><dd>${show(r.末日原因)}</dd></div></dl>
            ${facts([['起始等级',amount(r.首日等级)],['段末等级',amount(r.末日等级)],['段末累计通关',amount(r.末日通关)],['段末强化',grade(r.末日强化)]])}
            <div class="strip"><b>段末缺口 · ${day(r.止日)}</b>${facts(fields.map(k => [k,amount(r[k])]),'facts short')}</div>
            <p class="hint">${r.类别==='主线'?'到级与任务接取都可能受同一等级限制，两项经验缺口不能相加。':'按下一档八件同步强化的整组需求比较。任一资源不足就暂停，不预扣其余资源。'}</p>`;
    }
    function filter(preferred) {
        document.querySelectorAll('[data-kind]').forEach(b => b.setAttribute('aria-pressed',String(b.dataset.kind===kind)));
        const all = stalls.filter(r => r.场景===scene.value && r.类别===kind);
        records = $('unresolved').checked ? all.filter(r => r.期末仍停留==='1') : all;
        $('count').textContent = `${records.length} / ${all.length} 段`;
        const list = $('list');
        list.innerHTML = records.map((r,i) => `<button class="entry" data-index="${i}"><span class="row"><b>${target(r)}</b>${state(r)}</span>
            <small>${range(r.起日,r.止日)}　·　${amount(r.停留天数)} 个日末</small><small>段末：${show(r.末日原因)}</small></button>`).join('') || '<p class="empty">没有符合条件的停留段。</p>';
        inspect(Math.max(0,records.indexOf(preferred)));
        const active = list.querySelector('[aria-pressed=true]');
        list.scrollTop = 0;
        if (active) list.scrollTop = active.getBoundingClientRect().top-list.getBoundingClientRect().top-3;
    }
    scene.onchange = $('unresolved').onchange = () => filter();
    document.querySelectorAll('[data-kind]').forEach(b => b.onclick = () => {kind=b.dataset.kind; filter();});
    $('list').onclick = e => {
        const b = e.target.closest('[data-index]');
        if (b) inspect(Number(b.dataset.index));
    };
    $('windows').onclick = e => {
        const b = e.target.closest('[data-stall]');
        if (!b) return;
        const r = stalls[Number(b.dataset.stall)];
        kind = r.类别;
        scene.value = r.场景;
        $('unresolved').checked = false;
        filter(r);
        $('detail').focus({preventScroll:true});
        $('stalls').scrollIntoView({block:'start'});
    };
    selectChapter(chapter.selectedIndex);
    filter();
})();
</script></body></html>
)HTML";

} // namespace

void bottleneckReport(const fs::path& root) {
    const auto g = bottleneckGates(root);
    const auto t = bottleneckTimeline(root, 365);
    std::cout << page;
    dataJson("gates-data", g);
    dataJson("arrivals-data", t.arrivals);
    dataJson("stalls-data", t.stalls);
    std::cout << script;
}

} // namespace hy
