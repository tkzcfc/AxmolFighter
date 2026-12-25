#include "progression.hpp"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <locale>
#include <sstream>

namespace hy {
namespace {
using std::cout;
using std::string;
using Rows = std::vector<const Row*>;
constexpr auto H = "首房血量指数";
constexpr auto G = "主线图必经血量指数";

string escape(const string& text) {
    string out;
    for (char c : text) {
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

string field(const Row& row, const string& key) {
    const auto& text = row.at(key);
    return text.empty() ? "—" : escape(text);
}

string fixed(double value, int places = 1) {
    std::ostringstream out;
    out.imbue(std::locale::classic());
    out << std::fixed << std::setprecision(places) << value;
    return out.str();
}

string amount(const Row& row, const string& key) {
    auto s = std::to_string(integer(row.at(key)));
    for (size_t i = s.size(); i > 3 + size_t(s.front() == '-'); i -= 3) s.insert(i - 3, ",");
    return s;
}

string stage(const Row& row) {
    return field(row, "章节键") + "-" + field(row, "章内序号");
}

string link(const Row& row) {
    return "<a href='#ch-" + field(row, "章节键") + "'>" + stage(row) + "</a>";
}

double median(const Rows& rows, const string& key) {
    std::vector<double> values;
    for (auto row : rows) values.push_back(number(row->at(key)));
    std::sort(values.begin(), values.end());
    return (values[(values.size() - 1) / 2] + values[values.size() / 2]) / 2;
}

struct Chapter {
    string id;
    Rows rows;
    double h, g;
};

constexpr auto header = R"HTML(<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>主线成长与副本难度 · 黑月数值分析</title>
<style>
:root{--ink:#122f37;--muted:#526a71;--line:#d8e2e2;--paper:#f5f8f7;--teal:#007767;--red:#bb4525;--blue:#335caf;scroll-padding-top:78px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.7 'Avenir Next','PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}
main,nav,footer{width:min(1120px,92%);margin:auto}a{color:var(--teal);text-underline-offset:4px;text-decoration-thickness:1px}
a:hover,summary:hover{color:var(--red)}:focus-visible{outline:3px solid var(--blue);outline-offset:-2px}
header{position:sticky;top:0;background:white;border-bottom:1px solid var(--line);z-index:2}nav,nav a,.row,summary{display:flex;align-items:center;gap:1.5em}
nav{height:62px;font-size:14px}nav a{text-decoration:none;color:inherit;font-weight:600}nav a:first-child{margin-right:auto;gap:10px;font-size:16px}
h1,h2,p{margin:0}h1{font-size:clamp(30px,4vw,48px);letter-spacing:-.03em;line-height:1.3;margin:8px 0 24px}
h2{font-size:clamp(21px,3vw,26px);line-height:1.4}h2 span{font:600 .7em monospace;color:var(--teal);margin-right:14px}
.intro{padding:40px 0 12px}.meta{color:var(--teal);font-weight:600;letter-spacing:.05em;font-size:14px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);border-block:1px solid var(--line);padding:20px 0;gap:16px}
.stats a{text-decoration:none;font-size:14px;color:var(--muted)}.stats a+a{padding-left:9%;border-left:1px solid var(--line)}
.stats strong{display:block;font:650 clamp(27px,3vw,38px)/1.3 'Avenir Next',sans-serif;letter-spacing:-.03em;color:var(--ink)}.stats a:hover strong{color:var(--teal)}
section{margin-top:26px;background:white;border:1px solid var(--line);border-radius:14px;padding:clamp(16px,3vw,32px)}
section>p{margin:12px 0 20px}.note,footer,small{font-size:14px;color:var(--muted)}.note{margin:14px 0 0}.red,.stats .red{color:var(--red)}.teal{color:var(--teal)}.blue{color:var(--blue)}
.scroll{overflow-x:auto}.plot{display:block;width:100%;min-width:850px;font-size:14px;fill:var(--muted);text-anchor:middle}
.grid{stroke:var(--line)}.base{stroke:var(--ink);stroke-dasharray:6 4}.hit{fill:transparent}.hit:hover,.plot a:focus .hit{fill:#00776712}
.plot text{paint-order:stroke;stroke:white;stroke-width:3px;stroke-linejoin:round}#power details{margin-top:14px}
table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:14px;text-align:right}th,td{padding:7px 9px;border-bottom:1px solid var(--line)}
th{color:var(--muted);background:var(--paper);font-size:13px;font-weight:600}tr:hover td,.peak{background:#fff5eb}td:first-child,th:first-child{text-align:left}
td small{display:block;font-size:12px}.bar{display:block;width:100%;height:10px;min-width:120px}.gap{width:26%}.pair{width:15%}.pair svg{width:100%;display:block;min-width:95px}
details{border-top:1px solid var(--line)}details[open]{padding-bottom:16px}summary{list-style:none;cursor:pointer;padding:14px 6px;font-size:15px;font-weight:600}
summary::-webkit-details-marker{display:none}summary:after{content:'＋';margin-left:auto;color:var(--teal)}details[open]>summary:after{content:'−'}
details:target>summary,details[open]>summary{background:#edf7f4}summary b{min-width:5em}summary .teal{margin-left:auto}summary span{font-weight:500;min-width:5em;text-align:right}
.index{display:grid;grid-template-columns:repeat(auto-fit,minmax(42px,1fr));gap:6px;margin:20px 0}.index a{text-decoration:none;text-align:center;background:var(--paper);border-radius:5px;padding:5px}.index a:hover{background:var(--teal);color:white}
.row{justify-content:space-between;flex-wrap:wrap;gap:6px}footer{padding:26px 0 46px;overflow-wrap:anywhere}.mobile{display:none}
@media screen and (max-width:760px){:root{scroll-padding-top:94px}body{font-size:15px}nav{height:auto;flex-wrap:wrap;gap:4px;justify-content:space-between;padding:8px 0}nav a:first-child{width:100%}
.intro{padding:22px 0 0}.stats{grid-template-columns:1fr;gap:8px;padding:12px 0}.stats a{display:grid;grid-template-columns:1fr auto;align-items:center;font-size:13px}.stats a+a{padding:0;border:none}.stats strong{grid-row:1/3;grid-column:2;font-size:24px}
section{margin-top:18px}summary{gap:5px;font-size:13px;padding:12px 0}summary b,summary span{min-width:0}summary small{display:none}.mobile{display:inline}td:first-child,th:first-child{position:sticky;left:0;background:var(--paper)}}
@page{margin:13mm}@media print{body{background:white;font-size:10pt}main,footer{width:100%}header,.index,.mobile,summary:after,footer a{display:none}.intro{padding:0}h1{font-size:24pt}h2{font-size:15pt}
h1{margin:3pt 0 8pt}.stats{padding:7pt 0}.stats strong{font-size:18pt}section{border:none;padding:0;margin:12pt 0}.scroll{overflow:visible}.plot,svg.bar,.pair svg{min-width:0}.plot{font-size:16px}th,td,td small{font-size:8pt;padding:2pt}
tr,details,.plot,summary{break-inside:avoid}h2,summary{break-after:avoid}details::details-content{content-visibility:visible;display:block}details:not([open])>.scroll{display:block}
details>a,.row>a,.screen{display:none}summary{font-size:10pt;padding:6pt 0}summary small{font-size:9pt}td small{padding:0}td,th{line-height:1.4}#power td,#power th{padding-block:1.5pt}
#power>p,#power details{margin:5pt 0 0}#experience,#pressure{break-before:page}a{color:inherit;text-decoration:none}.note,footer{font-size:9pt}footer{padding:0;break-inside:avoid}}
</style></head><body id="top"><header><nav aria-label="报告目录">
<a href="#top"><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><path fill="#122f37" d="M20 2A13 13 0 1 0 26 18A11 11 0 0 1 20 2"/><path fill="#007767" d="M12 12h3v4h-3zm5-4h3v8h-3zm5-4h3v12h-3z"/></svg>黑月数值分析</a>
<a href="#power">战力对照</a><a href="#experience">经验收支</a><a href="#pressure">血量压力</a><a href="#chapters">逐关明细</a>
</nav></header><main><div class="intro"><p class="meta">普通主线　/　)HTML";

// 两图共用横向进度轴；横坐标按输入顺序等距，不用入口原键推算进度。
struct Plot {
    size_t count;
    double low, high;
    double dx() const { return 980. / count; }
    double x(size_t i) const { return 60 + dx() * (i + .5); }
    double y(double v) const { return 244 - 207 * (v - low) / (high - low); }

    void start(const string& title, double step, bool ratio) const {
        cout << "<div class='scroll' tabindex='0'><svg class='plot' viewBox='0 0 1040 310' aria-label='" << title << "'><title>" << title << "</title>";
        for (double v = low; v <= high; v += step) {
            cout << "<path class='" << (ratio && v == 1 ? "base" : "grid") << "' d='M60 " << fixed(y(v))
                 << "h980'/><text x='28' y='" << fixed(y(v)+5) << "'>" << fixed(v, ratio ? 1 : 0) << (ratio ? "×" : "") << "</text>";
        }
    }

    void point(size_t i, double v, const char* color, bool label) const {
        cout << "<circle cx='" << fixed(x(i)) << "' cy='" << fixed(y(v)) << "' r='4.5' fill='white' stroke='" << color << "' stroke-width='2.5'/>";
        if (label) cout << "<text x='" << fixed(x(i)) << "' y='" << fixed(y(v)-14) << "' fill='" << color << "' font-weight='600'>" << fixed(v,3) << "</text>";
    }

    void jump(size_t i, const string& id, const string& text) const {
        cout << "<a href='#ch-" << id << "'><title>" << text << "</title><rect class='hit' x='" << fixed(x(i)-dx()/2)
             << "' width='" << fixed(dx()) << "' height='310'/></a>";
    }
};

double ratio(const Row& row) { return number(row.at("推荐战力")) / number(row.at("直接级标准战力")); }

void power(const Rows& gates, const Row& peak) {
    const auto above = std::find_if(gates.begin(), gates.end(), [](auto r){ return ratio(*r) > 1; });
    cout << "<section id='power'><h2><span>01</span>到了开放等级，推荐战力比同级标准高多少？</h2><p>";
    if (above != gates.end()) cout << link(**above) << " 首次超过同级标准。";
    cout << "比值最高的 " << link(peak) << " 要求 " << field(peak,"开放等级") << " 级，同级标准为 " << amount(peak,"直接级标准战力")
         << "，推荐战力为 <b>" << amount(peak,"推荐战力") << "</b>。推荐键 " << field(peak,"recommend_fighting") << " 用来查战力，不是入场等级。</p>";
    const double step = ratio(peak) <= 3 ? .5 : std::ceil(ratio(peak)/6);
    const Plot plot{gates.size(), 0, std::max(1.,ratio(peak))};
    plot.start("推荐战力 ÷ 直接开放等级对应的标准战力",step,true);
    string line;
    for (size_t i = 0; i < gates.size(); ++i) line += fixed(plot.x(i)) + "," + fixed(plot.y(ratio(*gates[i]))) + " ";
    cout << "<polygon fill='#fff3ea' points='" << fixed(plot.x(0)) << "," << fixed(plot.y(1)) << " " << line << fixed(plot.x(gates.size()-1)) << "," << fixed(plot.y(1))
         << "'/><polyline fill='none' stroke='var(--red)' stroke-width='3' points='" << line << "'/><text x='28' y='272'>关卡</text><text x='28' y='296'>等级</text>";
    for (size_t i = 0; i < gates.size(); ++i) {
        const auto& r = *gates[i];
        plot.point(i,ratio(r),ratio(r)>1 ? "var(--red)" : "var(--teal)",true);
        cout << "<text x='" << fixed(plot.x(i)) << "' y='272'>" << stage(r) << "</text><text x='" << fixed(plot.x(i)) << "' y='296'>" << field(r,"开放等级") << "</text>";
        plot.jump(i,field(r,"章节键"),stage(r) + " · 原键 " + field(r,"原键") + " · 推荐 " + amount(r,"推荐战力"));
    }
    cout << "</svg></div><p class='note'>虚线 1× 表示推荐与同级标准相等。两者均查自标准战力表，不代表玩家实际面板。<span class='screen'>点选图中关卡可定位章节。</span><span class='mobile'>图表可左右滑动。</span></p>"
            "<details><summary>查看直接等级条件与战力原值</summary><div class='scroll'><table><thead><tr><th>关卡<th>原键<th>直接等级<th>同级标准<th>推荐键<th>推荐战力<th>推荐 / 标准</tr></thead><tbody>";
    for (auto r : gates) cout << "<tr><td>" << link(*r) << "<td>" << field(*r,"原键") << "<td>" << field(*r,"开放等级") << "<td>" << amount(*r,"直接级标准战力")
                              << "<td>" << field(*r,"recommend_fighting") << "<td>" << amount(*r,"推荐战力") << "<td>" << fixed(ratio(*r),3) << "×</tr>";
    cout << "</tbody></table></div></details></section>";
}

string levels(const Row& gap) { return field(gap,"起级") + " → " + field(gap,"终级"); }

void experience(const Table& gaps, const Row& peak, const std::map<string,const Row*>& byKey) {
    double low = 0, high = 0;
    size_t positive = 0;
    for (const auto& r : gaps) {
        const auto v = number(r.at("差额"));
        low = std::min(low,v);
        high = std::max(high,v);
        positive += v > 0;
    }
    cout << "<section id='experience'><h2><span>02</span>每关打一次，加上任务经验，够升到下一道门槛吗？</h2><p>相邻等级条件之间，<b>" << positive << " / " << gaps.size()
         << "</b> 个区间有缺口。";
    if (positive) cout << "缺口最大的 " << levels(peak) << " 级区间，关卡和任务合计只覆盖升级所需经验的 <b>"
                       << fixed(100*(1-high / number(peak.at("升级经验")))) << "%</b>。";
    cout << "</p><div class='scroll' tabindex='0'><table><thead><tr><th>等级<th>起止关卡<th>关数<th>体力<th>升级所需<th>关卡经验<th>任务经验<th class='gap'>差额分布<th>差额</tr></thead><tbody>";
    const double scale = 100 / std::max(1.,high-low);
    for (const auto& r : gaps) {
        const double v = number(r.at("差额"));
        cout << (&r == &peak ? "<tr class='peak'>" : "<tr>") << "<td>" << levels(r) << "<td>" << link(*byKey.at(r.at("起点"))) << " → " << link(*byKey.at(r.at("终点")));
        for (auto key : {"关数","体力","升级经验","关卡经验","任务经验"}) cout << "<td>" << amount(r,key);
        cout << "<td><svg class='bar' aria-hidden='true'><rect width='100%' height='10' fill='#eef2f2'/><rect height='10' x='" << fixed((std::min(0.,v)-low)*scale)
             << "%' width='" << fixed(std::abs(v)*scale) << "%' fill='" << (v>0 ? "var(--red)" : "var(--teal)") << "'/></svg><td><b>" << amount(r,"差额") << "</b></tr>";
    }
    cout << "</tbody></table></div><p class='note'>差额 = 升级所需 − 关卡展示经验 − 前置任务链经验增量。关卡含起点、不含终点；任务取两端前置累计之差。正数表示这两项未覆盖的经验，不含重复挑战、日常或活动，也不代表必须付费。</p></section>";
}

void pressure(const std::vector<Chapter>& chapters, const Chapter& hPeak, const Chapter& gPeak, const Row& highest) {
    cout << "<section id='pressure'><h2><span>03</span>按推荐档换算后，哪些章节的敌人血量更高？</h2><p>各章逐关取中位数。"
         << "<b class='teal'>● 首房 H</b> 在第 " << hPeak.id << " 章最高（" << fixed(hPeak.h) << "），<b class='blue'>◆ 图必经 G</b> 在第 " << gPeak.id
         << " 章最高（" << fixed(gPeak.g) << "）。单关 G 峰值在 " << link(highest) << "（" << field(highest,"首房规则") << "，" << fixed(number(highest.at(G))) << "）。</p>";
    const auto step = std::max(1.,std::ceil(gPeak.g/500)*100);
    const Plot plot{chapters.size(),0,std::max(1.,gPeak.g)};
    plot.start("章节血量指数中位数：首房 H 和图必经 G",step,false);
    for (bool graph : {true,false}) {
        const char* color = graph ? "var(--blue)" : "var(--teal)";
        cout << "<polyline fill='none' stroke='" << color << "' stroke-width='2.5' points='";
        for (size_t i=0; i<chapters.size(); ++i) cout << fixed(plot.x(i)) << "," << fixed(plot.y(graph ? chapters[i].g : chapters[i].h)) << " ";
        cout << "'/>";
    }
    cout << "<text x='28' y='275'>章节</text>";
    for (size_t i=0; i<chapters.size(); ++i) {
        const auto& c = chapters[i];
        plot.point(i,c.h,"var(--teal)",false);
        cout << "<path fill='var(--blue)' d='M" << fixed(plot.x(i)) << " " << fixed(plot.y(c.g)-6) << "l6 6-6 6-6-6z'/><text x='" << fixed(plot.x(i)) << "' y='275'>" << c.id << "</text>";
        plot.jump(i,c.id,"第 " + c.id + " 章 · H " + fixed(c.h) + " · G " + fixed(c.g));
    }
    cout << "</svg></div><p class='note'>H 和 G 分别用首房（含追加波）、图必经房的敌方基础 HP 总和除以推荐档参照标伤。必经房是通往任一终房都绕不开的房间，<b>已含首房，不能相加</b>。防守、生存等规则会改变胜负条件，指数不是连击数、耗时或通关率。</p></section>";
}

void details(const std::vector<Chapter>& chapters, double maxG) {
    cout << "<section id='chapters'><div class='row'><h2><span>04</span>逐关明细</h2><a href='#top'>回到顶部 ↑</a></div>"
            "<p class='note'><span class='screen'>选章定位，点章名展开。</span>章名旁为中位数，条形按全主线同一尺度绘制，上行 H、下行 G。直接等级只看类型 2 条件，— 表示未列明，不等于无门槛。</p><div class='index'>";
    for (const auto& c : chapters) cout << "<a href='#ch-" << c.id << "'>" << c.id << "</a>";
    cout << "</div>";
    for (const auto& c : chapters) {
        cout << "<details id='ch-" << c.id << "'><summary><b>第 " << c.id << " 章</b>" << c.rows.size() << " 关<small>原键 " << field(*c.rows.front(),"原键") << " – " << field(*c.rows.back(),"原键")
             << "</small><span class='teal'>H " << fixed(c.h) << "</span><span class='blue'>G " << fixed(c.g) << "</span></summary>"
                "<div class='scroll' tabindex='0'><table><thead><tr><th>关卡 / 原键<th>关卡键 / 首房键<th>直接等级<th>任务键 / 任务级<th>推荐战力 / 键<th>首房规则<th>敌级 / 敌数<th>必经房数<th>H<th>G<th class='pair'>血量指数</tr></thead><tbody>";
        for (auto row : c.rows) {
            const auto& r = *row;
            const double h = number(r.at(H)), g = number(r.at(G));
            cout << "<tr><td><b>" << stage(r) << "</b><small>" << field(r,"原键") << "</small><td>" << field(r,"stage_id") << "<small>" << field(r,"room_id") << "</small><td>" << field(r,"开放等级")
                 << "<td>" << field(r,"任务键") << " / " << field(r,"任务开放等级") << "<td>" << amount(r,"推荐战力") << "<small>" << field(r,"recommend_fighting") << "</small><td>" << field(r,"首房规则")
                 << "<td>" << field(r,"首房敌级") << " / " << field(r,"首房敌数") << "<td>" << field(r,"主线图必经房数") << "<td class='teal'>" << fixed(h) << "<td class='blue'>" << fixed(g)
                 << "<td class='pair'><svg height='18' aria-hidden='true'><rect height='7' width='" << fixed(h/maxG*100) << "%' fill='var(--teal)'/><rect y='11' height='7' width='" << fixed(g/maxG*100) << "%' fill='var(--blue)'/></svg></tr>";
        }
        cout << "</tbody></table></div><a href='#chapters'>返回章节索引 ↑</a></details>\n";
    }
    cout << "</section></main><footer>来源：14成长与难度 / 成长难度对照.csv · 01成长 / 普通主线章节对照.csv<br>仅统计章节内普通主线。入口原键查 map_copy_main，关卡键与首房键分别对应 stage_id 和 room_id。配置与静态估算不代表实战表现。</footer></body></html>\n";
}
} // namespace

void report(const Progression& data) {
    Rows gates;
    std::map<string,const Row*> byKey;
    std::map<string,Rows> byChapter;
    for (const auto& r : data.main) {
        byKey.emplace(r.at("原键"),&r);
        byChapter[r.at("章节键")].push_back(&r);
        if (!r.at("开放等级").empty()) gates.push_back(&r);
    }
    std::vector<Chapter> chapters;
    for (const auto& r : data.chapters) {
        const auto& rows = byChapter.at(r.at("章"));
        chapters.push_back({field(r,"章"),rows,median(rows,H),median(rows,G)});
    }
    const auto& powerPeak = **std::max_element(gates.begin(),gates.end(),[](auto a, auto b){ return ratio(*a)<ratio(*b); });
    const auto& gapPeak = *std::max_element(data.gaps.begin(),data.gaps.end(),[](const Row& a,const Row& b){ return integer(a.at("差额"))<integer(b.at("差额")); });
    const auto& hPeak = *std::max_element(chapters.begin(),chapters.end(),[](const Chapter& a,const Chapter& b){ return a.h<b.h; });
    const auto& gPeak = *std::max_element(chapters.begin(),chapters.end(),[](const Chapter& a,const Chapter& b){ return a.g<b.g; });
    const auto& highest = *std::max_element(data.main.begin(),data.main.end(),[](const Row& a,const Row& b){ return number(a.at(G))<number(b.at(G)); });
    cout << header << chapters.size() << " 章 · " << data.main.size() << " 关 · " << gates.size() << " 处直接等级条件</p><h1>主线成长与副本难度</h1><div class='stats'>"
         << "<a href='#power'>推荐与同级标准之比 · 峰值<strong class='red'>" << fixed(ratio(powerPeak),3) << "×</strong>" << stage(powerPeak) << "　/　开放等级 " << field(powerPeak,"开放等级") << "</a>"
         << "<a href='#experience'>区间经验差额 · 最大值<strong>" << amount(gapPeak,"差额") << "</strong>" << levels(gapPeak) << " 级　/　" << field(gapPeak,"关数") << " 关</a>"
         << "<a href='#pressure'>图必经血量指数 · 中位数最高章<strong>第 " << gPeak.id << " 章</strong>首房 H " << fixed(gPeak.h) << "　/　必经 G " << fixed(gPeak.g) << "</a></div></div>";
    power(gates,powerPeak);
    experience(data.gaps,gapPeak,byKey);
    pressure(chapters,hPeak,gPeak,highest);
    details(chapters,std::max(1.,number(highest.at(G))));
}
} // namespace hy
