#include "sensitivity.hpp"

#include <iostream>

namespace hy {
namespace {

// 保留原键和空值；数据内的标签不能提前闭合 script。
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
<title>参数敏感性对照 · 黑月数值分析</title>
<style>
:root{--ink:#14343d;--muted:#506972;--paper:#f2f6f5;--line:#d5e2df;--jade:#006e60;--mint:#e0f4ed;--gold:#9c4311;--sand:#fff0de;--blue:#315fa1;scroll-padding-top:74px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
nav,.intro,main,footer{width:min(1180px,93%);margin:auto}header{position:sticky;top:0;z-index:3;background:white;border-bottom:1px solid var(--line)}nav,.brand,.row,footer,.tabs,.steps,.legend{display:flex;align-items:center;gap:12px}
nav{min-height:56px;gap:clamp(12px,2.5vw,32px);font-size:14px;font-weight:650;white-space:nowrap}.brand{margin-right:auto;gap:8px;font-size:16px}a{color:inherit;text-decoration:none}a:hover,footer a{color:var(--jade)}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(30px,4.1vw,50px);letter-spacing:-.035em;margin:6px 0 10px}h2{font-size:clamp(21px,2.45vw,28px);letter-spacing:-.02em}h3{font-size:18px}
.hero{background:radial-gradient(ellipse at 85% 125%,#157663,transparent 59%),#102f38;color:white;overflow:hidden}.intro{position:relative;isolation:isolate;padding:clamp(24px,3.5vw,44px) 0 58px}.intro p{color:#d2e6e4}.sliders{position:absolute;right:3%;top:-10%;height:120%;z-index:-1}
.label{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--jade);margin-bottom:4px}.hero .label{color:#9feaca}.row,footer{justify-content:space-between;flex-wrap:wrap}.note,small,dt,footer,label,.legend{color:var(--muted);font-size:13px}.note{margin:7px 0 14px;font-size:14px}
section{margin-block:32px}.panel{min-width:0;background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(15px,2vw,24px)}#controls{position:relative;margin:-30px 0 0;box-shadow:0 7px 22px #123c370a;padding-block:18px;display:grid;grid-template-columns:1fr 1fr auto;align-items:end;gap:16px}label{font-weight:650}label small{font-weight:400}
button,select,input{color:var(--ink);background:white;font:inherit;font-weight:650;font-variant-numeric:inherit;border:1px solid #baccce;border-radius:8px;min-width:0;max-width:100%;padding:8px 10px}button,select{cursor:pointer}input,select{display:block;font-size:16px;width:100%;height:44px}button:enabled:hover,select:hover,input:hover{border-color:var(--jade)}button:enabled:hover{background:var(--mint)}button:disabled{opacity:.45;cursor:default}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.steps,.tabs{gap:6px}.steps{margin-top:4px}.steps button{height:44px;width:46px;font-size:18px;line-height:1}#reset{color:var(--jade);height:44px;padding-inline:22px}.link,.tabs button{color:var(--jade);font-size:14px;padding:6px 12px;border:1px solid #c5d8d4;border-radius:7px;font-weight:650}.link:hover{background:var(--mint)}.tabs button[aria-pressed=true]{color:white;background:var(--jade);border-color:var(--jade)}[aria-invalid=true]{border-color:var(--gold);background:var(--sand)}#error:not(:empty){grid-column:1/-1;color:var(--gold);font-weight:650}
.legend{flex-wrap:wrap;gap:6px 10px;margin-top:14px}.legend b{font-weight:650;color:var(--ink)}.chip{display:inline-block;font-size:13px;font-weight:650;padding:3px 9px;border-radius:6px;color:var(--jade);background:var(--mint)}.good{color:var(--jade);background:var(--mint)}.bad{color:var(--gold);background:var(--sand)}.neutral{color:var(--muted);background:#eef3f3}
.summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(136px,100%),1fr));gap:10px 18px;border-bottom:1px solid var(--line);padding-bottom:16px;margin-bottom:16px}.summary dd{font-weight:700;line-height:1.35;font-size:clamp(18px,2vw,23px);margin-top:3px}.summary .names{font-size:16px}.tabs{flex-wrap:wrap}.subtitle{font-size:14px;color:var(--muted)}
.axes{display:grid;gap:6px;margin:12px 0 20px}.axis{display:grid;grid-template-columns:minmax(164px,1.2fr) repeat(var(--count),minmax(0,1fr));align-items:stretch;gap:7px;padding:6px 8px;border:1px solid var(--line);width:100%;transition:border-color .14s}.axis[aria-pressed=true]{border-color:var(--jade);box-shadow:inset 3px 0 var(--jade)}.axis[aria-pressed=true] .axisName{color:var(--jade)}.axisName{align-self:center;text-align:left;padding-left:6px}.axisName small{font-weight:500;display:block}.cell{display:flex;align-items:center;justify-content:space-around;padding:8px 5px;gap:3px;border-radius:5px}.cell small{font-size:13px;color:inherit;font-weight:500}.cell strong{font-size:16px}.cell .state{font-size:13px}
.detail{border-top:1px solid var(--line);padding-top:18px}.detail .row{margin-bottom:10px}.detail p{font-size:14px;color:var(--muted);margin-top:10px}table{width:100%;border-spacing:0;text-align:right;font-size:14px}th,td{padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:middle}thead th{font-size:13px;color:var(--muted);font-weight:600;background:var(--paper)}tr>:first-child{text-align:left;padding-left:10px}tr>:last-child{padding-right:10px}tbody tr:hover{background:#f4faf8}tbody th small{display:block;font-weight:500}tr.base{background:#ecf3fa;color:#244d80}tr.base td{font-weight:650}.delta{display:block;margin-top:3px}.delta b{display:inline-block;font-size:13px;padding:1px 6px;border-radius:4px;font-weight:650}.limits{display:inline-block;max-width:15em}.hint{border-left:3px solid var(--jade);background:var(--mint);padding:10px 14px;margin-top:14px;font-size:14px}#method p{margin-top:10px}footer{padding-bottom:28px}
@media(max-width:980px){.sliders{right:-8%;opacity:.55}.cell{flex-direction:column;gap:0;padding:3px}.cell strong{font-size:15px}.axis{grid-template-columns:150px repeat(var(--count),minmax(0,1fr))}.summary{grid-template-columns:repeat(2,minmax(0,1fr))}td,th{padding:9px 5px}}
@media(max-width:800px){.sliders{right:-16%;opacity:.28}section{margin-block:24px}.row{gap:8px}#controls{gap:10px}#reset{padding-inline:12px}table,tbody{display:block}thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}tbody tr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;border-bottom:1px solid var(--line);padding:12px 8px}tbody th,tbody td{border:none;text-align:left;padding:0!important;font-size:15px}tbody td:before{content:attr(data-title);display:block;font-weight:500;color:var(--muted);font-size:12px}tbody th{align-self:center}.delta b{font-size:12px}.limits{max-width:none}}
@media(max-width:680px){#controls{grid-template-columns:repeat(2,minmax(0,1fr))}#reset{grid-column:1/-1;height:38px}.steps{gap:4px}.steps button{width:38px;padding-inline:4px}.axis{grid-template-columns:repeat(var(--count),minmax(0,1fr));gap:5px}.axisName{grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;gap:4px}.axisName small{font-size:12px}.cell strong{font-size:14px}.tabs{gap:4px}.tabs button,.link{font-size:13px;padding:6px 9px}.legend{font-size:13px}}
@media(max-width:540px){nav{min-height:48px;gap:10px;font-size:12px}.brand{font-size:13px}.brand svg{display:none}.intro p{font-size:14px}.label{font-size:12px}.panel{padding:14px}select,input{padding-inline:5px}.steps button{display:none}label small{display:block}.sliders{opacity:.17}tbody tr{grid-template-columns:repeat(2,minmax(0,1fr))}.summary{gap:10px}.summary dd{font-size:17px}.axis{padding:6px;gap:4px}.cell small,.cell .state{font-size:12px}.cell{padding:3px 1px}.axisName{font-size:14px}.detail h3{font-size:17px}.legend .chip{font-size:12px}.subtitle{font-size:13px}}
@media(max-width:390px){nav{gap:6px}.brand{font-size:12px}.panel{padding:12px}.tabs button{padding:6px}.axis{gap:3px;padding:5px}.cell strong{font-size:13px}.cell small{font-size:11px}.axisName{padding-left:4px}.summary dd{font-size:16px}.steps{gap:3px}.link{padding:5px 7px}tbody tr{padding-inline:5px}}
@media(max-width:540px){.axes.wide .axis{grid-template-columns:repeat(2,minmax(0,1fr))}.axes.wide .cell{flex-direction:row;gap:2px}.tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));width:100%}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#growth">主线</a><a href="#upgrades">强化</a><a href="#combat">攻防</a><a href="#method">口径</a></nav></header>
<div class="hero"><div class="intro">
<svg class="sliders" viewBox="0 0 350 240" aria-hidden="true"><g transform="skewX(-21) translate(72)" stroke="#94ecce" fill="none">
<path d="M18 0V240M72 0V240M126 0V240M180 0V240M234 0V240M288 0V240" opacity=".35"/>
<path d="M33 0V240M87 0V240M141 0V240M195 0V240M249 0V240M303 0V240" opacity=".32" stroke-dasharray="1 10" stroke-width="7"/>
<path d="M18 137V240M72 83V240M126 112V240M180 52V240M234 96V240M288 149V240" stroke-width="4" opacity=".28"/>
<g fill="#97e4c7" stroke-width="4" stroke="#135049"><circle cx="18" cy="137" r="9"/><circle cx="72" cy="83" r="9"/><circle cx="126" cy="112" r="9"/><circle cx="180" cy="52" r="9"/><circle cx="234" cy="96" r="9"/><circle cx="288" cy="149" r="9"/></g></g></svg>
<div class="label">24　/　可复用模型</div><h1>参数敏感性对照</h1><p>一次只改一项，比较首通日、强化进度和首关攻防的变化。</p></div></div>
<main><noscript>请启用浏览器的 JavaScript 查看内嵌数据。</noscript>
<section id="controls" class="panel" aria-label="对照目标">
<div><label for="chapter">主线章节 <small>联动首关攻防</small></label><div class="steps"><button data-step="-1" aria-label="上一章">←</button><select id="chapter"></select><button data-step="1" aria-label="下一章">→</button></div></div>
<div><label for="grade">强化目标 <small>+1 至 +380</small></label><div class="steps"><button data-grade="-1" aria-label="降低一级">−</button><input type="number" id="grade" min="1" max="380" step="1" required value="101" inputmode="numeric" aria-describedby="error"><button data-grade="1" aria-label="提高一级">+</button></div></div>
<button id="reset">重置对照</button><p id="error" role="alert" hidden></p></section>
<div class="legend"><b>挂机＋材料 · 365 天</b><span>差值 = 试算 − 基准</span><span class="chip good">更有利</span><span class="chip bad">更不利</span><span>0 表示不变，— 表示无可比值。</span></div>
<section id="growth"><div class="row"><div><div class="label">01　/　主线进度</div><h2 id="growthTitle"></h2></div><a class="link" href="#controls">切换章节 ↑</a></div>
<p class="note" id="growthInfo"></p><article class="panel" id="growthPanel"></article></section>
<section id="upgrades"><div class="row"><div><div class="label">02　/　八件同步强化</div><h2 id="upgradesTitle"></h2></div><a class="link" href="#controls">修改目标 ↑</a></div>
<p class="note">对比达到目标的资源覆盖天数和第 365 日末的强化等级。双因子同时调整攻击与防御因子，强化突破石按每天投入个数试算。</p>
<article class="panel" id="upgradesPanel"></article></section>
<section id="combat"><div class="row"><div><div class="label">03　/　任务级标准面板</div><h2 id="combatTitle"></h2></div><a class="link" href="#controls">切换章节 ↑</a></div>
<p class="note" id="combatInfo"></p><article class="panel" id="combatPanel"></article>
<p class="hint">攻防只跟随章节。既不使用第 365 日的角色等级，也不把强化属性叠加到标准面板上。这些是静态压力对照，不是实际战斗预测。</p></section>
<section id="method" class="panel"><div class="label">04　/　读数说明</div><h2>如何读这些变化？</h2>
<p><b>每行单独试算。</b>百分比表示基准值的倍数，例如 90% 表示调低 10%，不是增加 90%。每日供给乘比例后向下取整，多个比例可能落在同一个整数。强化突破石从零供给改为固定个数，不计算百分比。不在档位之间插值，也不把不同试算的收益加在一起。</p>
<p><b>主线。</b>以「挂机＋材料」的固定经验和毛体力为基准，首通与任务奖励仍按进度结算。满足入场条件即假设首通，不检查战力。最早日只考虑沿途经验与累计体力的必要下界，不保证当日能通过。晚于下界是同一试算内的首通日减最早日；首通日差则是试算与基准的比较，任一日期缺失就不计算。</p>
<p><b>强化。</b>从 +0 逐级累计八件成本。各资源同时积累，覆盖天数取最慢一项，不相加，也不截到 365 天。正需求遇到零供给即无法覆盖；限制资源可能并列。期末强化和增攻、增防、增生命只看第 365 日的实际模拟档位，不代表目标档属性。调整强化供给不改变主线轨迹。</p>
<p><b>攻防。</b>按任务开放级取标准面板，四秒一轮，普攻六击、技能三段各中一次。按图必经房逐批计算所需整轮再求和，生存房不推算清场轮数。峰值探针是单次伤害的压力参照，可承次数要求满血承受这些攻击后仍存活。轮伤和可承次数越高越有利；峰值探针和所需整轮越低越有利。</p>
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
    const growth = dataset('growth'), upgrades = dataset('upgrades'), combat = dataset('combat');
    const esc = v => String(v).replace(/[&<>"']/g,c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const blank = v => v == null || String(v).trim()==='';
    const show = v => blank(v) ? '—' : esc(v);
    const amount = v => show(v).replace(/^(-?\d+)(\.\d+)?$/,(_,n,f) => n.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f || ''));
    const signed = v => (!blank(v) && Number(v)>0 ? '+' : '') + amount(v);
    const gradeText = v => blank(v) ? '—' : '+'+amount(v);
    const day = v => blank(v) ? '—' : `第 ${amount(v)} 日`;
    const clearDay = v => blank(v) ? '期内未首通' : day(v);
    const coverage = v => blank(v) ? '无法覆盖' : `${amount(v)} 天`;
    const limits = v => `<span class="limits">${show(v).replace(/\|/g,'、')}</span>`;
    const summary = pairs => `<dl class="summary">${pairs.map(([name,val,cls='']) => `<div><dt>${name}</dt><dd class="${cls}">${val}</dd></div>`).join('')}</dl>`;
    const chapter = $('chapter'), grade = $('grade');
    const chapters = [...new Set(growth.map(r => r.章))].sort((a,b) => Number(a)-Number(b));
    for (const id of chapters) chapter.add(new Option(`第 ${id} 章`,id));

    const metrics = {
        growth:[['首通日差','天',-1],['通关数差','关',1]],
        upgrades:[['覆盖天数差','天',-1],['强化级差','级',1]],
        combat:[['整轮差','轮',-1],['可承次数差','次',1],['轮伤差','点',1],['探针差','点',-1]]
    };
    const selected = {}, metricIndex = {};
    const tone = (v,direction) => blank(v)||Number(v)===0 ? 'neutral' : Number(v)*direction>0 ? 'good' : 'bad';
    const delta = (v,direction) => `<span class="delta"><b class="${tone(v,direction)}">${signed(v)}</b></span>`;
    const isPercent = r => ['敌方血量','探针倍率'].includes(r.参数);
    const inputValue = (r,base) => amount(base?r.基准值:r.试算值)+(isPercent(r)?'%':'');
    const rate = r => blank(r.比例百分数)?amount(r.试算值)+' 个':amount(r.比例百分数)+'%';
    function effect(r,key,direction) {
        const value = r[key];
        let label = signed(value), style = tone(value,direction);
        // 缺少一端的日期不能作差，改列状态，不把空值当作第零天。
        if (blank(value) && key==='首通日差') {
            label = blank(r.试算首通日) ? '未首通' : '已首通';
            if (blank(r.试算首通日)!==blank(r.基准首通日)) style = blank(r.试算首通日)?'bad':'good';
        }
        if (blank(value) && key==='覆盖天数差') {
            label = blank(r.试算覆盖天数)?'无供给':'可覆盖';
            if (blank(r.试算覆盖天数)!==blank(r.基准覆盖天数)) style = blank(r.试算覆盖天数)?'bad':'good';
        }
        return `<span class="cell ${style}"><small>${rate(r)}</small><strong class="${blank(value)?'state':''}">${label}</strong></span>`;
    }
    function table(title,headers,rows,fields) {
        const row = (r,base) => {
            const label = base?'基准':isPercent(r)||blank(r.比例百分数)?'试算':rate(r);
            const values = fields(r,base);
            return `<tr class="${base?'base':''}"><th scope="row">${label}<small>${inputValue(r,base)}</small></th>${values.map((v,i) => `<td data-title="${headers[i+1]}">${v}</td>`).join('')}</tr>`;
        };
        return `<table aria-label="${esc(title)}"><thead><tr>${headers.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${row(rows[0],true)}${rows.map(r => row(r,false)).join('')}</tbody></table>`;
    }
    function growthTable(rows) {
        return table(rows[0].参数,['每天投入','首通日','最早日','晚于下界（天）','期末等级','累计通关（关）','累计弃置体力'],rows,(r,base) => base ?
            [clearDay(r.基准首通日),'—','—',amount(r.基准期末等级),amount(r.基准累计通关),'—'] :
            [clearDay(r.试算首通日)+delta(r.首通日差,-1),day(r.试算最早日),amount(r.晚于下界天数),amount(r.试算期末等级),amount(r.试算累计通关)+delta(r.通关数差,1),amount(r.试算弃置体力)])+
            '<p>首通日下方是相对基准的天数差，负数表示提前。最早日、晚于下界和累计弃置体力只列试算值。弃置体力为 365 天累计，不是当天余额。</p>';
    }
    function upgradeTable(rows) {
        const axis = rows[0].参数;
        const unit = axis==='双因子'?'每种因子 / 日':axis==='强化突破石'?'个 / 日':'每日供给';
        return table(axis,[unit,'目标覆盖天数','限制资源','期末强化','期末增攻','期末增防','期末增生命'],rows,(r,base) => base ?
            [coverage(r.基准覆盖天数),limits(r.基准限制资源),gradeText(r.基准期末强化),amount(r.基准增攻),amount(r.基准增防),amount(r.基准增生命)] :
            [coverage(r.试算覆盖天数)+delta(r.覆盖天数差,-1),limits(r.试算限制资源),gradeText(r.试算期末强化)+delta(r.强化级差,1),amount(r.试算增攻),amount(r.试算增防),amount(r.试算增生命)])+
            '<p>目标覆盖天数不设 365 天上限。有需求却无供给时显示「无法覆盖」，不计算天数差。期末属性增量来自第 365 日的强化档位，与所选目标级分开看。</p>';
    }
    function combatTable(rows) {
        const axis = rows[0].参数;
        return table(axis,[isPercent(rows[0])?'相对基准':'面板值','轮伤','所需整轮','峰值探针','可承探针（次）'],rows,(r,base) => base ?
            [amount(r.基准轮伤),amount(r.基准整轮),amount(r.基准峰值探针),amount(r.基准可承探针)] :
            [amount(r.试算轮伤)+delta(r.轮伤差,1),blank(r.试算整轮)?'—':amount(r.试算整轮)+delta(r.整轮差,-1),amount(r.试算峰值探针)+delta(r.探针差,-1),amount(r.试算可承探针)+delta(r.可承次数差,1)])+
            '<p>每项下方为试算减基准。参照攻、防、生命列调整后的面板数值；敌方血量和探针倍率列相对基准的百分比，不是绝对血量或伤害。</p>';
    }
    const details = {growth:growthTable,upgrades:upgradeTable,combat:combatTable};
    function compare(id,rows,facts) {
        const panel = $(id+'Panel'), groups = new Map();
        for (const row of rows) {
            if (!groups.has(row.参数)) groups.set(row.参数,[]);
            groups.get(row.参数).push(row);
        }
        const survival = id==='combat' && !blank(rows[0].生存秒);
        const index = survival && metricIndex[id]===0 ? 1 : metricIndex[id];
        const [key,unit,direction] = metrics[id][index];
        const names = [...groups.keys()];
        const buttons = metrics[id].map(([name,u],i) => `<button data-metric="${i}" aria-pressed="${i===index}" ${survival&&i===0?'disabled':''}>${name}（${u}）</button>`).join('');
        const axes = names.map((name,i) => {
            const variants = groups.get(name);
            const daily = id==='combat'?'':name==='双因子'?' / 种 / 日':' / 日';
            return `<button class="axis" data-axis="${i}" aria-controls="${id}Detail" style="--count:${variants.length}"><span class="axisName">${esc(name)}<small>基准 ${inputValue(variants[0],true)}${daily}</small></span>
                ${variants.map(r => effect(r,key,direction)).join('')}</button>`;
        }).join('');
        panel.innerHTML = facts+`<div class="row"><div class="tabs" role="group" aria-label="对比指标">${buttons}</div>
            <span class="subtitle">${key} · ${direction<0?'负':'正'}数更有利，单位：${unit}。选一行看明细。</span></div>
            <div class="axes ${unit==='点'?'wide':''}">${axes}</div><div class="detail" id="${id}Detail" aria-live="polite"></div>`;
        function select(name) {
            selected[id] = name;
            panel.querySelectorAll('[data-axis]').forEach((b,i) => b.setAttribute('aria-pressed',String(names[i]===name)));
            const variants = groups.get(name);
            $(id+'Detail').innerHTML = `<div class="row"><h3>${esc(name)} · ${variants.length} 档试算</h3><a class="link" href="#${id}">换参数 ↑</a></div>`+details[id](variants);
        }
        panel.onclick = e => {
            const axis = e.target.closest('[data-axis]'), metric = e.target.closest('[data-metric]');
            if (axis) {
                select(names[Number(axis.dataset.axis)]);
                const detail = $(id+'Detail');
                if (detail.getBoundingClientRect().top>window.innerHeight-140) detail.scrollIntoView({block:'start'});
            }
            if (metric) {
                metricIndex[id] = Number(metric.dataset.metric);
                compare(id,rows,facts);
                panel.querySelectorAll('[data-metric]')[metricIndex[id]].focus({preventScroll:true});
            }
        };
        select(selected[id] || names[0]);
    }
    function updateChapter() {
        document.querySelectorAll('[data-step]').forEach(b => {
            const i = chapter.selectedIndex+Number(b.dataset.step);
            b.disabled = i<0 || i>=chapters.length;
        });
        const g = growth.filter(r => r.章===chapter.value), c = combat.filter(r => r.章===chapter.value);
        const a = g[0], b = c[0];
        $('growthTitle').textContent = `第 ${a.章} 章 · 首通日如何变化？`;
        $('growthInfo').textContent = `首副本 ${a.首副本}　·　首关序号 ${a.首关序号}　｜　按基准的 10%、50%、90%、110%、150% 分别调整每日固定经验或毛体力。`;
        compare('growth',g,summary([['基准首通日',clearDay(a.基准首通日)],['基准期末等级',amount(a.基准期末等级)],['基准累计通关',amount(a.基准累计通关)+' 关']]));
        $('combatTitle').textContent = `第 ${b.章} 章 · 首关攻防压力`;
        $('combatInfo').textContent = `首副本 ${b.首副本}　·　stage_id ${b.stage_id}　·　任务开放级 ${b.任务开放级}　·　首房规则：${b.首房规则}`+
            (blank(b.生存秒)?'':`　｜　生存 ${b.生存秒} 秒，不估清场轮数，保留轮伤和承伤参照。`);
        compare('combat',c,summary([['基准轮伤',amount(b.基准轮伤)],['基准整轮',amount(b.基准整轮)],['基准峰值探针',amount(b.基准峰值探针)],['基准可承探针',amount(b.基准可承探针)+' 次']]));
    }
    function updateGrade() {
        const level = grade.valueAsNumber, valid = grade.validity.valid && Number.isInteger(level);
        grade.setAttribute('aria-invalid',String(!valid));
        $('error').hidden = valid;
        $('error').textContent = valid?'':'强化目标请输入 1 至 380 的整数。';
        document.querySelectorAll('[data-grade]').forEach(b => {
            const n = level+Number(b.dataset.grade);
            b.disabled = !valid || n<1 || n>380;
        });
        $('upgradesPanel').hidden = !valid;
        if (!valid) { $('upgradesTitle').textContent='请先填写有效的强化目标'; return; }
        const u = upgrades.filter(r => Number(r.目标级)===level), a = u[0];
        $('upgradesTitle').textContent = `目标 +${level} · 哪项供给会改变进度？`;
        compare('upgrades',u,summary([['基准覆盖天数',coverage(a.基准覆盖天数)],['基准限制资源',limits(a.基准限制资源),'names'],['基准期末强化',gradeText(a.基准期末强化)]]));
    }
    function reset() {
        chapter.value='26'; grade.value='101';
        for (const id of Object.keys(metrics)) {selected[id]=''; metricIndex[id]=0;}
        updateChapter(); updateGrade();
    }
    chapter.onchange = updateChapter;
    grade.oninput = grade.onchange = updateGrade;
    document.querySelectorAll('[data-step]').forEach(b => b.onclick = () => {chapter.selectedIndex+=Number(b.dataset.step); updateChapter();});
    document.querySelectorAll('[data-grade]').forEach(b => b.onclick = () => {grade.valueAsNumber+=Number(b.dataset.grade); updateGrade();});
    $('reset').onclick = reset;
    reset();
})();
</script></body></html>
)HTML";

} // namespace

void sensitivityReport(const fs::path& root) {
    const auto growth = sensitivityGrowth(root);
    const auto upgrades = sensitivityUpgrades(root);
    const auto combat = sensitivityCombat(root);
    std::cout << page;
    dataJson("growth-data", growth);
    dataJson("upgrades-data", upgrades);
    dataJson("combat-data", combat);
    std::cout << script;
}

} // namespace hy
