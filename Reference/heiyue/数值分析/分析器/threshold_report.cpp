#include "threshold.hpp"

#include <iostream>

namespace hy {
namespace {

// 原键、空字段和数值精度都保留为字符串，标签不能提前闭合 script。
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
<title>反推供给与攻防门槛 · 黑月数值分析</title>
<style>
:root{--ink:#14343d;--muted:#506972;--paper:#f2f6f5;--line:#d5e2df;--jade:#006e60;--mint:#e3f5ef;--gold:#9c4311;--sand:#fff0de;--blue:#315fa1;scroll-padding-top:74px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
nav,.intro,main,footer{width:min(1180px,93%);margin:auto}header{position:sticky;top:0;z-index:3;background:white;border-bottom:1px solid var(--line)}nav,.brand,.row,footer,.presets{display:flex;align-items:center;gap:12px}
nav{min-height:56px;gap:clamp(12px,2.5vw,32px);font-size:14px;font-weight:650;white-space:nowrap}.brand{margin-right:auto;gap:8px;font-size:16px}a{color:inherit;text-decoration:none}a:hover,footer a{color:var(--jade)}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(29px,4.1vw,50px);letter-spacing:-.035em;margin:6px 0 10px}h2{font-size:clamp(21px,2.45vw,28px);letter-spacing:-.02em}h3{font-size:18px}
.hero{background:radial-gradient(ellipse at 85% 125%,#157663,transparent 59%),#102f38;color:white;overflow:hidden}.intro{position:relative;isolation:isolate;padding:clamp(24px,3.5vw,44px) 0 58px}.intro p{color:#d2e6e4}.instrument{position:absolute;right:1%;top:-14%;height:125%;z-index:-1}
.label{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--jade);margin-bottom:4px}.hero .label{color:#9feaca}.row,footer{justify-content:space-between;flex-wrap:wrap}.note,small,dt,footer,label,.presets{color:var(--muted);font-size:13px}.note{margin:7px 0 14px;font-size:14px}
section{margin-block:32px}.panel{min-width:0;background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(15px,2vw,24px)}#controls{position:relative;margin:-30px 0 0;box-shadow:0 7px 22px #123c370a;padding-block:18px}.inputs{display:grid;grid-template-columns:1.2fr 1fr 1fr 1fr;gap:14px}label{font-weight:650}label small{font-weight:400}
button,select,input{color:var(--ink);background:white;font:inherit;font-weight:650;font-variant-numeric:inherit;border:1px solid #baccce;border-radius:8px;min-width:0;max-width:100%;padding:8px 10px}button,select{cursor:pointer}input,select{display:block;font-size:16px;margin-top:4px;width:100%;height:45px}button:hover,select:hover,input:hover{border-color:var(--jade)}button:hover{background:var(--mint)}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.presets{margin-top:13px;gap:6px;flex-wrap:wrap}.presets button,.link{font-size:13px;color:var(--jade);padding:5px 11px;border:1px solid var(--line);border-radius:7px;font-weight:650}.presets button[aria-pressed=true]{background:var(--jade);border-color:var(--jade);color:white}.link:hover{background:var(--mint)}#reset{margin-left:auto}[aria-invalid=true]{border-color:var(--gold);background:var(--sand)}#error:not(:empty){color:var(--gold);font-weight:650;margin-top:12px}
.summary,.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.summary{grid-template-columns:1fr 1fr 1.2fr;border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:12px}.summary>div+div{border-left:1px solid var(--line);padding-left:clamp(12px,2.5vw,32px)}dd{font-weight:650}.summary dd,.value{font-size:clamp(21px,2.4vw,28px);line-height:1.35;margin-top:3px;font-weight:700;color:var(--jade)}.summary dd.issue,.issue{color:var(--gold)}.summary dd.text{font-size:clamp(17px,2vw,23px)}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(138px,100%),1fr));gap:12px;margin:12px 0}.metrics dd{font-size:17px}.strip{border-top:1px solid var(--line);padding-top:14px;margin-top:14px}.chip{display:inline-block;color:var(--jade);background:var(--mint);font-size:13px;font-weight:650;border-radius:6px;padding:3px 8px}.chip.warn{color:var(--gold);background:var(--sand)}
table{width:100%;border-spacing:0;text-align:right;font-size:14px;white-space:nowrap}th,td{padding:12px 8px;border-bottom:1px solid var(--line)}thead th{font-size:13px;color:var(--muted);font-weight:600;background:var(--paper)}tr>:first-child{text-align:left;padding-left:12px}tr>:last-child{padding-right:12px}tbody tr:hover{background:#f5faf8}tbody th small{display:block;font-weight:500}.binding th{border-left:3px solid #c05b1b;padding-left:9px}.binding th small{color:var(--gold)}.short{color:var(--gold);font-weight:700}.ok{color:var(--jade);font-weight:650}
.track{display:block;background:#e1ebe8;height:5px;border-radius:4px;margin-top:4px}.track i{display:block;background:var(--jade);height:100%;border-radius:inherit}.short .track i{background:#d87335}.hint{border-left:3px solid var(--jade);background:var(--mint);padding:10px 14px;margin-top:14px;font-size:14px}.caption{display:block;margin-top:10px}.formula{padding:12px 14px;background:var(--paper);border-radius:8px;font-size:14px}.formula b{color:var(--jade)}.formula p+p,#method p{margin-top:9px}
.target{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:6px;margin:14px 0}.target .issue{color:var(--gold)}.scale{display:grid;grid-template-columns:5em minmax(0,1fr) auto;align-items:center;gap:8px;margin-bottom:6px;font-size:14px}.scale .track{height:9px;margin:0}.scale.task .track i{background:var(--blue)}.scale b{min-width:6.3em;text-align:right}.pair article{display:flex;flex-direction:column}.pair .formula{margin-top:auto}.pair .metrics{grid-template-columns:repeat(2,minmax(0,1fr))}footer{padding-bottom:28px}
@media(max-width:1000px){.instrument{right:-6%;opacity:.7}.inputs{grid-template-columns:repeat(2,minmax(0,1fr))}table{font-size:13px}td,th{padding-inline:5px}}
@media(max-width:900px){table,tbody{display:block;white-space:normal}thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}tbody tr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px 14px;border-bottom:1px solid var(--line);padding:14px 0}tbody th,tbody td{border:none;text-align:left;padding:0!important;font-size:15px}tbody td:before{content:attr(data-title);display:block;font-weight:500;color:var(--muted);font-size:12px}.binding th{border:0}.binding th:before{content:'◆';color:var(--gold);font-size:11px;margin-right:4px}.summary{margin-bottom:0}.instrument{right:-12%;opacity:.45}}
@media(max-width:760px){.pair{grid-template-columns:minmax(0,1fr)}.instrument{right:-25%;opacity:.27}section{margin-block:24px}.summary{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.summary div:last-child{grid-column:1/-1;padding:0;border:0}.summary div:last-child dt,.summary div:last-child dd{display:inline;font-size:14px}.summary div:last-child dt{margin-right:10px}.summary div:last-child dd{font-size:16px}.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.row{gap:8px}}
@media(max-width:580px){nav{min-height:48px;gap:10px;font-size:12px}.brand{font-size:13px}.brand svg{display:none}.intro p{font-size:14px}.label{font-size:12px}.inputs{gap:10px}.panel{padding:14px}label small{font-size:12px}select,input{padding-inline:7px}.presets button{padding:6px 9px}.presets span{display:none}tbody tr{grid-template-columns:repeat(2,minmax(0,1fr))}tbody th{align-self:center}tbody td:before{font-size:13px}.summary dd{font-size:19px}.formula{padding:10px}.metrics dd{font-size:16px}.link{padding:5px 8px}}
@media(max-width:390px){nav{gap:6px}.brand{font-size:12px}.panel{padding:12px}.presets{gap:4px}.presets button{padding:6px 7px}.inputs{gap:8px}select,input{padding-inline:4px}label small{display:block}label{align-self:end}.scale{font-size:13px;gap:5px}.summary dd{font-size:17px}.summary{gap:8px}.summary>div+div{padding-left:8px}.summary>div:last-child{padding:0}.metrics{gap:8px}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#gates">主线</a><a href="#upgrades">强化</a><a href="#combat">攻防</a><a href="#method">口径</a></nav></header>
<div class="hero"><div class="intro">
<svg class="instrument" viewBox="0 0 380 260" aria-hidden="true"><g fill="none" stroke="#9feaca" stroke-opacity=".28">
<circle cx="214" cy="122" r="126" stroke-dasharray="1 5" stroke-width="10"/><circle cx="214" cy="122" r="109"/><circle cx="214" cy="122" r="76"/><circle cx="214" cy="122" r="43"/>
<path d="M0 122H380M214 0V260M107 229L321 15M107 15L321 229"/><path d="M25 210 108 157 141 166 214 122 246 130 329 49" stroke="#a6f4d6" stroke-width="2" stroke-opacity=".8"/></g>
<g fill="#afe6d3"><circle cx="108" cy="157" r="3"/><circle cx="141" cy="166" r="3"/><circle cx="214" cy="122" r="5"/><circle cx="246" cy="130" r="3"/><circle cx="329" cy="49" r="4"/></g></svg>
<div class="label">23　/　可复用模型</div><h1>反推供给与攻防门槛</h1><p>选定目标日，比较每天还缺多少资源。再看同一章首关需要多少轮伤和生命。</p></div></div>
<main><noscript>请启用浏览器的 JavaScript 查看内嵌数据。</noscript>
<section id="controls" class="panel" aria-label="设定目标"><div class="inputs">
<label>普通主线章节<select id="chapter"></select></label><label>供给场景<select id="scene"></select></label>
<label>强化目标 <small>+1 至 +380</small><input type="number" id="grade" min="1" max="380" step="1" required value="201" inputmode="numeric" aria-describedby="error"></label>
<label>目标天数 <small>1 至 365</small><input type="number" id="days" min="1" max="365" step="1" required value="365" inputmode="numeric" aria-describedby="error"></label></div>
<div class="presets" role="group" aria-label="快捷选择天数"><span>常用天数</span><button data-days="7">7 天</button><button data-days="30">30 天</button><button data-days="90">90 天</button><button data-days="180">180 天</button><button data-days="365">365 天</button><button id="reset">重置</button></div>
<p id="error" role="alert"></p></section>
<div id="results" hidden>
<section id="gates"><div class="row"><div><div class="label">01　/　主线供给</div><h2 id="gateTitle"></h2></div><a class="link" href="#controls">修改目标 ↑</a></div>
<p class="note" id="gateInfo"></p><article class="panel" id="gatePanel"></article></section>
<section id="upgrades"><div class="row"><div><div class="label">02　/　八件同步强化</div><h2 id="upgradeTitle"></h2></div><a class="link" href="#controls">修改目标 ↑</a></div>
<p class="note" id="upgradeInfo"></p><article class="panel" id="upgradePanel"></article></section>
<section id="combat"><div class="row"><div><div class="label">03　/　首关攻防</div><h2 id="combatTitle"></h2></div><a class="link" href="#controls">切换章节 ↑</a></div>
<p class="note" id="combatInfo"></p><div id="combatPanels" class="pair"></div>
<p class="hint">差额 = 等效最低值 − 任务级标准值。正数表示还要补足，负数表示已有余量。这里只换标准面板，不叠加强化增量，不改入场条件。</p></section>
</div>
<section id="method" class="panel"><div class="label">04　/　口径与边界</div><h2>下界不是承诺，模拟不是玩家日历</h2>
<p><b>每天要补多少？</b>累计需求除以目标天数，向上取整得到日均下界。需日补是下界减每日供给，最低为 0。累计缺口则直接用需求减去这段时间的总供给，最低为 0。两者是同一缺口的不同算法，不能相加；取整后，日补量乘天数也可能略高于累计缺口。</p>
<p><b>下界与模拟。</b>单项覆盖天数 = 累计需求 ÷ 每日供给，向上取整。无需求记 0；有需求但每天供给为 0，靠当前方案无法覆盖。多项同时积累，取最慢一项，不相加。主线首通最早从第 1 日算。下界可超过目标天数，模拟日期只显示目标日及之前的结果。</p>
<p><b>主线经验与体力。</b>到任务开放级的累计经验减去章前首通经验和前置任务经验，得到本章账面差额。沿途取截至本章的最大差额，最低为 0。奖励已经扣过，不能重复抵扣，也不把直接等级和任务等级的经验相加。累计体力含本章首关，用毛体力比对，未扣弃置量。满足两项下界不保证当日就能进章。</p>
<p><b>逐日模拟。</b>四种 VIP0 方案均从 1 级、零经验和零资源起步，每天领两餐。除「仅主线」外，另计日常与活跃经验。两种挂机从首日按界限 100 层、720 分钟和一次免费快挂结算。「挂机＋材料」再假设每日补 8 个突破装置，不等于补强化突破石。先到账、交任务和推主线，满足入场条件就假设首通，不做战斗判定。体力结转上限 150，再按整组成本逐级强化。</p>
<p><b>攻防参照。</b>推荐键不是入场等级。轮伤按四秒内普攻六击、技能三段各中一次计算。按图必经房逐批取试算 HP，KO 清场和防守波次沿用副本预算。峰值探针是固定防御下敌方 1 倍伤害的最大单击，不是命中频率。静态门槛不模拟走位、等待、受击中断、治疗或护盾，不等于真实通关率。空白用「—」表示，数值 0 保留。</p></section>
</main><footer>离线单文件报告 · 数据与脚本均已内嵌<a href="#top">返回顶部 ↑</a></footer>
)HTML";

constexpr const char* script = R"HTML(<script>
(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    function dataset(id) {
        const {c,r} = JSON.parse($(id+'-data').textContent);
        return r.map(values => Object.fromEntries(c.map((name,i) => [name,values[i]])));
    }
    const gates = dataset('gates'), upgrades = dataset('upgrades'), combat = dataset('combat');
    const resources = ['金币','攻击因子','防御因子','突破装置','强化突破石'];
    const esc = v => String(v).replace(/[&<>"']/g,c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const blank = v => v == null || String(v).trim()==='';
    const show = v => blank(v) ? '—' : esc(v);
    const amount = v => show(v).replace(/^(-?\d+)(\.\d+)?$/,(_,n,f) => n.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f || ''));
    const signed = v => (!blank(v) && Number(v)>0 ? '+' : '') + amount(v);
    const facts = (pairs,cls='metrics') => `<dl class="${cls}">${pairs.map(([name,value,style='']) => `<div><dt>${esc(name)}</dt><dd class="${style}">${value}</dd></div>`).join('')}</dl>`;
    const chapter = $('chapter'), scene = $('scene'), grade = $('grade'), days = $('days');
    for (const r of combat) chapter.add(new Option(`第 ${r.章} 章`,r.章));
    for (const name of new Set(gates.map(r => r.场景))) scene.add(new Option(name,name));

    // 固定供给和覆盖天数不随截止日变化。只重算有期限的下界、补量和可见的模拟结果。
    function budget(name,need,rate,coverage,n,binding=false) {
        const daily = Math.ceil(Number(need)/n), supply = Number(rate)*n;
        return {name,need,rate,coverage,binding,daily,supply,shortage:Math.max(0,Number(need)-supply),extra:Math.max(0,daily-Number(rate))};
    }
    const observed = (date,n) => !blank(date) && Number(date)<=n;
    const day = d => `第 ${amount(d)} 日`;
    const earliest = d => blank(d) ? '无法覆盖' : day(d);
    function ledger(label,rows,n) {
        const headers = ['资源','累计需求',`${n} 天供给`,'累计缺口','日均下界','每日供给','需日补','覆盖天数'];
        const body = rows.map(r => {
            const needed = Number(r.need)>0;
            const status = blank(r.coverage) ? '有需求，零供给' : r.binding ? '限制资源' : !needed ? '无需求' : r.shortage ? '期内不足' : '期内覆盖';
            const bar = needed ? `<span class="track" aria-hidden="true"><i style="width:${Math.min(100,100*r.supply/Number(r.need))}%"></i></span>` : '';
            const values = [amount(r.need),amount(r.supply)+bar,amount(r.shortage),amount(r.daily),amount(r.rate),amount(r.extra),blank(r.coverage)?'无法覆盖':amount(r.coverage)];
            return `<tr class="${r.binding?'binding':''}"><th scope="row">${esc(r.name)}<small>${status}</small></th>` + values.map((v,i) => {
                const style = [1,2,5,6].includes(i) ? (r.shortage ? 'short' : 'ok') : '';
                return `<td class="${style}" data-title="${headers[i+1]}">${v}</td>`;
            }).join('')+'</tr>';
        }).join('');
        return `<table aria-label="${esc(label)}"><thead><tr>${headers.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${body}</tbody></table>
            <small class="caption">横条表示 ${n} 天供给占累计需求的比例，满条为 100% 或以上。需日补按每天固定补入整数计算。</small>`;
    }
    function renderGate(g,n) {
        const arrived = observed(g.模拟首通日,n);
        const rows = [budget('固定经验',g.沿途经验下界,g.每日固定经验,g.经验最早日,n),budget('毛体力',g.累计体力,g.每日毛体力,g.体力最早日,n)];
        $('gateTitle').textContent = `第 ${g.章} 章 · 首通副本 ${g.首副本} 的最低供给`;
        $('gateInfo').textContent = `${g.场景} · ${n} 天　｜　首关序号 ${g.首关序号}　任务开放级 ${g.任务开放级}　直接等级 ${blank(g.直接等级)?'—':g.直接等级}`;
        $('gatePanel').innerHTML = facts([
            ['经验与体力合并最早日',earliest(g.合并最早日),blank(g.合并最早日)||Number(g.合并最早日)>n?'issue':''],
            ['模拟首通日',arrived?day(g.模拟首通日):'期内未首通',arrived?'':'issue'],
            ['模拟晚于下界',arrived?`${amount(g.晚于下界天数)} 天`:'—']
        ],'summary')+ledger('主线经验与体力供给',rows,n)+
        `<p class="hint">本章账面差额 <b>${signed(g.账面差额)}</b> 经验。沿途每一章都要通过，因此取此前至本章的最大缺口 <b>${amount(g.沿途经验下界)}</b>，不把各章差额相加。体力计到本章首关，包含该关消耗。</p>`;
    }
    function renderUpgrade(u,n) {
        const arrived = observed(u.模拟达到日,n), binding = u.限制资源.split('|');
        const rows = resources.map(k => budget(k,u['累计'+k],u['每日'+k],u['覆盖天数'+k],n,binding.includes(k)));
        const impossible = blank(u.整组覆盖天数);
        $('upgradeTitle').textContent = `从 +0 到 +${u.目标级} · 哪些资源限制进度？`;
        $('upgradeInfo').textContent = `${u.场景} · ${n} 天　｜　逐级累计八件成本，五种资源同时积累，不把等待天数相加。`;
        $('upgradePanel').innerHTML = facts([
            ['整组覆盖天数',impossible?'无法覆盖':`${amount(u.整组覆盖天数)} 天`,impossible||Number(u.整组覆盖天数)>n?'issue':''],
            ['模拟达到日',arrived?day(u.模拟达到日):'期内未达到',arrived?'':'issue'],
            ['限制资源',show(binding.join('、')),impossible?'text issue':'text']
        ],'summary')+ledger('八件同步强化供给',rows,n)+
        `<p class="hint">${impossible?`<b>${show(binding.join('、'))}</b> 有累计需求，但每日供给为 0。只延长天数，仍无法凑齐整组。`:'限制资源取覆盖天数最长的所有项目。达到目标需要五种资源同时满足，不可互相折算。'}</p>
        <div class="strip"><b>目标档八件强化增量</b>${facts([['攻击',signed(u.强化增攻)],['防御',signed(u.强化增防)],['生命',signed(u.强化增生命)]])}</div>`;
    }
    function scales(task,minimum) {
        const max = Math.max(Number(task),Number(minimum));
        return [['任务级',task,'task'],['等效最低',minimum,'']].map(([label,v,cls]) => `<div class="scale ${cls}"><span>${label}</span><span class="track" aria-hidden="true"><i style="width:${max?100*Number(v)/max:0}%"></i></span><b>${amount(v)}</b></div>`).join('');
    }
    const target = (value,diff) => `<div class="target"><span class="value">${amount(value)}</span><span class="chip ${Number(diff)>0?'warn':''}">差额 ${signed(diff)}</span></div>`;
    function renderCombat(c) {
        $('combatTitle').textContent = `第 ${c.章} 章 · 对齐推荐面板的攻防表现`;
        $('combatInfo').textContent = `副本 ${c.首副本}　stage_id ${c.stage_id}　首房：${c.首房规则}　｜　任务开放级 ${c.任务开放级}　推荐键 ${c.推荐键}　·　只跟随章节，不随天数、场景或强化目标改变。`;
        const survival = !blank(c.生存秒);
        const attack = survival ? `<div class="target"><span class="value">—</span><span class="chip">生存 ${amount(c.生存秒)} 秒</span></div>` : target(c.等效最低轮伤,c.轮伤差额)+scales(c.任务级轮伤,c.等效最低轮伤);
        const proof = survival ? '生存房可等到计时结束或提前清场。保留两套面板的轮伤参照，不设必须击杀的 HP，轮数与反推轮伤留空。' :
            `<p><b>临界值 D = ${amount(c.等效最低轮伤)}</b>，需 ${amount(c.临界整轮)} 轮 ≤ 推荐 ${amount(c.推荐整轮)} 轮。</p>
            <p>只少 1 点，D − 1 = ${amount(Number(c.等效最低轮伤)-1)}，需 <strong class="issue">${amount(c.少一点整轮)} 轮</strong> ＞ 推荐 ${amount(c.推荐整轮)} 轮。</p>`;
        $('combatPanels').innerHTML = `<article class="panel"><h3>等效最低轮伤</h3>${attack}
            ${facts([['任务级轮伤',amount(c.任务级轮伤)],['推荐轮伤',amount(c.推荐轮伤)],['任务级整轮',amount(c.任务级整轮)],['推荐整轮',amount(c.推荐整轮)]])}
            <p class="note">每批试算 HP 除以同一轮伤 D，分别向上取整再求和。找总轮数不超过推荐整轮的最小整数 D。</p><div class="formula">${proof}</div></article>
            <article class="panel"><h3>等效最低生命</h3>${target(c.等效最低生命,c.生命差额)}${scales(c.任务级生命,c.等效最低生命)}
            ${facts([['任务级生命',amount(c.任务级生命)],['任务级峰值探针',amount(c.任务级峰值探针)],['任务级可承探针',`${amount(c.任务级可承探针)} 次`],['推荐可承探针',`${amount(c.推荐可承探针)} 次`]])}
            <p class="note">固定任务级防御，用任务级峰值探针反推承受推荐次数后仍能存活的最低生命。</p>
            <div class="formula"><p><b>${amount(c.推荐可承探针)} × ${amount(c.任务级峰值探针)} + 1 = ${amount(c.等效最低生命)}</b></p><p>最低生命要比累计伤害多 1 点；少这 1 点，受击后生命正好归零。</p></div></article>`;
    }
    function update() {
        const errors = [];
        for (const [input,name] of [[grade,'强化目标'],[days,'目标天数']]) {
            const valid = input.validity.valid && Number.isInteger(input.valueAsNumber);
            input.setAttribute('aria-invalid',String(!valid));
            if (!valid) errors.push(`${name}请输入 ${input.min} 至 ${input.max} 的整数。`);
        }
        const n = days.valueAsNumber;
        document.querySelectorAll('[data-days]').forEach(b => b.setAttribute('aria-pressed',String(Number(b.dataset.days)===n)));
        $('error').textContent = errors.join(' ');
        $('results').hidden = errors.length>0;
        if (errors.length) return;
        renderGate(gates.find(r => r.场景===scene.value && r.章===chapter.value),n);
        renderUpgrade(upgrades.find(r => r.场景===scene.value && Number(r.目标级)===grade.valueAsNumber),n);
        renderCombat(combat.find(r => r.章===chapter.value));
    }
    function reset() {
        chapter.value='26'; scene.value='挂机＋材料'; grade.value='201'; days.value='365';
        update();
    }
    chapter.onchange = scene.onchange = grade.oninput = grade.onchange = days.oninput = days.onchange = update;
    document.querySelectorAll('[data-days]').forEach(b => b.onclick = () => { days.value=b.dataset.days; update(); });
    $('reset').onclick = reset;
    reset();
})();
</script></body></html>
)HTML";

} // namespace

void thresholdReport(const fs::path& root) {
    const auto daily = simulation(root, false, {"days=365"});
    const auto gates = thresholdGates(root, daily, 365);
    const auto upgrades = thresholdUpgrades(root, daily, 365);
    const auto combat = thresholdCombat(root);
    std::cout << page;
    dataJson("gates-data", gates);
    dataJson("upgrades-data", upgrades);
    dataJson("combat-data", combat);
    std::cout << script;
}

} // namespace hy
