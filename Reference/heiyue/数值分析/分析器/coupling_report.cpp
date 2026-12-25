#include "coupling.hpp"

#include <iostream>

namespace hy {
namespace {

// 保留原键和空值，避免数据中的标签提前闭合 script。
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
<title>联合目标与成长节奏 · 黑月数值分析</title>
<style>
:root{--ink:#14343d;--muted:#506972;--paper:#f2f6f5;--line:#d5e2df;--jade:#006e60;--mint:#e0f4ed;--gold:#9c4311;--sand:#fff0de;--blue:#315fa1;scroll-padding-top:74px}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
nav,.intro,main,footer{width:min(1180px,93%);margin:auto}header{position:sticky;top:0;z-index:3;background:white;border-bottom:1px solid var(--line)}nav,.brand,.row,footer,.legend,.materials{display:flex;align-items:center;gap:12px}
nav{min-height:56px;gap:clamp(12px,2.5vw,32px);font-size:14px;font-weight:650;white-space:nowrap}.brand{margin-right:auto;gap:8px;font-size:16px}a{color:inherit;text-decoration:none}a:hover,footer a{color:var(--jade)}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(29px,4.1vw,50px);letter-spacing:-.035em;margin:6px 0 10px}h2{font-size:clamp(21px,2.45vw,28px);letter-spacing:-.02em}h3{font-size:18px}
.hero{background:radial-gradient(ellipse at 85% 125%,#157663,transparent 59%),#102f38;color:white;overflow:hidden}.intro{position:relative;isolation:isolate;padding:clamp(24px,3.5vw,44px) 0 58px}.intro p{color:#d2e6e4}.paths{position:absolute;right:-2%;top:0;height:100%;z-index:-1}
.label{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--jade);margin-bottom:4px}.hero .label{color:#9feaca}.row,footer{justify-content:space-between;flex-wrap:wrap}.note,small,dt,footer,label,.legend{color:var(--muted);font-size:13px}.note{margin:7px 0 14px;font-size:14px}
section{margin-block:30px}.pair,.facts,.key,#controls{display:grid;gap:14px}.pair{grid-template-columns:repeat(2,minmax(0,1fr))}.panel{min-width:0;background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(15px,2vw,24px)}#controls{position:relative;margin:-30px 0 0;box-shadow:0 7px 22px #123c370a;padding-block:18px;grid-template-columns:repeat(3,minmax(0,1fr)) auto;align-items:end}label{font-weight:650}label small{font-weight:400}
button,select,input{color:var(--ink);background:white;font:inherit;font-weight:650;font-variant-numeric:inherit;border:1px solid #baccce;border-radius:8px;min-width:0;max-width:100%;padding:8px 10px}button,select{cursor:pointer}input,select{display:block;font-size:16px;width:100%;height:44px;margin-top:4px}button:hover,select:hover,input:hover{border-color:var(--jade)}button:hover{background:var(--mint)}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}#reset{color:var(--jade);height:44px;padding-inline:22px}.link{color:var(--jade);font-size:13px;padding:6px 11px;border:1px solid #c5d8d4;border-radius:7px;font-weight:650}.link:hover{background:var(--mint)}[aria-invalid=true]{border-color:var(--gold);background:var(--sand)}#error:not(:empty){grid-column:1/-1;color:var(--gold);font-weight:650}
.chip{display:inline-block;font-weight:650;color:var(--jade);background:var(--mint);font-size:13px;border-radius:6px;padding:4px 9px}.warn{color:var(--gold);background:var(--sand)}.headline{display:flex;align-items:baseline;gap:9px;margin:6px 0}.headline b{font-size:clamp(32px,3.2vw,41px);font-weight:700;line-height:1.4;color:var(--jade)}.headline span{color:var(--muted);font-size:16px}.stack{height:15px;display:flex;border-radius:4px;overflow:hidden;margin:9px 0 16px}.stack i,.key dt:before{background:var(--tone)}.key{grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.key dt:before{content:'';display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}.key dd{font-size:22px;font-weight:700}.facts{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:14px 0}.facts dd{font-size:16px;font-weight:650}.facts.big dd{font-size:clamp(17px,1.7vw,21px)}.sub{font-size:14px;color:var(--muted);margin-top:8px}.strip{border-top:1px solid var(--line);margin-top:14px;padding-top:12px}.hint{border-left:3px solid var(--jade);background:var(--mint);padding:10px 14px;margin-top:14px;font-size:14px}.issue{color:var(--gold)}.ok{color:var(--jade)}
.legend{flex-wrap:wrap;gap:6px 14px;margin:10px 0 14px}.legend span{display:inline-flex;gap:5px;align-items:center}.legend i{width:14px;height:14px;display:inline-block;border-radius:3px}.met{--fill:var(--mint);color:var(--jade)}.late{--fill:var(--sand);color:var(--gold)}.missing{--fill:#edf1f2;color:var(--muted)}.legend i,.matrix button{background:var(--fill)}
.materials{gap:8px;flex-wrap:wrap;margin:10px 0}.materials label{flex:1;min-width:110px}.materials select{height:39px;padding-block:5px}.matrix{display:grid;grid-template-columns:minmax(46px,.65fr) repeat(var(--cols),minmax(0,1fr));gap:7px;align-items:stretch;margin:12px 0}.matrix>span{align-self:center;text-align:center;font-size:13px;color:var(--muted);font-weight:650}.matrix .corner{font-size:12px;line-height:1.3}.matrix button{border:1px solid transparent;border-radius:8px;padding:8px 1px;line-height:1.35;min-height:60px;transition:border-color .14s}.matrix button:hover{border-color:currentColor}.matrix button strong,.matrix button small{display:block}.matrix button strong{font-size:17px}.matrix button small{font-weight:500;color:inherit;margin-top:3px}.matrix button[aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--ink);border-color:var(--ink)}.matrix .missing strong{font-size:14px}
.selected{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;margin-top:15px;font-size:14px}.selected b{color:var(--jade)}.gridPanel{display:flex;flex-direction:column}.gridPanel .selected{margin-top:auto;padding-top:8px}.gridPanel .note{margin-bottom:4px}.equation{padding:11px 14px;background:var(--paper);font-size:14px;border-radius:8px}.equation b{font-size:17px}.equation small{display:block;margin-top:5px}.detail .facts{grid-template-columns:repeat(2,minmax(0,1fr))}.detail h3{margin-bottom:8px}.detail h3.strip{font-size:16px}.costs{margin-block:12px}.costs div{display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding:6px 0;border-bottom:1px solid var(--line)}.costs dd{font-weight:650}.costs dt{font-size:14px}#method p{margin-top:10px}footer{padding-bottom:28px}
@media(max-width:1000px){.paths{right:-12%;opacity:.65}.key{grid-template-columns:repeat(2,minmax(0,1fr))}.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.matrix{gap:4px}.matrix button strong{font-size:15px}.matrix .missing strong{font-size:13px}.matrix button small{font-size:12px}.pair{gap:10px}.panel{padding:15px}}
@media(max-width:820px){.pair{grid-template-columns:minmax(0,1fr)}.paths{right:-22%;opacity:.34}section{margin-block:24px}.row{gap:8px}#controls{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.key{grid-template-columns:repeat(4,minmax(0,1fr))}.facts{grid-template-columns:repeat(3,minmax(0,1fr))}.matrix{gap:7px}.matrix button strong{font-size:17px}.matrix button small{font-size:13px}}
@media(max-width:540px){nav{min-height:48px;gap:10px;font-size:12px}.brand{font-size:13px}.brand svg{display:none}.intro p{font-size:14px}.label{font-size:12px}.panel{padding:14px}select,input{padding-inline:5px}label small{display:block}.paths{opacity:.18}.key,.facts{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.matrix{gap:4px;grid-template-columns:42px repeat(var(--cols),minmax(0,1fr))}.matrix button strong{font-size:15px}.matrix .missing strong{font-size:12px}.matrix button small{font-size:12px}.matrix>span{font-size:12px}.legend{gap:6px 10px}.link{padding:5px 8px}.detail .facts dd{font-size:15px}}
@media(max-width:390px){nav{gap:6px}.brand{font-size:12px}.panel{padding:12px}.matrix{gap:3px;grid-template-columns:36px repeat(var(--cols),minmax(0,1fr))}.matrix button strong{font-size:14px}.matrix button{min-height:54px;padding:6px 0}.matrix .missing strong,.matrix button small{font-size:11px}.matrix .corner{font-size:11px}.legend{font-size:12px}.equation{padding:9px}.facts.big dd{font-size:16px}#controls{gap:8px}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#joint">目标</a><a href="#grids">组合</a><a href="#details">明细</a><a href="#method">口径</a></nav></header>
<div class="hero"><div class="intro">
<svg class="paths" viewBox="0 0 440 220" aria-hidden="true"><g fill="none" stroke="#a7ead8"><path d="M0 136H425M0 104H425M0 72H425M0 168H425M0 40H425" opacity=".22" stroke-dasharray="2 5"/>
<path d="M8 200 116 104H220L310 40H425" stroke-width="3" opacity=".85"/><path d="M8 179H112L170 136H260L365 40H425" stroke="#f6c590" stroke-width="3" opacity=".9"/>
<g fill="#155451" stroke-width="3"><circle cx="116" cy="104" r="6"/><circle cx="220" cy="104" r="6"/><circle cx="310" cy="40" r="6"/><g stroke="#f6c590"><circle cx="170" cy="136" r="6"/><circle cx="260" cy="136" r="6"/><circle cx="365" cy="40" r="8"/></g></g></g></svg>
<div class="label">25　/　可复用模型</div><h1>联合目标与成长节奏</h1><p>给主线和强化设一道共同期限，看哪一步更晚，哪些供给组合能按时完成。</p></div></div>
<main><noscript>请启用浏览器的 JavaScript 查看内嵌数据。</noscript>
<section id="controls" class="panel" aria-label="设定联合目标">
<label>主线章节 <small>首关首通</small><select id="chapter"></select></label>
<label>八件强化 <small>+1 至 +380</small><input type="number" id="grade" min="1" max="380" step="1" required value="201" inputmode="numeric" aria-describedby="error"></label>
<label>期限天数 <small>1 至 365</small><input type="number" id="days" min="1" max="365" step="1" required value="365" inputmode="numeric" aria-describedby="error"></label>
<button id="reset">重置目标与组合</button><p id="error" role="alert" hidden></p></section>
<div id="results" hidden>
<section id="joint"><div class="row"><div><div class="label">01　/　联合目标</div><h2 id="target"></h2></div><a class="link" href="#grids">选择供给组合 ↓</a></div>
<p class="note">以 VIP0「挂机＋材料」为基准，独立观察 365 天。期限只改变达标判断，不会缩短模拟期。两项目标并行，取较晚的一天，不把天数相加。</p>
<div class="pair"><article class="panel" id="counts"></article><article class="panel" id="current" aria-live="polite"></article></div></section>
<section id="grids"><div class="row"><div><div class="label">02　/　选择供给</div><h2>各选一格，配成一组</h2></div><a class="link" href="#controls">修改目标 ↑</a></div>
<p class="note">上排数字是第几日达成，下排为交互天数。交互为正表示比两项各自变化相加更晚，为负表示更早。深色边框标出当前选择。</p>
<div class="legend"><span><i class="met"></i>期限内</span><span><i class="late"></i>超过期限</span><span><i class="missing"></i>未首通或无法覆盖</span><span>— 无可比值</span></div>
<div class="pair"><article class="panel gridPanel"><div class="row"><h3>主线 · 组合首通日</h3><span class="chip" id="growthCount"></span></div>
<p class="note">行：每日固定经验　列：每日毛体力</p><div id="growthGrid" class="matrix" role="group" aria-label="经验与体力组合"></div><div class="selected" id="growthPick"></div></article>
<article class="panel gridPanel"><div class="row"><h3>强化 · 组合覆盖日</h3><span class="chip" id="upgradeCount"></span></div>
<div class="materials"><label>每日突破装置<select id="devices"></select></label><label>每日强化突破石<select id="stones"></select></label></div>
<p class="note">行：每日金币　列：攻击与防御因子各自的比例</p><div id="upgradesGrid" class="matrix" role="group" aria-label="金币与双因子组合"></div><div class="selected" id="upgradePick"></div></article></div>
<div class="hint row"><span id="pairStatus" role="status"></span><a class="link" href="#joint">查看联合结果 ↑</a></div></section>
<section id="details"><div class="row"><div><div class="label">03　/　所选组合明细</div><h2>单独改变与同时改变，差几天？</h2></div><a class="link" href="#grids">换组合 ↑</a></div>
<p class="note">组合日差 = 组合日 − 基准日。交互天数 = 组合日 − 仅改第一项的日期 − 仅改第二项的日期 + 基准日。缺少所需日期时不计算。</p>
<div class="pair detail"><article id="growthDetail" class="panel"></article><article id="upgradeDetail" class="panel"></article></div></section>
</div>
<section id="method" class="panel"><div class="label">04　/　读数说明</div><h2>同一天起步，分别计算</h2>
<p><b>组合数不是概率。</b>主线有 4 档经验、4 档体力；强化有 3 档金币、3 档双因子及 4 种装置和石头搭配。16 × 36 共 576 组。更换材料只切换当前强化表和所选组合，不改变全部组合的统计范围。</p>
<p><b>先定基准。</b>主线基准为经验与体力各 100%。强化的金币和双因子各按 100% 作对照，始终沿用所选装置和石头的每日数量。双因子同档调整攻击与防御因子，不把两者相加。交互值反映联合变化与两个单项变化相加之间的差，不是额外等待时间。</p>
<p><b>主线只看入场。</b>满足条件即假设首通，不做战斗判定。经验与体力下界是必要条件，取较晚者，不能当作保证首通的日期。累计弃置体力、累计通关和期末等级均截至第 365 日。未首通只表示观察期内没有记录。</p>
<p><b>强化只看累计供给。</b>从 +0 到目标级逐级累计八件成本，五种资源同时积累，最慢一项决定覆盖日，可能并列。需求为 0 时覆盖日记 0；有需求而每日供给为 0 时无法覆盖。覆盖日不截到 365，期末属性增量则取第 365 日的强化档位，不是所选目标档的属性。</p>
<p><b>两条进度互不解锁。</b>只有两项目标都在 365 天内达成时，才列双目标达到日、强化相对主线的天数差和期限余量。天数差为强化减主线，正数表示强化较晚；余量为期限减双目标达到日，负数表示逾期。不把强化属性加到主线面板，不推算玩家实际通关日期。</p>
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
    const growth = dataset('growth'), upgrades = dataset('upgrades'), joint = dataset('joint');
    const esc = v => String(v).replace(/[&<>"']/g,c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const blank = v => v == null || String(v).trim()==='';
    const show = v => blank(v)?'—':esc(v);
    const amount = v => show(v).replace(/^(-?\d+)(\.\d+)?$/,(_,n,f) => n.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f || ''));
    const signed = v => (!blank(v) && Number(v)>0 ? '+' : '') + amount(v);
    const span = v => blank(v)?'—':signed(v)+' 天';
    const day = v => blank(v)?'—':Number(v)===0?'0 天（无需求）':`第 ${amount(v)} 日`;
    const clear = v => blank(v)?'期内未首通':day(v);
    const cover = v => blank(v)?'无法覆盖':day(v);
    const limits = v => show(v).replace(/\|/g,'、');
    const facts = (pairs,cls='facts') => `<dl class="${cls}">${pairs.map(([k,v,style='']) => `<div><dt>${k}</dt><dd class="${style}">${v}</dd></div>`).join('')}</dl>`;
    const choices = (rows,key) => [...new Set(rows.map(r => r[key]))].sort((a,b) => Number(a)-Number(b));
    const chapter = $('chapter'), grade = $('grade'), days = $('days'), devices = $('devices'), stones = $('stones');
    for (const n of choices(growth,'章')) chapter.add(new Option(`第 ${n} 章`,n));
    for (const n of choices(upgrades,'每日突破装置')) devices.add(new Option(`${n} 个`,n));
    for (const n of choices(upgrades,'每日强化突破石')) stones.add(new Option(`${n} 个`,n));
    const statuses = ['均达标','仅主线达标','仅强化达标','均未达标'];
    const colors = ['#007564','#4876ad','#c77829','#899ba1'];
    const reached = (value,n) => !blank(value) && Number(value)<=n;
    const state = {};
    const mainMatch = r => r.经验百分数===state.xp && r.体力百分数===state.stamina;
    const materialMatch = r => r.每日突破装置===devices.value && r.每日强化突破石===stones.value;
    const gearMatch = r => materialMatch(r) && r.金币百分数===state.gold && r.双因子百分数===state.factors;
    function combine(g,u,n) {
        const a = g.组合首通日, b = u.组合覆盖日;
        const known = reached(a,365) && reached(b,365);
        const end = known ? Math.max(Number(a),Number(b)) : '';
        return {经验百分数:g.经验百分数,体力百分数:g.体力百分数,金币百分数:u.金币百分数,双因子百分数:u.双因子百分数,
            每日突破装置:u.每日突破装置,每日强化突破石:u.每日强化突破石,主线首通日:a,强化覆盖日:b,双目标达到日:end,
            强化晚于主线天数:known?Number(b)-Number(a):'',期限余量:known?n-end:'',
            期限状态:statuses[(reached(a,n)?0:2)+(reached(b,n)?0:1)],下界限制:g.下界限制,限制资源:u.限制资源};
    }
    function renderCounts(rows,gs,us,n) {
        const counts = statuses.map(status => rows.filter(r => r.期限状态===status).length);
        const main = gs.filter(g => reached(g.组合首通日,n)).length;
        const gear = us.filter(u => reached(u.组合覆盖日,n)).length;
        $('counts').innerHTML = `<h3>按时达成两项目标</h3><div class="headline"><b>${counts[0]}</b><span>/ ${rows.length} 组</span></div>
            <div class="stack" aria-hidden="true">${counts.map((v,i) => `<i style="--tone:${colors[i]};width:${100*v/rows.length}%"></i>`).join('')}</div>
            <dl class="key">${statuses.map((name,i) => `<div style="--tone:${colors[i]}"><dt>${name}</dt><dd>${counts[i]}</dd></div>`).join('')}</dl>
            <p class="sub strip">主线 ${main} / ${gs.length} 组达标，强化 ${gear} / ${us.length} 组达标。独立配对得到 ${main} × ${gear} = ${counts[0]} 组，含所有材料搭配，不是达标概率。</p>`;
    }
    function renderCurrent(r) {
        const main = clear(r.主线首通日), gear = cover(r.强化覆盖日);
        const gap = r.强化晚于主线天数;
        const slower = blank(gap)?'两项未在观察期内全部达成':Number(gap)>0?'强化较晚':Number(gap)<0?'主线较晚':'同日达成';
        const label = `<span class="chip ${r.期限状态===statuses[0]?'':'warn'}">${show(r.期限状态)}</span>`;
        $('current').innerHTML = `<div class="row"><h3>当前组合</h3>${label}</div>
            <p class="sub">经验 ${show(r.经验百分数)}% · 体力 ${show(r.体力百分数)}% · 金币 ${show(r.金币百分数)}% · 双因子 ${show(r.双因子百分数)}%<br>每天 ${show(r.每日突破装置)} 个突破装置、${show(r.每日强化突破石)} 个强化突破石</p>
            ${facts([['主线首通日',main],['强化覆盖日',gear],['双目标达到日',day(r.双目标达到日)],['强化 − 主线',span(gap)],['期限余量',span(r.期限余量),blank(r.期限余量)?'':Number(r.期限余量)<0?'issue':'ok'],['进度对照',slower]],'facts big')}
            <p class="sub strip">主线下界限制：<b>${limits(r.下界限制)}</b>　强化限制：<b>${limits(r.限制资源)}</b></p>`;
        $('pairStatus').innerHTML = `${label}　主线 ${main} · 强化 ${gear} · 期限余量 ${span(r.期限余量)}`;
    }
    function matrix(rows,main,n) {
        const id = main?'growthGrid':'upgradesGrid', grid = $(id);
        const [x,y,field,first,second] = main?['经验百分数','体力百分数','组合首通日','经验','体力']:['金币百分数','双因子百分数','组合覆盖日','金币','双因子'];
        const cols = choices(rows,y), lines = choices(rows,x);
        grid.style.setProperty('--cols',cols.length);
        let html = `<span class="corner">${first}↓<br>${second}→</span>`+cols.map(v => `<span>${show(v)}%</span>`).join('');
        for (const a of lines) {
            html += `<span>${show(a)}%</span>`;
            for (const b of cols) {
                const r = rows.find(row => row[x]===a && row[y]===b), v = r[field];
                const status = blank(v)?'missing':reached(v,n)?'met':'late';
                const value = blank(v)?(main?'未首通':'无供给'):amount(v);
                const text = `${first} ${a}%，${second} ${b}%，${main?clear(v):cover(v)}，交互 ${span(r.交互天数)}`;
                html += `<button data-a="${esc(a)}" data-b="${esc(b)}" aria-label="${esc(text)}" class="${status}" aria-pressed="${main?mainMatch(r):gearMatch(r)}"><strong>${value}</strong><small>${signed(r.交互天数)}</small></button>`;
            }
        }
        grid.innerHTML = html;
        const count = rows.filter(r => reached(r[field],n)).length;
        $(main?'growthCount':'upgradeCount').textContent = `期限内 ${count} / ${rows.length} 组`;
    }
    function interaction(r,main) {
        const [base,a,b,end,diff] = main ? [r.基准首通日,r.仅改经验日,r.仅改体力日,r.组合首通日,r.首通日差] : [r.同材料基准日,r.仅改金币日,r.仅改双因子日,r.组合覆盖日,r.覆盖日差];
        const date = main?clear:cover;
        const delta = r.交互天数;
        const note = blank(delta)?'所需日期不完整，不计算交互。':`${amount(end)} − ${amount(a)} − ${amount(b)} + ${amount(base)} = ${signed(delta)} 天`;
        return facts([[main?'基准首通日':'同材料基准日',date(base)],[main?'仅改经验':'仅改金币',date(a)],[main?'仅改体力':'仅改双因子',date(b)],[main?'组合首通日':'组合覆盖日',date(end)]])+
            `<div class="equation"><div class="row"><span>组合日差 <b>${span(diff)}</b></span><span>交互 <b class="${blank(delta)?'':Number(delta)>0?'issue':Number(delta)<0?'ok':''}">${span(delta)}</b></span></div><small>${note}</small></div>`;
    }
    function renderDetails(g,u) {
        $('growthPick').innerHTML = `<b>经验 ${show(g.经验百分数)}% · 体力 ${show(g.体力百分数)}%</b><span>下界限制：${limits(g.下界限制)}</span>`;
        $('upgradePick').innerHTML = `<b>金币 ${show(u.金币百分数)}% · 双因子 ${show(u.双因子百分数)}%</b><span>限制：${limits(u.限制资源)}</span>`;
        $('growthDetail').innerHTML = `<h3>第 ${show(g.章)} 章 · 首副本 ${show(g.首副本)}</h3><p class="sub">首关序号 ${show(g.首关序号)}　每天 ${amount(g.每日经验)} 经验、${amount(g.每日体力)} 体力</p>
            ${interaction(g,true)}<h3 class="strip">最早日 · 限制在${limits(g.下界限制)}</h3>
            ${facts([['经验最早日',day(g.经验最早日)],['体力最早日',day(g.体力最早日)],['合并最早日',day(g.合并最早日)],['首通晚于下界',blank(g.晚于下界天数)?'—':amount(g.晚于下界天数)+' 天']])}
            <h3 class="strip">第 365 日末 · 主线</h3>${facts([['等级',amount(g.期末等级)],['累计通关',amount(g.累计通关)+' 关'],['累计弃置体力',amount(g.累计弃置体力)]])}`;
        const resources = [['金币',u.每日金币,u.金币覆盖日],['攻击因子',u.每日攻击因子,u.攻击因子覆盖日],['防御因子',u.每日防御因子,u.防御因子覆盖日],['突破装置',u.每日突破装置,u.装置覆盖日],['强化突破石',u.每日强化突破石,u.石头覆盖日]];
        $('upgradeDetail').innerHTML = `<h3>八件同步 · 目标 +${show(u.目标级)}</h3><p class="sub">同材料基准：每天 ${show(u.每日突破装置)} 个装置、${show(u.每日强化突破石)} 个强化突破石</p>
            ${interaction(u,false)}<h3 class="strip">资源覆盖日 · 限制在${limits(u.限制资源)}</h3>
            ${facts(resources.map(([name,rate,date]) => [`${name} · 每日 ${amount(rate)}`,cover(date),blank(date)?'issue':'']),'costs')}
            <h3 class="strip">第 365 日末 · 强化 +${show(u.期末强化)}</h3>${facts([['增攻',amount(u.期末增攻)],['增防',amount(u.期末增防)],['增生命',amount(u.期末增生命)]])}`;
    }
    function update() {
        const errors = [];
        for (const [input,name] of [[grade,'强化目标'],[days,'期限天数']]) {
            const valid = input.validity.valid && Number.isInteger(input.valueAsNumber);
            input.setAttribute('aria-invalid',String(!valid));
            if (!valid) errors.push(`${name}请输入 ${input.min} 至 ${input.max} 的整数。`);
        }
        $('error').hidden = !errors.length;
        $('error').textContent = errors.join(' ');
        $('results').hidden = errors.length>0;
        if (errors.length) return;
        const n = days.valueAsNumber, level = grade.valueAsNumber;
        const gs = growth.filter(r => r.章===chapter.value), us = upgrades.filter(r => Number(r.目标级)===level);
        // 默认目标直接展示 C++ 联合表；其他目标只重新配对已有的两条轨迹。
        const original = joint[0];
        const rows = chapter.value===original.章 && level===Number(original.目标级) && n===Number(original.期限天数) ? joint : gs.flatMap(g => us.map(u => combine(g,u,n)));
        $('target').textContent = `${n} 天内 · 首通第 ${chapter.value} 章首关与强化 +${level}`;
        renderCounts(rows,gs,us,n);
        renderCurrent(rows.find(r => mainMatch(r) && gearMatch(r)));
        matrix(gs,true,n);
        matrix(us.filter(materialMatch),false,n);
        renderDetails(gs.find(mainMatch),us.find(gearMatch));
    }
    for (const id of ['growthGrid','upgradesGrid']) {
        $(id).onclick = e => {
            const b = e.target.closest('button');
            if (!b) return;
            const {a,b:second} = b.dataset;
            if (id==='growthGrid') {state.xp=a; state.stamina=second;}
            else {state.gold=a; state.factors=second;}
            update();
            $(id).querySelector('[aria-pressed=true]').focus({preventScroll:true});
        };
    }
    function reset() {
        chapter.value='37'; grade.value='201'; days.value='365'; devices.value='8'; stones.value='0';
        state.xp=state.stamina=state.gold=state.factors='100';
        update();
    }
    for (const input of [chapter,grade,days,devices,stones]) input.onchange = update;
    grade.oninput = days.oninput = update;
    $('reset').onclick = reset;
    reset();
})();
</script></body></html>
)HTML";

} // namespace

void couplingReport(const fs::path& root) {
    const auto growth = couplingGrowth(root);
    const auto upgrades = couplingUpgrades(root);
    const auto joint = couplingJoint(growth, upgrades, 37, 201, 365);
    std::cout << page;
    dataJson("growth-data", growth);
    dataJson("upgrades-data", upgrades);
    dataJson("joint-data", joint);
    std::cout << script;
}

} // namespace hy
