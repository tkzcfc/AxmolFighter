# 离线分析器：查关卡、复算成长与养成收益

综合报告：[数值体系与逐章预算](数值体系与逐章预算.html) · [26 体系架构与重放口径](../26体系架构/说明.md)。

功能查询：[按功能读手册](../27功能入口/手册/README.md) · [功能入口与打开路径](功能入口与打开路径.html) · [27 功能入口](../27功能入口/说明.md) · [命令与核验](#功能入口从哪里打开分发到哪里)。

直接打开离线报告：[主线成长与难度](主线成长与难度.html) · [成长公式与养成收益](成长公式与养成收益.html) · [资源循环与缺口](资源循环与缺口.html) · [成长模拟与养成卡点](成长模拟与养成卡点.html) · [副本模拟与攻防预算](副本模拟与攻防预算.html) · [职业平衡与技能对照](职业平衡与技能对照.html) · [成长卡点与章首压力](成长卡点与章首压力.html) · [供给与攻防反推](供给与攻防反推.html) · [参数敏感性对照](参数敏感性对照.html) · [联合目标与成长节奏](联合目标与成长节奏.html)。无需编译。

要自行查关，只需 C++17 标准库和[分析目录](../README.md)里的 CSV。先用 `chapter` 找入口，再用 `entry` 确认档位和 `stage_id`，最后用 `stage` 看房间。**入口原键、关卡序号和 `stage_id` 是不同的键。**

## 编译运行

从仓库根目录开始，任选一种方式。若已单独复制整个 `数值分析/`，先进入该目录，跳过示例首行的 `cd`。以下用 `bin` 保存可执行文件路径，后续命令在同一终端运行。

**macOS**：先确认 Alice 已挂载、临时目录同卷且可写。检查失败就停止，不回退到系统盘。

```sh
cd Reference/heiyue/数值分析 &&
base=/Volumes/Alice/OpencodeTmp &&
/sbin/mount | grep -Fq ' on /Volumes/Alice (' &&
test -d "$base" && test -w "$base" && test -x "$base" &&
test "$(stat -Lf '%d' "$base")" = "$(stat -Lf '%d' /Volumes/Alice)" &&
work=$(mktemp -d "$base/hycpp.XXXXXXXX") &&
export TMPDIR="$work" TMP="$work" TEMP="$work" &&
bin="$work/hycpp" &&
c++ -std=c++17 -O2 分析器/*.cpp -o "$bin" &&
"$bin" chapter 26
```

**其他平台**（以支持通配符的 shell 和 GCC/Clang 为例）：

```sh
cd Reference/heiyue/数值分析
bin=./hycpp
c++ -std=c++17 -O2 分析器/*.cpp -o "$bin" && "$bin" chapter 26
```

用法：`"$bin" [--root PATH] [命令及参数]`。从仓库根运行时自动定位 `Reference/heiyue/数值分析/`；也可在分析目录直接运行，或用 `--root` 指向包含 `00数据/` 的分析目录。无命令等同于 `summary`。下文方括号内为可选参数，不用输入括号。

`report` 不带参数，将自包含的离线 HTML 写到标准输出。沿用上面 macOS 的独立工作目录生成并打开副本，不覆盖随附报告：

```sh
"$bin" report > "${work:?}/主线预览.html" && open "$work/主线预览.html"
```

## 第二阶段首批：查公式、属性和逐级收益

`formula [segments|points]` 默认输出[公式分段](../15数值公式/分段.csv)，`points` 输出[逐点数据](../15数值公式/逐点.csv)。`attribute` 输出[属性构成](../16属性构成/构成.csv)，`investment` 输出[逐级收益](../17养成收益/逐级收益.csv)。`models` 将三个专题汇成 HTML。以上命令都写到标准输出。

直接筛选随附 CSV，无需先生成副本。多个条件须同时满足：

```sh
"$bin" query 15数值公式/逐点.csv 曲线=标准战力 键=51
"$bin" query 16属性构成/构成.csv 来源=武装升级 档位=280
"$bin" query 17养成收益/逐级收益.csv 系统=八件同步 目标级=380
```

最后一条查的是升到 +380 的那一步，不是 +360 到 +380 整段。计算口径见[数值公式](../15数值公式/说明.md)、[属性构成](../16属性构成/说明.md)、[养成收益](../17养成收益/说明.md)。要重新生成副本，沿用上面的 `work` 目录：

```sh
"$bin" formula segments > "${work:?}/分段.csv"
"$bin" formula points > "${work:?}/逐点.csv"
"$bin" attribute > "${work:?}/构成.csv"
"$bin" investment > "${work:?}/逐级收益.csv"
"$bin" models > "${work:?}/成长公式与养成收益.html"
```

## 资源循环：一轮供给还差多少？

`economy [ledger|gaps|costs] [key=N ...]` 默认输出收支账本。`economy gaps` 用一轮供给对照原 `gaps` 的主线区间，`economy costs` 对照累计养成需求。`flows` 不带参数，输出预设情景的 HTML。沿用上面的 `work` 目录：

```sh
"$bin" economy > "${work:?}/收支账本.csv"
"$bin" economy gaps > "${work:?}/经验覆盖.csv"
"$bin" economy costs > "${work:?}/养成覆盖.csv"
"$bin" flows > "${work:?}/资源循环与缺口.html"
```

不传键时覆盖 VIP0–15 的日常、挂机和购满三种情景。**传入任一键就改为从零配置**，不是筛选预设。例如 `"$bin" economy ledger floor=100 minutes=720 quick=1` 只算两种挂机，不含日常。见 [18 参数与复算](../18资源循环/说明.md)。

`economy shop` 不接收参数，单独列出直接售卖的资源和材料，不拆礼包，也不计入收支。查[商店兑换](../18资源循环/商店兑换.csv)中的突破装置：

```sh
"$bin" economy shop > "${work:?}/商店兑换.csv"
"$bin" query 18资源循环/商店兑换.csv 物品ID=10020
```

## 成长模拟：每日结转后，下一关和下一档差什么？

`simulation [daily|milestones] [key=N ...]` 默认输出 `daily`，天数 `days=1..365`（默认 30）。只设置 `days` 仍输出四个 VIP0 预设：仅主线（含两餐）、日常、挂机、挂机＋材料。`milestones` 保留范围内第 1、3、7、15、30 天的完整行；仍逐天计算，不跳过中间天。`simreport` 不带参数，将默认场景的离线 HTML 写到标准输出。沿用独立的 `work` 目录：

```sh
"$bin" simulation daily > "${work:?}/逐日轨迹.csv"
"$bin" simulation milestones > "${work:?}/关键日对照.csv"
"$bin" simreport > "${work:?}/成长模拟与养成卡点.html"
"$bin" query 19成长模拟/关键日对照.csv 天=30 场景=挂机＋材料
```

传入 `days` 之外的键就改为单个从零起算的自定义场景，不是在预设上改参数。支持 `economy` 的 `vip floor gm minutes quick meals makeup buys regen tasks points online shakes cap`，另有 `levelcap`（1 至客户端上限 150）、`extraexp`、`devices`、`stones`（每日到账）和 `wallet`（初始 `18002`），最后四项值域均为 `0..1000000000000`。`cap` 只截活跃经验，`levelcap` 才是角色等级上限。付费动作不能用当天 `18002` 入账垫付；有钻石标价的存钱罐方案不接受。

例如 `"$bin" simulation days=1 regen=400 extraexp=238069` 尚差 1 点经验进 601；把 `extraexp` 提到 `238070`，达到 30 级并可接任务 59，当天继续首通 10 关。这是入场与首通奖励模型，不做战斗判定。见 [19 结算规则与逐日快照](../19成长模拟/说明.md)。

## 副本模拟：换面板、拆波次，还是看单体 Boss？

`dungeon [entries|waves|boss] [键=值 ...]` 默认输出[逐档预算](../20副本模拟/逐档预算.csv)。`waves` 看[房间波次](../20副本模拟/房间波次.csv)，`boss` 单列 [05 实战](../05实战/说明.md)的 [Boss 预算](../20副本模拟/Boss预算.csv)。三个模式都支持以下参数，省略的键各自保留默认值：

| 键 | 范围 | 默认含义 |
|---|---|---|
| `window` | 1..100 | 65% 的时间可输出 |
| `hits` | 0..1000 | 技能三段各中 1 次；0 表示只算普攻 |
| `reserve` | 0..1000000 | 预留 0 击；路线用峰值探针，Boss 用样本所选招式的首击中值 |

`hits=0` 只保留六次普攻碰撞；正值把技能三段分别按该次数计入同一完整四秒轮。普攻命中链必须恰好包含 6 条 `MP=0,CD毫秒=0` 的物理碰撞，技能必须恰好包含 3 条 `MP>0,CD毫秒=4000` 的物理碰撞；每条碰撞单独计算 `floor(标准量×攻/(攻+防)×hurt_rate)`，不能把技能倍率或特效数直接当命中数。Boss 输出会核对 31 个面板、类型 4 的单体房间、Boss HP/DEF、敌首击中值、暴击上沿和可承击数；房间的 `AI下标`、`entity_ai`、敌技能和命中键作为样本来源信息，不把 AI 槽位概率当成实际命中率。

Boss 预算是静态收支：完整轮数为向上取整的轮数；窗口只允许 `floor(限时秒×window/400)` 个完整轮；`reserve` 先按敌首击中值扣人物 HP，扣至非正数时标记预留致死且不继续计算进攻；房间自损按施技次数扣除，不按技能三段重复扣除。余缺非负只表示在这些假设下预算足够，负余缺表示不足。空限时和限时 0 均不判限时达标，空白与数值 0 不互相替代。

仅 `entries`、`waves` 可用 `level=1..150` 指定 `entity_fight_value` 的标准面板键，默认按推荐键取值，**不是设置玩家等级**。仅这两个模式可用 `table=表名 id=正整数 tier=1..3 slot=正整数`，依次精确匹配 `入口表、原键、难度档、关卡序号`，多项须同时满足。省略 `tier` 不限档，`tier=` 只选空档。数字须为无符号十进制整数；未知键、重复键、越界或无匹配均报错。

```sh
"$bin" dungeon table=map_copy_main id=2601 tier=1 slot=1
"$bin" dungeon entries table=map_copy_main id=2601 level=80
"$bin" dungeon waves table=map_copy_main id=2401
"$bin" dungeon table=map_copy_main id=106 tier= slot=1
"$bin" dungeon table=map_copy id=2 slot=2 tier=2 level=10
"$bin" dungeon boss window=65 hits=2 reserve=10
```

前两条只换参照面板（推荐键 89 → 指定键 80），不改敌人或入口条件。主线只汇总图必经房；探索和活动只算配置起房。探索 D2 默认没有推荐键，上例指定键 10 仅作对照。`boss` 不接受 `level` 或入口筛选。见 [20 口径与算例](../20副本模拟/说明.md)。

`dungeonreport` 不带参数，输出默认预算的离线 HTML。从数据根目录沿用上面的独立 `work` 目录生成副本，最后一条用 Python 复核：

```sh
"$bin" dungeon entries > "${work:?}/逐档预算.csv"
"$bin" dungeon waves > "${work:?}/房间波次.csv"
"$bin" dungeon boss > "${work:?}/Boss预算.csv"
"$bin" dungeonreport > "${work:?}/副本模拟与攻防预算.html"
python3 -B 核对副本模拟.py --bin "$bin"
```

推荐示例：

```sh
"$bin" dungeon entries table=map_copy_main id=2601 tier=1 slot=1 level=80
"$bin" dungeon waves table=map_copy_main id=2401 tier=1 slot=1
"$bin" dungeon boss window=65 hits=2 reserve=10
```

`table/id/tier/slot` 是入口联合键，所有筛选条件同时生效；`tier=` 精确匹配空难度档。Boss 样本不允许这些筛选项，也不允许 `level`。D2 只用于配置同值核验，不因存在 CSV 行就证明常规入口可选。路线不补造探索分支，不把候选房当必经房，不把生存房的倒计时改成击杀 HP；Boss 表不叠加未核实 Buff、治疗、护盾、伙伴、走位、打断或随机事件。

## 职业平衡：从转职替换查到候选命中

`profession [careers|changes|skills|paths] [job=N] [leaf=N]` 默认 `careers`。两项筛选同时生效，数字只接受无符号、无前导零的十进制正整数。未知键、重复键、非法值或无匹配均报错。

| 模式与输出 | `job` 精确匹配 | `leaf` 精确匹配 |
|---|---|---|
| `careers` [职业对照](../21职业平衡/职业对照.csv) | 转职 | 不接受 |
| `changes` [转职替换](../21职业平衡/转职替换.csv) | 转职 | 原叶或替换叶，任一命中即可 |
| `skills` [技能对照](../21职业平衡/技能对照.csv) | 职业 | 叶 |
| `paths` [候选命中](../21职业平衡/候选命中.csv) | 职业 | 叶 |

```sh
"$bin" profession job=21
"$bin" profession changes leaf=20050
"$bin" profession skills job=2 leaf=20050
"$bin" profession paths job=21 leaf=20051
```

第二条查到 21、22 两个方向。后两条分别查基础职业 2 的原叶、转职 21 的替换叶；`job=21` 不包含基础职业 2 的挂树叶。路径数不是实际命中次数，见 [21 口径与算例](../21职业平衡/说明.md)。

`profreport` 不带参数，输出完整离线 HTML。沿用独立 `work` 目录生成副本；在数据根目录运行[核对脚本](../核对职业平衡.py)，可用 `--bin` 指定分析器：

```sh
"$bin" profession careers > "${work:?}/职业对照.csv"
"$bin" profession changes > "${work:?}/转职替换.csv"
"$bin" profession skills > "${work:?}/技能对照.csv"
"$bin" profession paths > "${work:?}/候选命中.csv"
"$bin" profreport > "${work:?}/职业平衡与技能对照.html"
python3 -B 核对职业平衡.py --bin "$bin"
```

## 成长卡点：哪天首通，在哪个目标前停得最久？

`bottleneck [gates|arrivals|stalls]` 默认 `gates`。各模式只接受表内可选参数，多项须同时满足。数字用无符号十进制正整数，拒绝前导零（如 `chapter=06`）。`scene` 精确匹配 `仅主线`、`日常`、`挂机`、`挂机＋材料`（全角加号），`kind` 精确匹配 `主线` 或 `强化`。

| 模式与输出 | 可选参数 | 读法 |
|---|---|---|
| `gates` [章首压力](../22成长卡点/章首压力.csv) | `chapter=1..37` | 对照推荐键与任务开放级两套标准面板，不跑逐日模拟 |
| `arrivals` [首通与停留](../22成长卡点/首通与停留.csv) | `days=1..365`、`scene=场景`、`chapter=1..37` | 每案每章一行，停留只数日末下一关为章首的天数 |
| `stalls` [连续卡点](../22成长卡点/连续卡点.csv) | `days=1..365`、`scene=场景`、`kind=类别` | 按相同下一关或下一档合并连续日末，缺口取段末 |

后两项默认 **365 天**，不同于 `simulation` 的 30 天。`days` 设置从第 1 天起的观察期，不是只查某一天。例：日常在第 30 天仍差 82,970 经验进 1401；改看完整观察期，这段停留止于第 32 天，第 33 天首通。详见 [22 口径与算例](../22成长卡点/说明.md)。

```sh
"$bin" bottleneck chapter=26
"$bin" bottleneck arrivals days=30 scene=日常 chapter=14
"$bin" bottleneck arrivals chapter=14
"$bin" bottleneck stalls scene=挂机＋材料 kind=强化
```

`bottlereport` 不带参数，输出自包含 HTML。沿用独立 `work` 目录生成副本；在数据根目录运行[核对脚本](../核对成长卡点.py)，`--bin` 可省略：

```sh
"$bin" bottleneck gates > "${work:?}/章首压力.csv"
"$bin" bottleneck arrivals > "${work:?}/首通与停留.csv"
"$bin" bottleneck stalls > "${work:?}/连续卡点.csv"
"$bin" bottlereport > "${work:?}/成长卡点与章首压力.html"
python3 -B 核对成长卡点.py --bin "$bin"
```

## 第三阶段：从目标反推供给与攻防门槛

`threshold [gates|upgrades|combat]` 默认 `gates`。各模式只接受表内可选参数，多项同时生效。数字为无符号十进制正整数，不接受前导零。`days` 默认 365，`scene` 精确匹配 `仅主线`、`日常`、`挂机`、`挂机＋材料`（全角加号），省略时列出四案。

| 模式与输出 | 可选参数 | 问题 |
|---|---|---|
| `gates` [章首供给下界](../23可复用模型/章首供给下界.csv) | `chapter=1..37`、`days=1..365`、`scene=场景` | 到期限为止，首通章首至少需要多少日均经验和体力？ |
| `upgrades` [强化供给下界](../23可复用模型/强化供给下界.csv) | `grade=1..380`、`days=1..365`、`scene=场景` | 从 +0 升至目标级，哪几项资源限制八件同步强化？ |
| `combat` [等效攻防门槛](../23可复用模型/等效攻防门槛.csv) | `chapter=1..37` | 与推荐面板比，任务级面板要补多少轮伤和生命才达到同样的整轮与承伤预算？ |

```sh
"$bin" threshold chapter=14 days=30 scene=日常
"$bin" threshold upgrades grade=101 days=30 scene=挂机＋材料
"$bin" threshold combat chapter=26
```

第一条的 `需日补经验` 是每天另补 2,766 点，不是期末一次性缺口 82,970 点。第二条的整组覆盖天数为 31，超出 30 天仍显示；`模拟达到日` 则留空。第三条不跑成长模拟，差额按最低需求减任务级基准，负数表示有余量。见 [23 公式、证据与校准](../23可复用模型/说明.md)。

`thresholdreport` 不带参数，输出自包含 HTML。在数据根目录沿用独立 `work` 目录生成副本；[核对脚本](../核对模型反推.py)的 `--bin` 可省略：

```sh
"$bin" threshold gates > "${work:?}/章首供给下界.csv"
"$bin" threshold upgrades > "${work:?}/强化供给下界.csv"
"$bin" threshold combat > "${work:?}/等效攻防门槛.csv"
"$bin" thresholdreport > "${work:?}/供给与攻防反推.html"
python3 -B 核对模型反推.py --bin "$bin"
```

## 参数敏感性：只改一个输入，结果差多少？

`sensitivity [growth|upgrades|combat]` 默认 `growth`。三种模式都可用 `axis=参数`、`value=试算值` 精确筛选预设试验，不是任意设值。可另加下表的位置筛选，多项须同时满足。数字为无符号十进制正整数，拒绝前导零。

| 模式与输出 | 位置筛选 | `axis` 可选值 |
|---|---|---|
| `growth` [主线敏感性](../24参数敏感性/主线敏感性.csv) | `chapter=1..37` | 每日经验、每日体力 |
| `upgrades` [强化敏感性](../24参数敏感性/强化敏感性.csv) | `grade=1..380` | 每日金币、攻击因子、防御因子、双因子、突破装置、强化突破石 |
| `combat` [攻防敏感性](../24参数敏感性/攻防敏感性.csv) | `chapter=1..37` | 参照攻、参照防、参照生命、敌方血量、探针倍率 |

主线、强化固定以挂机＋材料观察 365 天；攻防固定以各章首任务开放级的标准面板为基准。`value` 填变化后的实际输入，双因子填每种因子的日量；只有敌方血量和探针倍率填以 100 为基准的百分数。差值为试算减基准，任一侧缺值则留空。见 [24 试算档位与复算](../24参数敏感性/说明.md)。

```sh
"$bin" sensitivity chapter=26 axis=每日经验 value=35200
"$bin" sensitivity upgrades grade=101 axis=双因子 value=17388
"$bin" sensitivity upgrades grade=201 axis=强化突破石 value=1
"$bin" sensitivity combat chapter=26 axis=参照攻 value=1572846
"$bin" sensitivity combat chapter=26 axis=敌方血量 value=110
```

`sensitivityreport` 不带参数，输出自包含 HTML。在数据根目录沿用独立 `work` 目录生成副本；[核对脚本](../核对参数敏感性.py)的 `--bin` 可省略：

```sh
"$bin" sensitivity growth > "${work:?}/主线敏感性.csv"
"$bin" sensitivity upgrades > "${work:?}/强化敏感性.csv"
"$bin" sensitivity combat > "${work:?}/攻防敏感性.csv"
"$bin" sensitivityreport > "${work:?}/参数敏感性对照.html"
python3 -B 核对参数敏感性.py --bin "$bin"
```

## 多参数耦合：主线和强化能否同时按期达标？

`coupling [growth|upgrades|joint]` 默认 `joint`。下表列出各模式可用的筛选项。每个键只填一个列出的值，多项精确匹配，省略供给项则保留其全部档位。数字只接受 ASCII 十进制数字，不写前导零、百分号或加号。

| 模式与输出 | 供给参数 | 目标与期限 |
|---|---|---|
| `growth` [主线组合](../25多参数耦合/主线组合.csv) | `xp`：50、100、110、150；`stamina`：5、10、50、100 | `chapter=1..37`，省略列全部章首 |
| `upgrades` [强化组合](../25多参数耦合/强化组合.csv) | `gold`、`factors`：各 50、100、150；`devices`：1、8；`stones`：0、1 | `grade=1..380`，省略列全部目标级 |
| `joint` [双目标进度](../25多参数耦合/双目标进度.csv) | 上述六项 | `chapter=1..37`、`grade=1..380`、`days=1..365`，默认只比较第 37 章首关、+201、365 天这一组目标 |

`xp`、`stamina`、`gold`、`factors` 是相对挂机＋材料的**百分数**，`factors` 同时调整攻防因子；`devices`、`stones` 是每日实际件数。只有 `joint` 接受 `days`，它只改变判定期限，期末统计仍取第 365 天。

```sh
"$bin" coupling growth chapter=26 xp=150 stamina=5
"$bin" coupling upgrades grade=200 gold=50 factors=50 devices=8 stones=0
"$bin" coupling joint chapter=37 grade=201 days=200 xp=100 stamina=100 gold=100 factors=100 devices=8 stones=1
```

最后一条主线第 186 天首通，强化第 205 天覆盖，期限余量为 −5 天，状态为「仅主线达标」。两项目标独立，不是进关需达到 +201。见 [25 交互天数与期限状态](../25多参数耦合/说明.md)。

`couplingreport` 不带参数，输出自包含 HTML。在数据根目录沿用独立 `work` 目录生成副本；[核对脚本](../核对多参数耦合.py)的 `--bin` 可省略：

```sh
"$bin" coupling growth > "${work:?}/主线组合.csv"
"$bin" coupling upgrades > "${work:?}/强化组合.csv"
"$bin" coupling joint > "${work:?}/双目标进度.csv"
"$bin" couplingreport > "${work:?}/联合目标与成长节奏.html"
python3 -B 核对多参数耦合.py --bin "$bin"
```

## 体系架构：只保末章和逐章核算差在哪里？

`architecture [anchors|budgets|replay]` 默认 `anchors`。三种模式都可用 `chapter=1..37` 选章；后两种可用 `days=1..365` 指定末章首通目标日，默认 186。选章只筛输出，不改变全 37 章的约束或重放起点。

| 模式与输出 | 另可筛选 | 读法 |
|---|---|---|
| `anchors` [章首对照](../26体系架构/章首对照.csv) | 无 | 对照基准首通当日日末的成长状态与章首静态攻防预算，不接受 `days` |
| `budgets` [逐章预算](../26体系架构/逐章预算.csv) | `resource=资源名` | 精确选经验、体力、金币、攻击因子、防御因子、突破装置或强化突破石 |
| `replay` [进度重放](../26体系架构/进度重放.csv) | `plan=仅终点` 或 `plan=逐章` | 两套恒定日供均从零重放 365 天；按各章目标日检查首通和强化 |

```sh
"$bin" architecture chapter=26
"$bin" architecture budgets days=186 chapter=26 resource=体力
"$bin" architecture replay days=186 chapter=26
"$bin" architecture replay days=90 plan=逐章
```

前两条查的是 26-1 基准和体力预算。第三条对照第 91 天的实际进度：仅终点方案累计 182 关、强化 +150，逐章方案累计 252 关、强化 +150。第四条把末章目标日改到第 90 天，并按比例重算所有章首目标日。见 [26 体系架构](../26体系架构/说明.md)。

`architecturereport` 不带参数，输出包含 90、120、186、365 天四种周期的自包含 HTML。以下在数据根目录沿用独立 `work` 目录生成默认快照副本，并用[核对脚本](../核对体系架构.py)对照分析器：

```sh
"$bin" architecture anchors > "${work:?}/章首对照.csv"
"$bin" architecture budgets > "${work:?}/逐章预算.csv"
"$bin" architecture replay > "${work:?}/进度重放.csv"
"$bin" architecturereport > "${work:?}/数值体系与逐章预算.html"
python3 -B 核对体系架构.py --bin "$bin"
```

## 功能入口：从哪里打开，分发到哪里？

`feature [paths|systems|links] [键=值 ...]` 默认 `paths`。各模式都可用 `id=系统ID` 精确筛选（无符号、无前导零的十进制正整数），或用 `q=非空文本` 在任一输出字段中查**单个原样子串**。除 `q` 外均精确匹配，多项须同时满足；未知键、重复键、非法值或无匹配均报错。

| 模式与输出 | 另可筛选 | 读法 |
|---|---|---|
| `paths` [入口矩阵](../27功能入口/入口矩阵.csv) | `kind=入口类型`、`evidence=证据级别`、`path=路径ID` | 查起点、操作、条件和源码位置；自动弹窗不等于登录必弹，也不代表主城有同名按钮 |
| `systems` [系统目录](../27功能入口/系统目录.csv) | 无 | 查快捷分发链、落点和等级；发出请求不代表已打开界面 |
| `links` [入口引用](../27功能入口/入口引用.csv) | `source=来源表`（不带 `.csv`） | 按原行键、字段及数组下标回查配置关系，不推断玩家操作 |

```sh
"$bin" feature kind=NPC q=九夜
"$bin" feature kind=自动弹窗
"$bin" feature systems id=270
"$bin" feature links source=config_operating_activity
```

NPC 202 九夜的 `[70,250]` 中，`70` 是商店系统 ID，`250` 是商店参数；第三条的 `270>250` 才表示分发到系统 250。[离线报告](功能入口与打开路径.html)的关键词框支持 `#270` 精确查系统 ID，空格分隔的多个词须同时命中同一行；命令行 `q` 不拆词，也不解析 `#`。

`featurereport` 不带参数。在数据根目录沿用独立 `work` 目录生成副本。[核对脚本](../核对功能入口.py)默认核验随包资料，`--bin` 另核对命令输出；仅在仓库中有本地 `heiyue/src/` 时运行最后一条，检查引用文件和行号。

```sh
"$bin" feature paths > "${work:?}/入口矩阵.csv"
"$bin" feature systems > "${work:?}/系统目录.csv"
"$bin" feature links > "${work:?}/入口引用.csv"
"$bin" featurereport > "${work:?}/功能入口与打开路径.html"
python3 -B 核对功能入口.py
python3 -B 核对功能入口.py --bin "$bin"
python3 -B 核对功能入口.py --src ../../../heiyue/src
```

## 两个等级门槛之间，主线能提供多少经验？

运行 `"$bin" gaps`（无参数），按普通主线 16 个直接等级门槛列出 15 段。每段**含起点关、不含终点关**，逐关累加各打一次的体力和展示经验。前置任务链经验取终点章前累计减起点章前累计。

以 [22-1 → 24-1](../01成长/普通主线章节对照.csv) 为例：

- 从刚到 70 级升到刚到 75 级，需 `3,165,270 − 2,707,670 = 457,600` 经验。22-1 至 23-10 共 20 关，耗 100 体力，展示经验 8,000；前置任务增量为 `623,000 − 591,000 = 32,000`。
- **本段差额**为 `457,600 − 8,000 − 32,000 = 417,600`。`chapter` 看的是从起步到章前的累计差额（第 24 章前为 2,453,470）。本段不结转此前余缺，也不代表玩家累计经验余额。
- 两端首关的推荐战力变为原来的 **2.286 倍**，门槛等级对应的标准战力变为 **1.430 倍**。这比较的是两条配置曲线，不是实测玩家成长。

## 逐关看：26-1 要多少级，进关后要打多少怪？

```sh
"$bin" --root "$PWD" summary
"$bin" level 80 89
"$bin" chapter 26
"$bin" entry map_copy_main 2601 1 1
"$bin" stage 41401
```

1. **看门槛**。`chapter N` 按章查普通主线。26-1 的原键是 `2601`，直接等级条件是 80，另有关联任务。其他关等级栏空白不代表无前置条件。
2. **看推荐**。`level N [TO]` 查单级或区间。80 级标准战力为 4,289,179；本关推荐键 89 对应 8,603,641，约为前者的 2.006 倍。89 不是入场等级，标准值也不是玩家实际面板。
3. **看房间**。`stage ID` 按关卡键查。`41401` 首房为 `2140101`，全关有 3 个必经清怪房、12 个敌位。图必经房指从起房到终房绕不开的房间；其敌人基础 HP 合计约 24.07 亿，不是首房 HP，也不是必须打出的净伤害。

### 两关推荐相同，就一样好打吗？

`"$bin" compare 606 607` 按 A → B 比较，倍数取 **B/A**。可将 `606`、`607` 换成任意两个普通主线入口原键。

6-6 和 6-7 都推荐 115,576。6-6 只有一个防守房，含 3 个追加波；6-7 有 3 个必经清怪房。6-7 的首房敌 HP 只有 6-6 的 **9.84%**，但按图必经房合计则为 **63.39%**。只看首房会漏算后两房；达到推荐也不保证能守住目标或清场。

### 换档和动态关卡

`entry 表名 原键 [难度档 [关卡序号]]` 的后两项仅用于 [14 成长与难度入口](../14成长与难度/成长难度对照.csv)。[04 特殊副本](../04特殊副本/入口.csv)和 [13 竞技公会](../13竞技公会/入口.csv) 用表名和原键查。

```sh
"$bin" pressure 10
"$bin" chapter 8
"$bin" explore 2
"$bin" entry map_copy 2 3 2
"$bin" entry other_limit 11
"$bin" entry other_activity_dimension_trial 1
"$bin" stage 5100
```

- `pressure [TOP]` 找压力差异，再回章内核对。8-5 和 8-9 都推荐 182,822、怪级 350，但必经房敌 HP 分别为 4,309,240 和 19,391,576。约 4.50 倍的血量差不代表通关时间也差 4.50 倍；防守、生存还要另看胜负规则。
- `explore [原键]` 对照探索档位。原键 2 的第 2 个关卡槽是 `30220`，普通档 1 与地狱档 3 的首房怪级分别为 100、200。困难档 2 仅有配置，不能据此认定可选。
- 界限第 11 层直接取房 `100011`，推荐为 32,363，不要把房号当 `stage_id`。次元试炼用 `5100`，怪级还要加回包 `boss_level × 10`。缺少动态值时，不能拿关卡底表的 1 级当实战等级。

## 实战样本：只改一个假设

`battle [样本名 [窗口百分数 [预留中值首击数 [每技能段命中次数]]]]`。后三项默认 `65 0 1`，即 65% 时间可输出、不预留敌方首击、每技能段命中一次。样本名取自[攻防窗口](../05实战/攻防窗口.csv)，不是任意关卡号。

```sh
"$bin" battle 试炼3-5102-D1
"$bin" battle 试炼3-5102-D1 65 0 2
```

按[试炼血量预算](../05实战/试炼血量预算.csv)，300 秒内按完整四秒轮算有 48 轮。假设每次施技自损最大 HP 的 5%、无治疗护盾，血量只允许施技 19 次。每段命中一次需 28 次，两次则需 14 次。变化的是模型预算是否足够，不是实测通关率。

## 查配套系统

`query 相对CSV路径 [字段=值 ...]` 查行；`stats 相对CSV路径 字段 [字段=值 ...]` 统计指定列。路径相对分析目录，字段照抄 CSV 表头。

```sh
"$bin" query 09经济/VIP资源预算.csv VIP=0
"$bin" query 00数据/明细/item_equip_intensify.csv part=1 原行键=1
"$bin" query 10抽取/池区核对.csv 池表=lottery_spirit_pond 池ID=1 区域ID=201
"$bin" stats 13竞技公会/战力压制.csv 高战方输出系数 模式=普通PVP
```

VIP 0 的 150 是体力面板上限，不是每日收入。装备行的 `item_id` 和 `item_num` 按位置配对：18000 需 50、10010 需 30。抽池的 0.5% 是抽到区域 201 的权重占比，不是单件物品概率。普通 PVP 五档的高战方输出系数为 1.00–1.01，不代表竞技场及跨服规则。
