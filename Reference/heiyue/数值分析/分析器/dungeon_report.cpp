#include "dungeon.hpp"

#include <iomanip>
#include <iostream>
#include <sstream>

namespace hy {
namespace {

std::string jsonString(const std::string& value) {
    std::ostringstream out;
    out << '"';
    for (unsigned char c : value) {
        switch (c) {
        case '"': out << "\\\""; break;
        case '\\': out << "\\\\"; break;
        case '\b': out << "\\b"; break;
        case '\f': out << "\\f"; break;
        case '\n': out << "\\n"; break;
        case '\r': out << "\\r"; break;
        case '\t': out << "\\t"; break;
        case '<': out << "\\u003c"; break;
        case '>': out << "\\u003e"; break;
        case '&': out << "\\u0026"; break;
        default:
            if (c < 0x20) out << "\\u" << std::hex << std::setw(4) << std::setfill('0') << static_cast<int>(c) << std::dec;
            else out << static_cast<char>(c);
        }
    }
    out << '"';
    return out.str();
}

void dataJson(const Dataset& data) {
    std::cout << "{\"c\":[";
    for (size_t i = 0; i < data.columns.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << jsonString(data.columns[i]);
    }
    std::cout << "],\"r\":[";
    for (size_t i = 0; i < data.rows.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << '[';
        for (size_t j = 0; j < data.columns.size(); ++j) {
            if (j) std::cout << ',';
            const auto it = data.rows[i].find(data.columns[j]);
            std::cout << jsonString(it == data.rows[i].end() ? std::string{} : it->second);
        }
        std::cout << ']';
    }
    std::cout << "]}";
}

constexpr const char* page = R"HTML(<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>副本承伤与输出预算 · 黑月数值分析</title><style>
:root{--ink:#122f37;--muted:#526a71;--paper:#f5f8f7;--line:#d8e2e2;--green:#007767;--blue:#335caf;--tint:#edf7f4;scroll-padding-top:74px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.65 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
a{color:inherit;text-decoration:none}a:hover,summary:hover{color:var(--green)}button,input,select{font:inherit;color:inherit;min-width:0;max-width:100%;border:1px solid var(--line);border-radius:8px;background:white;padding:8px 10px}
button,summary{cursor:pointer;font-weight:650}button:hover{border-color:var(--green)}:focus-visible{outline:3px solid var(--blue);outline-offset:-2px}
header{position:sticky;top:0;z-index:5;background:white;border-bottom:1px solid var(--line)}nav,main,footer{width:min(1300px,94%);margin:auto}
nav{min-height:56px;display:flex;align-items:center;gap:clamp(10px,2.2vw,30px);font-size:14px;font-weight:650;white-space:nowrap}nav .brand{display:flex;align-items:center;gap:8px;margin-right:auto;font-size:16px}
.intro{padding:28px 0 20px;display:flex;justify-content:space-between;align-items:end;gap:16px;flex-wrap:wrap}.eyebrow,.kicker{font-size:13px;letter-spacing:.08em;color:var(--green);font-weight:700}
h1,h2,h3,p,dl,dd{margin:0}h1{font-size:clamp(28px,4vw,48px);line-height:1.25;letter-spacing:-.03em;margin:6px 0}.intro p,.sub,.muted,footer{color:var(--muted)}
.defaults{display:flex;gap:6px;flex-wrap:wrap}.defaults span{padding:6px 9px;background:#dfefeb;border-radius:6px;font-size:13px;font-weight:650}
.layout{display:grid;grid-template-columns:clamp(260px,25vw,310px) minmax(0,1fr);gap:18px;align-items:start}
.rail,.panel{background:white;border:1px solid var(--line);border-radius:14px;min-width:0}.rail{position:sticky;top:72px;max-height:calc(100vh - 88px);display:flex;flex-direction:column;padding:16px}
.rail h2{font-size:17px}.rail label,.count{font-size:13px;color:var(--muted);margin:8px 0 4px}.rail input,.rail select{width:100%;flex:none}.count{margin-bottom:8px}
.entries{overflow-y:auto;min-height:0;display:grid;grid-template-columns:minmax(0,1fr);gap:4px;align-content:start;overscroll-behavior:contain}
.entry{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:2px 6px;text-align:left;border:1px solid transparent;padding:9px;overflow-wrap:anywhere}
.entry:hover{background:var(--paper)}.entry.active{background:var(--tint);border-color:#a8d8cd;box-shadow:inset 3px 0 var(--green)}.entry strong{font-size:14px}.entry small{grid-column:1/-1;color:var(--muted);font-size:12px;font-weight:500}.entry em{font-size:12px;color:var(--green);font-style:normal}
.content,.panelhead>*,details,.boss-controls{min-width:0;max-width:100%}.panel{padding:clamp(15px,2.2vw,28px);margin-bottom:18px}.panelhead{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.panel h2{font-size:clamp(20px,2.4vw,26px);line-height:1.35;margin-top:4px}.panel h3{font-size:16px;margin:22px 0 8px}.sub{font-size:14px;margin:6px 0 12px}.identity{font-size:14px;margin-top:8px}.identity b{color:var(--green)}
.stats,.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:16px 0}.stat{background:var(--tint);border-radius:9px;padding:10px 12px;min-width:0}.stat:nth-child(n+5){background:var(--paper)}
dt{color:var(--muted);font-size:13px}dd{font-weight:650;line-height:1.4}.stat dd{font-size:clamp(16px,1.8vw,23px)}.stat:nth-child(-n+4) dd{color:var(--green)}.facts{border-block:1px solid var(--line);padding:12px 0;gap:12px}
.barrow{display:grid;grid-template-columns:80px minmax(0,1fr) minmax(90px,auto);align-items:center;gap:12px;margin:8px 0;font-size:14px}.barrow b{text-align:right}.track{height:10px;background:#e6eeef;border-radius:3px;overflow:hidden}.fill{height:100%;background:var(--green)}.alt{background:var(--blue)}
.scroll{width:100%;max-width:100%;min-width:0;overflow-x:auto;border:1px solid var(--line);border-radius:9px;overscroll-behavior-x:contain}
table{border-collapse:separate;border-spacing:0;white-space:nowrap;width:100%;font-size:13px}th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:right}
th{background:var(--paper);color:var(--muted);font-size:12px}th:first-child,td:first-child{position:sticky;left:0;text-align:left;background:var(--paper)}tbody tr:last-child td{border-bottom:0}tbody tr:hover td{background:var(--tint)}
.prose{white-space:normal;min-width:12em;max-width:22em;text-align:left}.jump{color:var(--green);font-size:14px;padding:4px 8px}.rounds{display:inline-block;width:68px;vertical-align:middle;margin-right:8px;height:7px}
details{margin-top:14px}summary{padding:7px 0;font-size:14px}summary span{font-weight:500;color:var(--muted)}.badge{color:var(--green);padding:3px 6px;border-radius:5px;background:var(--tint);font-size:12px}
.boss-controls{width:min(100%,34rem)}.boss-controls select{width:100%;text-overflow:ellipsis}.boss-controls label{display:block;color:var(--muted);font-size:13px;margin-bottom:4px}
.callout{padding:12px 14px;background:var(--tint);border-left:3px solid var(--green);margin:14px 0}.empty{padding:18px;color:var(--muted);text-align:center}#method p{margin-top:12px}footer{font-size:13px;padding:8px 0 30px}footer a{float:right;color:var(--green)}
@media(max-width:1080px){.stats,.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.intro{gap:10px}.layout{gap:12px}}
@media(max-width:880px){nav{min-height:48px;gap:14px;font-size:13px}.layout{grid-template-columns:minmax(0,1fr)}.rail{position:static;max-height:none}.entries{grid-template-columns:repeat(2,minmax(0,1fr));max-height:205px}.intro{padding:20px 0 14px}.panel{margin-bottom:12px}.rail input,.rail select,.boss-controls select{font-size:16px}}
@media(max-width:560px){nav{gap:8px;font-size:12px}nav .brand{font-size:13px}nav svg{display:none}.entries{grid-template-columns:minmax(0,1fr);max-height:155px}.rail{padding:12px}.stat{padding:9px}.barrow{grid-template-columns:minmax(0,1fr) auto;gap:4px}.barrow .track{grid-area:2/1/3/-1}.defaults span{font-size:12px;padding:5px 7px}.panelhead button{display:none}}
@media(max-width:370px){nav{justify-content:space-between;gap:3px}nav .brand{margin:0}.stat dd{font-size:15px}.intro p{font-size:14px}}
@media print{header,.rail,.panelhead button,.boss-controls,footer a,summary::marker{display:none}main,footer{width:100%}.layout{display:block}.panel{padding:8pt;border:none}.scroll{overflow:visible;border:none}.stats,.facts{grid-template-columns:repeat(4,minmax(0,1fr))}details,.stats,.facts,h2,h3{break-inside:avoid}table{font-size:8pt;white-space:normal}th,td{font-size:8pt;padding:2pt}.rounds{display:none}.prose{min-width:0}#entryAll,#bossTable{display:none}}
</style></head><body id="top"><header><nav aria-label="报告目录">
<a class="brand" href="#top"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#index">索引</a><a href="#routes">路线预算</a><a href="#boss">Boss 预算</a><a href="#method">口径说明</a></nav></header><main>
<div class="intro"><div><div class="eyebrow">副本分析　/　静态试算</div><h1>副本承伤与输出预算</h1><p>逐房查看敌群与整轮压力，或独立对照同场景的 Boss 样本。预算不代表通关结果。</p></div>
<div class="defaults"><span>窗口 65%</span><span>每段命中 1</span><span>预留 0 击</span></div></div>
<div class="layout"><aside class="rail" id="index"><h2>入口索引 <span id="total" class="muted"></span></h2>
<label for="query">按名称、stage_id、入口表、原键、难度档或关卡序号搜索</label><input id="query" type="search" placeholder="例如 钟楼危机、805 或 40505" autocomplete="off">
<label for="routeFilter">路线类别</label><select id="routeFilter"><option value="">全部入口</option><option value="map_copy_main">主线</option><option value="map_copy">探索</option><option value="map_activity_copy">活动</option><option value="map_copy_partner">伙伴剧情</option></select>
<div class="count" id="count" role="status"></div><div class="entries" id="entries"></div></aside><div class="content">
<section class="panel" id="routes"><div class="panelhead"><div><div class="kicker">01　/　路线预算</div><h2 id="entryTitle" aria-live="polite">选择一个入口</h2></div><button type="button" onclick="window.print()">打印当前报告</button></div>
<p id="entryMeta" class="identity"></p><p id="entryScope" class="sub"></p><dl id="entryStats" class="stats"></dl><dl id="entryFacts" class="facts"></dl>
<h3>当前路线血量</h3><div id="hpBars"></div><div id="routeCompare"></div>
<h3>当前入口逐房波次</h3><p class="sub">按入口表、原键、难度档与关卡序号匹配。计入 1 表示纳入路线预算，0 表示仅列出。宽表可左右滑动。</p>
<div id="waveView"></div><details><summary>查看入口的全部成长与战斗字段</summary><div class="scroll" tabindex="0" id="entryAll"></div></details></section>
<section class="panel" id="boss"><div class="kicker">02　/　独立 Boss 样本</div><h2>单体预算对照</h2><p class="sub">人物与 Boss 均取自同一场景的固定样本，不随路线入口切换。</p>
<div class="boss-controls"><label for="bossSelect">选择 Boss 样本与人物模型</label><select id="bossSelect"></select></div>
<p class="identity" id="bossMeta" aria-live="polite"></p><dl id="bossStats" class="stats"></dl><div id="bossCompare"></div>
<h3>当前样本明细</h3><div id="bossTable" class="scroll" tabindex="0" aria-label="当前 Boss 样本全部字段"></div></section>
<section class="panel" id="method"><div class="kicker">03　/　读数说明</div><h2>口径与边界</h2>
<div class="callout"><b>静态集火预算：</b>默认窗口 65%、每段命中 1、预留 0 击。同批敌人的试算 HP 合并计算，各批依次输出、分别取整轮，再累加。每轮按 4 秒有效输出折算，不是实际战斗时长。</div>
<p>主线入口按图必经路线汇总；探索与活动入口只按首房规则展示。路线表同时保留房间计入标记，选中入口后可逐波检查敌数、敌血、试算值、整轮与峰值探针。</p>
<p>Boss 预算把同场景样本并列，并展示限时、输出与余缺。仅试炼样本假设每次耗蓝施技自损最大 HP 的 5%。主线生存房没有进攻输出量；防守预算不计波间等待，也不判断守护对象能否存活。主线非普通房规则为“无”或“清怪”且有 Boss 时，假设击倒全部 Boss 即清除残敌。</p>
<p>推荐键只作标准口径参照，不代表玩家实际面板。空白是未知或不适用，不能当作零。峰值探针取各敌人标准伤害按参照防御折算、假设倍率 1.0 后向下取整的最大值；它不是实战命中值。</p>
<p>此页不自动追加 Buff，也不预测通关。数值解释不替代配置规则。</p></section></div></div></main>
<footer><a href="#top">返回顶部 ↑</a>离线单文件报告 · 数据与页面脚本均内嵌</footer>
<script type="application/json" id="routes-data">)HTML";

constexpr const char* script = R"HTML(</script><script>
(() => {
    'use strict';
    const $ = selector => document.querySelector(selector);
    const escape = text => String(text).replace(/[&<>"']/g, c => ({
        '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
    })[c]);
    function dataset(selector) {
        const {c, r} = JSON.parse($(selector).textContent);
        return {columns:c, rows:r.map(values => Object.fromEntries(c.map((name,i) => [name,values[i]])))};
    }
    const entries = dataset('#routes-data');
    const waves = dataset('#waves-data');
    const bosses = dataset('#boss-data');
    const keyFields = ['入口表','原键','难度档','关卡序号'];
    const key = row => JSON.stringify(keyFields.map(field => row[field]));
    const identifiers = new Set([...keyFields,'入口名','入口键','章节键','章内序号','任务键','stage_id','room_id',
        '参照键','recommend_fighting','unlock_type','unlock_value','来源房间','Boss','样本','人物模型',
        'entity_ai','敌技能','敌首击hit','普攻叶','技能叶','技能键']);
    const prose = new Set(['口径','取样口径','选关口径','战力口径','入口名','人物模型','预算状态']);
    function format(row, field) {
        const value = row[field];
        if (!value) return field === '难度档' ? '空白' : '—';
        if (identifiers.has(field) || !/^-?\d+(\.\d+)?$/.test(value)) return escape(value);
        const [whole, fraction] = value.split('.');
        const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
        return fraction ? `${grouped}.${fraction}` : grouped;
    }
    function stats(row, fields, className = '') {
        return fields.map(field => `<div class="${className}"><dt>${escape(field)}</dt><dd>${format(row,field)}</dd></div>`).join('');
    }
    function table(rows, fields, render = format) {
        const heading = fields.map(field => `<th scope="col">${escape(field)}</th>`).join('');
        const body = rows.map(row => {
            const cells = fields.map(field => `<td${prose.has(field) ? ' class="prose"' : ''}>${render(row,field)}</td>`);
            return `<tr>${cells.join('')}</tr>`;
        });
        return `<table><thead><tr>${heading}</tr></thead><tbody>${body.join('')}</tbody></table>`;
    }
    // 条形宽度只反映同一单位的原值，空白与零不绘制填充。
    function bar(value, maximum, style = '', color = '') {
        if (!value) return `<span class="${style}" aria-hidden="true"></span>`;
        const width = maximum > 0 && Number(value) > 0 ? 100 * Number(value) / maximum : 0;
        return `<span class="track ${style}" aria-hidden="true"><span class="fill ${color}" style="display:block;width:${width}%"></span></span>`;
    }
    function hpBars(row, fields) {
        const maximum = Math.max(0, ...fields.map(field => Number(row[field])));
        return fields.map(field => `<div class="barrow"><span>${escape(field)}</span>${bar(row[field],maximum,'',field === '首房敌HP' ? 'alt' : '')}<b>${format(row,field)}</b></div>`).join('');
    }

    const host = $('#entries');
    const query = $('#query');
    const filter = $('#routeFilter');
    const searchFields = [...keyFields,'入口名','stage_id','难度'];
    const searchIndex = entries.rows.map(row => searchFields.map(field => row[field].toLowerCase()));
    const mainEntry = id => entries.rows.find(row => row['入口表'] === 'map_copy_main' && row['原键'] === id);
    const pins = ['805','809','2601'].map(mainEntry).filter(Boolean);
    let selected = mainEntry('805');
    function paintList() {
        const terms = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
        const buttons = [];
        entries.rows.forEach((row,i) => {
            if (filter.value && filter.value !== row['入口表']) return;
            if (!terms.every(term => searchIndex[i].some(value => value.includes(term)))) return;
            const active = row === selected;
            buttons.push(`<button class="entry${active ? ' active' : ''}" data-i="${i}" aria-pressed="${active}">
                <strong>${escape(row['入口名'] || '未命名')} · ${format(row,'原键')}</strong><em>档 ${format(row,'难度档')}</em>
                <small>${format(row,'入口表')} · 序号 ${format(row,'关卡序号')} · stage ${format(row,'stage_id')}</small></button>`);
        });
        $('#count').textContent = `显示 ${buttons.length} / ${entries.rows.length} 个入口`;
        host.innerHTML = buttons.join('') || '<div class="empty">没有匹配入口，请更换关键词或类别。</div>';
        host.scrollTop = 0;
    }
    function revealSelection() {
        const active = host.querySelector('.active');
        if (active) host.scrollTop += active.getBoundingClientRect().top - host.getBoundingClientRect().top - 4;
    }
    function paintComparison() {
        const maximum = Math.max(0, ...pins.map(row => Number(row['逐批整轮'])));
        function render(row, field) {
            if (field === '原键') return `<button class="jump" data-i="${entries.rows.indexOf(row)}">${format(row,field)} ↗</button>`;
            if (field === '逐批整轮') return bar(row[field],maximum,'rounds') + format(row,field);
            return format(row,field);
        }
        const fields = ['原键','逐批整轮','折合输出秒','可承探针','计入房数','计入敌数','试算HP','参照键','开放等级','推荐战力'];
        $('#routeCompare').innerHTML = `<h3>主线对照 · 805 / 809 / 2601</h3>
            <p class="sub">按各自参照键试算，条形比较逐批整轮。点原键查看该路线。</p>
            <div class="scroll" tabindex="0">${table(pins,fields,render)}</div>`;
    }
    const waveFields = ['波次','来源房间','敌数','敌HP','试算HP','整轮','峰值探针','路径性质','计入','规则','KO清场','BossHP','清场检查数','来源表','口径'];
    function paintWaves(row) {
        const entryKey = key(row);
        const rooms = new Map();
        for (const wave of waves.rows) {
            if (key(wave) !== entryKey) continue;
            if (!rooms.has(wave.room_id)) rooms.set(wave.room_id, []);
            rooms.get(wave.room_id).push(wave);
        }
        $('#waveView').innerHTML = Array.from(rooms, ([id,items]) => {
            const first = items[0];
            const state = first['计入'] === '1' ? '<span class="badge">计入</span>' : '<span>不计入</span>';
            return `<details open><summary>${state} 房间 ${escape(id || '—')} · ${format(first,'规则')}
                <span>${format(first,'路径性质')} · ${items.length} 批</span></summary>
                <div class="scroll" tabindex="0">${table(items,waveFields)}</div></details>`;
        }).join('') || '<div class="empty">此入口没有逐房波次记录</div>';
    }
    function paintEntry() {
        const row = selected;
        $('#entryTitle').textContent = `${row['入口名'] || '未命名'} · 原键 ${row['原键']}`;
        $('#entryMeta').innerHTML = `<b>${format(row,'入口表')}</b> · 难度档 ${format(row,'难度档')}（${format(row,'难度')}） · 关卡序号 ${format(row,'关卡序号')}`;
        $('#entryScope').textContent = `${row['口径']} · stage ${row.stage_id || '—'} · 首房 ${row.room_id || '—'}`;
        $('#entryStats').innerHTML = stats(row,['逐批整轮','折合输出秒','峰值探针','可承探针','开放等级','推荐战力','参照键','参照HP'],'stat');
        $('#entryFacts').innerHTML = stats(row,['首房规则','首房敌级','追加波数','生存秒','计入房数','可选或候选房数','计入敌数','预留后HP']);
        $('#hpBars').innerHTML = hpBars(row,['首房敌HP','计入敌HP','试算HP']);
        paintWaves(row);
        $('#entryAll').innerHTML = table([row],entries.columns);
        $('#entryAll').scrollLeft = 0;
    }
    function choose(event) {
        const button = event.target.closest('button[data-i]');
        if (!button) return;
        selected = entries.rows[Number(button.dataset.i)];
        if (event.currentTarget === host) {
            for (const node of [host.querySelector('.active'),button]) {
                if (!node) continue;
                node.classList.toggle('active',node === button);
                node.setAttribute('aria-pressed',String(node === button));
            }
        } else {
            query.value = filter.value = '';
            paintList();
            revealSelection();
        }
        paintEntry();
        $('#routes').scrollIntoView({block:'start'});
    }
    $('#total').textContent = `· ${entries.rows.length}`;
    query.oninput = filter.onchange = paintList;
    host.onclick = $('#routeCompare').onclick = choose;
    paintList();
    revealSelection();
    paintComparison();
    paintEntry();

    const bossSelect = $('#bossSelect');
    const bossLabel = row => [row['样本'],row['人物模型'],`Boss ${row.Boss}`].join(' · ');
    bossSelect.innerHTML = bosses.rows.map((row,i) => `<option value="${i}">${escape(bossLabel(row))}</option>`).join('');
    bossSelect.selectedIndex = bosses.rows.findIndex(row => row.stage_id === '5102' && row['取样口径'] === '试炼');
    function paintBoss() {
        const row = bosses.rows[bossSelect.selectedIndex];
        $('#bossMeta').textContent = `${bossLabel(row)} · 入口键 ${row['入口键']} · stage ${row.stage_id} · 房间 ${row.room_id}`;
        $('#bossStats').innerHTML = stats(row,[
            '预算状态','余缺','场景限时秒','折合输出秒','人物HP','BossHP','敌首击中值','可承中值击',
            '预留后HP','单次自损','血量允许施技数','最少整轮','限时整轮','最多施技数','所需施技数','限时输出'
        ],'stat');
        $('#bossTable').innerHTML = table([row],bosses.columns);
        $('#bossTable').scrollLeft = 0;
        const peers = bosses.rows.filter(other => other.stage_id === row.stage_id && other.room_id === row.room_id);
        const fields = ['样本','人物模型','难度档','人物HP','Boss','BossHP','敌首击中值','最少整轮','折合输出秒','限时整轮','限时输出','余缺','预算状态'];
        $('#bossCompare').innerHTML = peers.length > 1 ? `<h3>同场景样本横向比较</h3>
            <div class="scroll" tabindex="0">${table(peers,fields)}</div>` : '';
    }
    bossSelect.onchange = paintBoss;
    paintBoss();
})();
</script></body></html>)HTML";

} // namespace

void dungeonReport(const fs::path& root) {
    const auto routes = dungeonRoutes(root, {});
    const auto bosses = dungeonBoss(root, {});
    std::cout << page;
    dataJson(routes.entries);
    std::cout << R"HTML(</script><script type="application/json" id="waves-data">)HTML";
    dataJson(routes.waves);
    std::cout << R"HTML(</script><script type="application/json" id="boss-data">)HTML";
    dataJson(bosses);
    std::cout << script;
}

} // namespace hy
