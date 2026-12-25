#include "feature.hpp"

#include <iostream>
#include <string>

namespace hy {
namespace {

// 同时满足 JSON 字符串和 HTML script 文本的转义要求，原键和行号不转数字。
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
<title>功能入口与打开路径 · 黑月数值分析</title>
<style>
:root{--ink:#13343b;--sub:#506970;--jade:#006c5c;--mint:#def4eb;--line:#d4e2df;--paper:#f2f6f5;--amber:#954514;--cream:#fff0db;--blue:#315d97;scroll-padding-top:14px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
h1,h2,h3,p,dl,dd{margin:0}h1,h2,h3{line-height:1.35}h1{font-size:clamp(29px,4vw,48px);letter-spacing:-.035em;margin-bottom:8px}h2{font-size:22px}h3{font-size:20px}
nav,.intro,main,footer{width:min(1150px,93%);margin:auto}.row,nav,footer,.brand,.meta,.pages,.tags{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}.row,nav,footer{justify-content:space-between}
header{background:white}nav{min-height:54px;font-size:14px;font-weight:650}.brand{gap:8px;font-size:16px;margin-right:auto}a{color:var(--jade);text-decoration:none}a:hover{text-decoration:underline}.brand{color:var(--ink)}
.hero{background:radial-gradient(ellipse at 83% 125%,#157663,transparent 60%),#102f38;color:white;overflow:hidden}.intro{position:relative;isolation:isolate;padding:clamp(26px,3vw,41px) 0 68px}.intro p{color:#d2e6e4;max-width:65%}.map{position:absolute;right:-2%;top:0;height:100%;z-index:-1}
.panel,article{background:white;border:1px solid var(--line);border-radius:14px;padding:clamp(16px,2vw,24px);min-width:0}#finder{position:relative;margin-top:-36px;padding-top:0;box-shadow:0 6px 22px #123c370a}
button,input,select{color:inherit;background:white;font:inherit;font-variant-numeric:inherit;border:1px solid #baccce;border-radius:8px;min-width:0;max-width:100%;padding:7px 12px}button,select,summary{cursor:pointer}button{font-weight:650;color:var(--jade)}button:enabled:hover,select:hover{border-color:var(--jade);background:var(--mint)}button:disabled{opacity:.42;cursor:default}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
#views{display:flex;gap:clamp(14px,3vw,36px);border-bottom:1px solid var(--line)}#views button{padding:15px 2px 12px;border:0;border-radius:0;border-bottom:3px solid transparent;color:var(--sub);font-size:16px}#views button[aria-pressed=true]{color:var(--jade);border-color:var(--jade)}#views button:hover{background:none;color:var(--jade)}#views span{margin-left:8px;border-radius:6px;background:var(--paper);font-size:13px;padding:2px 7px}#views [aria-pressed=true] span{background:var(--mint)}
#filters{display:grid;grid-template-columns:minmax(0,2fr) repeat(2,minmax(0,1fr)) auto;align-items:end;gap:14px;margin-top:15px}label,dt,small,.note,.meta,footer{font-size:13px;color:var(--sub)}label,dt{font-weight:600}input,select,#reset{height:44px;font-size:15px}input,select{display:block;width:100%;margin-top:4px;color:var(--ink);font-weight:500}input{padding-left:38px}#reset{padding-inline:22px}.search{position:relative}.search svg{position:absolute;bottom:12px;left:12px;pointer-events:none}
#scope:not(:empty){display:flex;align-items:center;flex-wrap:wrap;gap:8px 14px;padding-top:14px;color:var(--jade);font-weight:650;font-size:14px}#scope button,.minor,.pages button{padding:5px 11px;font-size:14px;border-color:#c1d7d3}.results{margin:26px 0 14px}.results h2{display:inline}.results .note{margin-left:12px}.pages{gap:8px;font-size:14px}.hint{margin-top:6px;color:var(--sub);font-size:14px}.warn{color:var(--amber)}#bottom{justify-content:center;margin:20px 0}
#list{display:grid;gap:14px}article{padding-block:19px}.tags{gap:8px 10px}.badge{border-radius:6px;background:var(--mint);color:var(--jade);font-size:13px;font-weight:650;line-height:1.55;padding:4px 9px}.auto{background:var(--cream);color:var(--amber)}.npc{background:#e9effc;color:var(--blue)}.evidence{color:var(--sub);font-size:13px}.evidence b{color:var(--ink)}code,.id{font:13px/1.65 'SFMono-Regular',Consolas,monospace}.id{color:var(--sub)}
.route,.facts{display:grid;gap:16px;margin:15px 0}.route{grid-template-columns:minmax(0,1fr) minmax(0,2.4fr) minmax(0,1fr);gap:32px;background:#f2f8f6;padding:13px 16px;border-radius:9px}.route>div{position:relative}.route>div+div:before{content:'→';position:absolute;left:-25px;top:19px;color:#47887d;font-weight:700}.route dt{color:var(--jade);margin-bottom:2px}.route dd{font-weight:650;white-space:pre-wrap}.route .steps{font-size:16px}.arrow{color:var(--jade);font-weight:700}.facts{grid-template-columns:repeat(4,minmax(0,1fr));gap:10px 18px}.facts dd{font-weight:600}.facts .wide{grid-column:span 2}
.detail{display:grid;grid-template-columns:auto minmax(0,1fr);gap:5px 14px;font-size:14px}.detail dt{line-height:1.8}.detail dd{white-space:pre-wrap}.detail .condition{font-weight:650;color:var(--ink)}.detail .boundary{color:var(--sub)}.meta{border-top:1px solid var(--line);margin-top:14px;padding-top:12px;gap:7px 16px}.meta .tags{margin-right:auto}.meta b{color:var(--ink)}.meta .minor{font-size:13px}.source{width:100%}summary{font-weight:650;color:var(--jade);width:fit-content;max-width:100%;padding:3px 0}code{display:block;color:var(--ink);white-space:pre-wrap;background:var(--paper);padding:10px 12px;border-radius:7px;margin:5px 0}code b{color:var(--amber)}
.chain{margin-top:12px;padding:10px 14px;border-left:3px solid var(--jade);background:#f2f8f6;font-weight:650}.chain small{margin-right:12px}.related{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:12px}.related button{font-size:13px;padding:5px 9px;text-align:left}.related .all{background:var(--jade);border-color:var(--jade);color:white}.related .all:hover{background:#124f48}.empty{text-align:center;padding-block:40px}.empty p{color:var(--sub);margin:8px auto 16px}
.evidence .warn{color:var(--amber);background:var(--cream);padding:3px 7px;border-radius:5px}code b{display:inline-block;max-width:100%}
#guide{margin-top:28px}#guide p{margin-top:10px;font-size:14px;color:var(--sub)}#guide b{color:var(--ink)}footer{padding:22px 0 32px}
@media(max-width:930px){.map{right:-11%;opacity:.5}#filters{gap:10px;grid-template-columns:1.6fr 1fr 1fr auto}#reset{padding-inline:12px}.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.route{grid-template-columns:minmax(0,1fr) minmax(0,2fr) minmax(0,1fr)}}
@media(max-width:720px){.map{opacity:.22;right:-20%}.intro p{max-width:none;font-size:14px}#filters{grid-template-columns:minmax(0,1fr) minmax(0,1fr) auto}.search{grid-column:1/-1}input,select{font-size:16px}select{padding-inline:6px}.route{grid-template-columns:1fr;gap:12px;padding:13px 14px}.route>div{padding-left:20px;min-width:0}.route>div:before,.route>div+div:before{position:absolute;content:'';left:0;top:6px;width:7px;height:7px;border:2px solid var(--jade);border-radius:50%;background:white}.route>div:last-child:before{background:var(--jade)}.route>div:not(:last-child):after{content:'';position:absolute;left:5px;top:17px;bottom:-18px;width:1px;background:#8ac0b4}.meta{gap:8px}.meta .tags{width:100%}.results{margin-top:20px}.results .note{margin-left:8px}article{padding:15px}}
@media(max-width:540px){.brand{font-size:14px}nav{font-size:13px;min-height:48px}.intro{padding-bottom:56px}#views{gap:4px;justify-content:space-between}#views button{font-size:14px;padding:12px 2px 9px}#views span{display:block;margin:3px auto 0;width:fit-content;padding:0 6px}#filters{gap:8px}#reset{padding-inline:10px}.panel,article{padding-inline:13px}h2{font-size:20px}h3{font-size:18px}.tags{gap:6px 8px}.detail{gap:6px 10px}.pages{gap:6px}.pages button,.meta .minor,.related button{min-height:36px}.route{margin:12px 0}.results .pages{width:100%;justify-content:space-between}.source summary{padding-block:6px}}
</style></head><body id="top">
<header><nav aria-label="报告目录"><a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a><a href="#finder">入口查询</a><a href="#guide">读数说明</a></nav></header>
<div class="hero"><div class="intro">
<svg class="map" viewBox="0 0 450 220" aria-hidden="true"><defs><pattern id="grid" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#b4dfd9" opacity=".25"/></pattern></defs>
<rect x="0" y="16" width="440" height="180" fill="url(#grid)"/><g stroke-linejoin="round" stroke-linecap="round" fill="none" stroke="#99e4cf" stroke-width="3">
<path d="M38 146h72l54-54h72l36-36h126"/><path d="M92 38h18l54 54m72 0 54 54h90" stroke="#80c8ea" opacity=".72"/><path d="M110 146h108l54-54h54l36-36" stroke="#ffcb88" stroke-dasharray="4 7"/>
<g fill="#114b49"><circle cx="38" cy="146" r="6"/><circle cx="110" cy="146" r="6"/><circle cx="164" cy="92" r="8"/><circle cx="236" cy="92" r="6"/><circle cx="272" cy="56" r="6"/><circle cx="380" cy="146" r="6" stroke="#80c8ea"/></g>
<circle cx="362" cy="56" r="15" stroke="#ffcb88" opacity=".42"/><circle cx="362" cy="56" r="8" fill="#ffcb88" stroke="#114b49"/></g></svg>
<h1>功能入口与打开路径</h1><p>从哪里点、找哪位 NPC，还是满足条件后自动弹出？按功能名或系统 ID 查找。</p></div></div>
<main><section class="panel" id="finder" aria-label="入口查询">
<noscript>请启用浏览器的 JavaScript 查看内嵌数据。</noscript>
<div id="views" role="group" aria-label="查询范围"><button data-view="paths">打开路径<span></span></button><button data-view="systems">系统路由<span></span></button><button data-view="links">配置引用<span></span></button></div>
<div id="scope"></div><div id="filters">
<label class="search">关键词（#数字 精确查系统 ID）<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true" stroke="currentColor" stroke-width="1.8" fill="none"><circle cx="8" cy="8" r="5.5"/><path d="m12 12 5.5 5.5"/></svg><input type="search" id="query" autocomplete="off" placeholder="功能、NPC、系统 ID、源码行号…"></label>
<label><span id="firstLabel"></span><select id="first"></select></label><label><span id="secondLabel"></span><select id="second"></select></label>
<button id="reset">重置</button></div></section>
<section aria-labelledby="title"><div class="results" id="results" tabindex="-1"><div class="row"><div role="status"><h2 id="title"></h2><span class="note" id="count"></span></div><div class="pages" id="pages"></div></div><p id="hint" class="hint"></p></div>
<div id="list"></div><div id="bottom" class="pages"></div></section>
<section class="panel" id="guide"><h2>读数说明</h2>
<p><b>打开路径。</b>先看入口类型和起点，再按操作路径找目标。自动弹窗要看触发条件，不代表有同名按钮。配置等级只列原值，不能代替任务、活动时间等条件。展开「源码位置」可核对文件和行号。</p>
<p><b>系统路由。</b>路由链说明系统如何分发到落点，不等于玩家的点击顺序。快捷目标以通过落点等级检查为前提，发起请求不等于界面已打开。没有关联路径，只表示这里没有记录，不能据此认定功能不可用。</p>
<p><b>配置引用。</b>来源表、原行键、字段和下标用于回查配置。引用系统 ID 不能证明界面存在按钮，也不能证明玩家已经点击。关联路径只按列出的路径编号查找。</p>
<p><b>查询范围。</b>切换页面保留关键词，多个词用空格分开，须同时命中同一条记录。点关联按钮可单独查看对应记录，再返回原结果。「—」表示未提供，不代表 0 或没有限制。</p>
</section></main><footer>离线单文件报告 · 数据与脚本均已内嵌<a href="#top">返回顶部 ↑</a></footer>
)HTML";

constexpr const char* script = R"HTML(<script>
(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    const esc = value => String(value ?? '').replace(/[&<>"']/g,ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
    const show = value => value?.trim() ? esc(value) : '—';
    const ids = value => (value || '').split('|').filter(Boolean);
    const steps = value => show(value).replace(/→/g,'<span class="arrow">→</span><wbr>');
    const byId = (rows,key) => new Map(rows.filter(r => r[key]).map(r => [r[key],r]));
    function dataset(name) {
        const {c,r} = JSON.parse($(name+'-data').textContent);
        return r.map(values => Object.fromEntries(c.map((key,i) => [key,values[i]])));
    }
    const paths = dataset('paths'), systems = dataset('systems'), links = dataset('links');
    const pathIndex = byId(paths,'路径ID'), systemIndex = byId(systems,'系统ID');
    const linkCounts = new Map();
    for (const row of links) linkCounts.set(row.系统ID,(linkCounts.get(row.系统ID) || 0)+1);
    const association = '关联路径';
    const views = {
        paths:{rows:paths,fields:['入口类型','证据级别'],title:'打开路径',render:pathCard,
            placeholder:'功能、NPC、系统 ID、源码行号…',hint:'看起点和操作路径，先核对条件。仅配置或未确认的记录不能当作已核实的入口。'},
        systems:{rows:systems,fields:['分发',association],title:'系统路由',render:systemCard,
            placeholder:'系统名、落点 ID、快捷目标、路径编号…',hint:'筛选「多条路径」对照同一系统的不同入口。「未匹配」指没有匹配到快捷分发，不等于没有其他入口。'},
        links:{rows:links,fields:['来源表',association],title:'配置引用',render:linkCard,
            placeholder:'来源表、原行键、字段、系统名…',hint:'这里只记录配置对系统的引用。关联路径属于该系统，不能证明这行配置触发过点击或打开了界面。'}
    };
    function field(row,key) {
        if (key!==association) return row[key];
        const n = ids(row.路径编号).length;
        return n===0 ? '无关联路径' : n===1 ? '单条路径' : '多条路径';
    }
    const query = $('query'), filters = [$('first'),$('second')];
    const buttons = $('views').querySelectorAll('button');
    for (const button of buttons) button.querySelector('span').textContent = views[button.dataset.view].rows.length;
    const pageSize = 12;
    let view = 'paths', page = 0, scope = null;
    const trail = [];

    // 只把数据放入已转义的文本或带引号的属性，关联查询始终按原键精确匹配。
    function jump(target,system,pathNumbers,label,style='minor') {
        return `<button class="${style}" data-target="${target}" data-system="${esc(system)}" data-paths="${esc(pathNumbers)}">${esc(label)}</button>`;
    }
    function routeButton(row) {
        return systemIndex.has(row.系统ID) ? jump('systems',row.系统ID,'','查看路由') : '';
    }
    function referenceButton(row) {
        const count = linkCounts.get(row.系统ID);
        return row.系统ID && count ? jump('links',row.系统ID,'',`配置引用 ${count}`) : '';
    }
    function source(label,value) {
        if (!value?.trim()) return `<span>${label}：—</span>`;
        const lines = value.split(/[;；\n]/).map(s => s.trim()).filter(Boolean);
        const content = lines.map(s => esc(s).replace(/\//g,'/<wbr>').replace(/(:\d+(?:-\d+)?)/g,'<b>$1</b>')).join('<br>');
        return `<details class="source"><summary>${label} · ${lines.length} 处</summary><code>${content}</code></details>`;
    }
    function identity(row) {
        return row.系统ID ? `<span>系统 <b>#${show(row.系统ID)} ${show(row.系统名)}</b></span><span>配置等级 <b>${show(row.配置等级)}</b></span>`
                            : '<span>未关联系统 ID</span>';
    }
    function pathCard(row) {
        const kind = row.入口类型;
        const tone = kind==='自动弹窗' ? 'auto' : kind==='NPC' ? 'npc' : '';
        const action = kind==='自动弹窗' ? '触发过程' : ['面板按钮','弹窗按钮','菜单'].includes(kind) ? '手动操作' : '操作路径';
        const uncertain = ['仅配置','未确认'].includes(row.证据级别);
        const system = systemIndex.get(row.系统ID);
        const related = ids(system?.路径编号);
        return `<article><div class="row"><div class="tags"><span class="badge ${tone}">${show(kind)}</span><h3>${show(row.功能)}</h3></div>
            <div class="tags"><span class="evidence">证据 · <b class="${uncertain?'warn':''}">${show(row.证据级别)}</b></span><span class="id">${show(row.路径ID)}</span></div></div>
            <dl class="route"><div><dt>${kind==='自动弹窗' ? '触发起点' : kind==='NPC' ? '起点 / NPC' : '起点'}</dt><dd>${show(row.起点)}</dd></div>
            <div><dt>${action}</dt><dd class="steps">${steps(row.操作路径)}</dd></div><div><dt>目标</dt><dd>${show(row.目标)}</dd></div></dl>
            <dl class="detail"><dt>条件</dt><dd class="condition">${show(row.条件)}</dd>
            ${row.边界 || uncertain ? `<dt>边界</dt><dd class="${uncertain?'warn':'boundary'}">${show(row.边界)}</dd>` : ''}</dl>
            <div class="meta"><div class="tags">${identity(row)}</div>
            ${related.length>1 ? jump('paths',row.系统ID,system.路径编号,`同系统全部 ${related.length} 条路径`) : ''}
            ${routeButton(row)}${referenceButton(row)}${source('源码位置',row.源码位置)}</div></article>`;
    }
    function relatedPaths(row) {
        const numbers = ids(row.路径编号);
        if (!numbers.length) return '<p class="hint">暂无关联路径</p>';
        const all = numbers.length>1 ? jump('paths',row.系统ID,row.路径编号,`查看全部 ${numbers.length} 条路径`,'all') : '';
        const items = numbers.map(id => {
            const path = pathIndex.get(id);
            if (!path) return `<span class="warn">${esc(id)} 未收录</span>`;
            return jump('paths',row.系统ID,id,`${id} · ${path.入口类型} · ${path.功能}`);
        });
        return `<div class="related"><small>关联路径</small>${all}${items.join('')}</div>`;
    }
    function systemCard(row) {
        const target = systemIndex.get(row.落点ID);
        const chain = (row.路由链 || '').split('>').map(show).join(' <span class="arrow">→</span> ');
        return `<article><div class="row"><div class="tags"><span class="id">#${show(row.系统ID)}</span><h3>${show(row.系统名)}</h3>
            <span class="badge ${row.分发==='未匹配'?'auto':''}">分发 · ${show(row.分发)}</span></div><small>路径数 ${show(row.路径数)}</small></div>
            <div class="chain"><small>路由链</small>${chain}</div>
            <dl class="facts"><div><dt>配置等级</dt><dd>${show(row.配置等级)}</dd></div><div><dt>落点 ID</dt><dd>${show(row.落点ID)} ${show(target?.系统名)}</dd></div>
            <div><dt>落点等级</dt><dd>${show(row.落点等级)}</dd></div><div><dt>子系统</dt><dd>${show(row.子系统)}</dd></div></dl>
            <dl class="detail"><dt>快捷目标</dt><dd>${steps(row.快捷目标)}</dd></dl>${relatedPaths(row)}
            <div class="meta">${target && row.系统ID!==row.落点ID ? jump('systems',row.落点ID,'','查看落点路由') : ''}
            ${referenceButton(row)}${source('路由证据',row.路由证据)}</div></article>`;
    }
    function linkCard(row) {
        return `<article><div class="row"><h3>${show(row.来源表)}</h3><span class="badge auto">配置引用 · 非点击证据</span></div>
            <dl class="facts"><div><dt>原行键</dt><dd>${show(row.原行键)}</dd></div><div><dt>字段</dt><dd>${show(row.字段)}</dd></div>
            <div><dt>下标</dt><dd>${show(row.下标)}</dd></div><div><dt>系统 ID</dt><dd>${show(row.系统ID)}</dd></div></dl>
            <div class="meta"><div class="tags">${identity(row)}</div>${routeButton(row)}</div>${relatedPaths(row)}</article>`;
    }

    function inScope(row) {
        if (!scope) return true;
        return scope.numbers.size ? scope.numbers.has(row.路径ID) : row.系统ID===scope.system;
    }
    function render() {
        const current = views[view];
        const terms = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
        const rows = current.rows.filter(row => {
            if (!inScope(row)) return false;
            if (filters.some((f,i) => f.value && field(row,current.fields[i])!==f.value)) return false;
            return terms.every(term => /^#\d+$/.test(term) ? row.系统ID===term.slice(1) :
                Object.values(row).some(value => value.toLowerCase().includes(term)));
        });
        const pages = Math.ceil(rows.length/pageSize);
        page = Math.max(0,Math.min(page,pages-1));
        const start = page*pageSize;
        $('title').textContent = current.title;
        $('count').textContent = `共 ${rows.length} 条`+(pages>1 ? ` · 显示 ${start+1}–${Math.min(start+pageSize,rows.length)}` : '');
        const pager = pages>1 ? `<button data-page="${page-1}" ${page===0?'disabled':''}>上一页</button><span>${page+1} / ${pages}</span>
            <button data-page="${page+1}" ${page+1===pages?'disabled':''}>下一页</button>` : '';
        $('pages').innerHTML = $('bottom').innerHTML = pager;
        if (rows.length) $('list').innerHTML = rows.slice(start,start+pageSize).map(current.render).join('');
        else $('list').innerHTML = current.rows.length ? '<div class="panel empty"><h3>没有符合条件的记录</h3><p>试试更短的关键词，或放宽筛选条件。</p><button data-clear>清除筛选</button></div>'
            : `<div class="panel empty"><h3>暂无${current.title}数据</h3><p>可切换到其他查询范围。</p></div>`;
    }
    function selectView(name,selection=null,text='',choices=[],index=0) {
        view = name;
        scope = selection;
        page = index;
        const current = views[view];
        for (const button of buttons) button.setAttribute('aria-pressed',String(button.dataset.view===view));
        query.value = text;
        query.placeholder = current.placeholder;
        filters.forEach((filter,i) => {
            const key = current.fields[i];
            $(filter.id+'Label').textContent = key;
            const values = new Set(current.rows.filter(inScope).map(row => field(row,key)).filter(Boolean));
            filter.replaceChildren(new Option('全部',''));
            for (const value of values) filter.add(new Option(value,value));
            filter.value = choices[i] || '';
        });
        $('scope').innerHTML = '';
        if (scope) {
            const system = systemIndex.get(scope.system);
            const caption = scope.numbers.size===1 ? '路径 '+[...scope.numbers][0] : `系统 #${scope.system} ${system?.系统名 || ''}`;
            $('scope').innerHTML = `<button data-back>← 返回原结果</button><span>${esc(caption)}</span>`;
        }
        $('hint').textContent = current.hint;
        $('hint').classList.toggle('warn',view==='links');
        render();
    }
    function reset() {
        trail.length = 0;
        selectView(view);
    }
    function update() { page = 0; render(); }
    query.oninput = update;
    for (const filter of filters) filter.onchange = update;
    $('reset').onclick = reset;
    $('views').onclick = e => {
        const button = e.target.closest('button');
        if (!button || button.dataset.view===view) return;
        trail.length = 0;
        selectView(button.dataset.view,null,query.value);
    };
    $('scope').onclick = e => {
        if (!e.target.closest('[data-back]')) return;
        const prev = trail.pop();
        selectView(prev.view,prev.scope,prev.text,prev.choices,prev.page);
        window.scrollTo(0,prev.y);
    };
    $('list').onclick = e => {
        if (e.target.closest('[data-clear]')) { selectView(view,scope); return; }
        const button = e.target.closest('[data-target]');
        if (!button) return;
        trail.push({view,scope,text:query.value,choices:filters.map(f => f.value),page,y:window.scrollY});
        const {target,system,paths} = button.dataset;
        selectView(target,{system,numbers:new Set(ids(paths))});
        $('finder').scrollIntoView();
        $('scope').querySelector('button').focus({preventScroll:true});
    };
    $('pages').onclick = $('bottom').onclick = e => {
        const button = e.target.closest('[data-page]');
        if (!button) return;
        page = Number(button.dataset.page);
        render();
        $('results').scrollIntoView();
        $('results').focus({preventScroll:true});
    };
    selectView(view);
})();
</script></body></html>
)HTML";

} // namespace

void featureReport(const FeatureData& data) {
    std::cout << page;
    dataJson("paths-data", data.paths);
    dataJson("systems-data", data.systems);
    dataJson("links-data", data.links);
    std::cout << script;
}

} // namespace hy
