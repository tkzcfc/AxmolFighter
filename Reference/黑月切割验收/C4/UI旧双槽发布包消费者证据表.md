# C4/B-2 UI旧双槽发布包消费者证据表

> **性质声明：** 本文是只读盘点后新增的独立证据文档（2026-12-24）。本次未修改 `AxmolFighter-UI` 源工程、未修改 `AxmolFighter-Client/Content/UI`、未删除或手补任何二进制、未运行 FairyGUI 发布、未提交。
>
> **权威依据：** `.slim/deepwork/c3-single-weapon/publish.md`、`Reference/黑月切割验收/C3/迁移与拆除方案.md §6`、`Reference/黑月切割验收/C4/首批清理候选方案.md §3 B-2`、`AxmolFighter-UI` 源工作树、`AxmolFighter-Client/Content/UI` 现包；`AxmolFighter-Client/Source` 与配置表只作运行期消费者旁证。

## 0. 结论先行：UI 发布包更新属于 C3 Gate/UI 验收阻断，不是当前 C4 删除批

1. **当前 `Content/UI` 的三包仍是 C3 之前的旧双槽发布包。** `Screen_Battle.fui`（18858 B）、`Panel_Weapon.fui`（4276 B）、`Panel_Skill.fui`（6433 B）仍为 FGUI v7、压缩位 0，包含旧的 `wpn5/WeaponArtifactSlot`、`artifactSlot1/2`、`artifact1/2`、`btnAppearance/btnSkill/btnLevel/btnStar/btnGrade`、`SkillItem.levelText/btnUpgrade` 及旧“升级/升星/进阶”文案；旧基线为 32 组件/188 节点。
2. **UI 源工作树已经按 C3 边界修改，但尚未发布、也未提交。** `AxmolFighter-UI` HEAD 为 `b7da549fa82b3ac18dab7550f5786e35a399be64`，工作树有 9 个未提交的 M/D 文件：删除 `WeaponArtifactSlot.xml` 并移除 `wpn5`；`BattleHudPanel` 将 `artifact1/artifact2` 改为单一 `weaponSkill`；`SkillButton` 增加 `charge/keyHint/reason`；`SkillItem` 删除 `levelText/btnUpgrade`；`WeaponMainPanel` 增加 `btnUse/weaponName/skillIcon/skillName/status` 等。工作树统计为 31 组件/189 节点，已不再等于发布产物/HEAD 的 32 组件/188 节点。
3. **当前客户端源码已经读取新节点，旧发布包与当前源码直接错配。** 例如 `WeaponMainPanel.cpp` 读取 `btnUse/defaultMark/current/weaponName/skillIcon/skillName`，`BattleHudPanel.cpp:465,469,499,828,855-856,879` 读取 `weaponSkill/keyHint/charge/reason`，这些节点均不在旧 `Content/UI` 三包中。因此，**重新发布 `Screen_Battle`、`Panel_Weapon`、`Panel_Skill`（以及核对可能受影响的图集）是闭合 C3 UI/正式客户端验收的必要动作，属于 C3 Gate/UI 验收阻断**；它必须在获准的 FairyGUI 6.1.4 隔离环境、冻结副本和两次独立发布对照下完成。
4. **它不是当前 C4 删除批。** C4 Gate 0 为 BLOCKED、C3 Gate 1 未通过；B-2 仍是冻结候选。当前不得删除 UI 源包/发布产物/二进制节点、不得手补二进制、不得改翻译、不得以“C4 清理”名义执行或代替 C3 的 UI 发布验收，也不得在未获授权时运行 FairyGUI 发布。
5. **`publish.md` 的“32/188 一致”是旧快照，不是当前源/包一致。** `publish.md` 写入时间 2026-12-23 11:56，早于 UI 工作树编辑（2026-12-23 13:03–13:04）；`publish.md:85` 明确说明其离线模板只比较组件/节点的身份顺序 `(id,name,src,pkg)`，不核坐标、尺寸、关联、图集页、sprite 引用等属性。

---

## 1. 权威输入快照与指纹

### 1.1 仓库/工作树状态

| 对象 | 当前状态 |
|---|---|
| `AxmolFighter-UI` | HEAD `b7da549fa82b3ac18dab7550f5786e35a399be64`（2026-12-16 18:58）；工作树不干净，9 个改动，未提交 |
| `AxmolFighter-UI` 改动 | M: `Panel_Skill/SkillMainPanel/SkillConfigPanelContainer.xml`、`SkillItem.xml`、`SkillMainPanelContainer.xml`；D: `Panel_Weapon/WeaponMainPanel/WeaponArtifactSlot.xml`；M: `WeaponItem.xml`、`WeaponMainPanelContainer.xml`、`Panel_Weapon/package.xml`；M: `Screen_Battle/BattleHudPanel.xml`、`SkillButton.xml`（`git diff --stat`: 35 insertions / 59 deletions） |
| `AxmolFighter-Client/Content` 子模块 | HEAD `79c339f9e7569d8dbfb5577f139b1e19b1a9656c`；`UI/` 目录无改动；`mugen/config/config.bin`、`mugen/config/lower_report.txt` 有未提交改动（与本文 UI 盘点无关，未触碰） |
| `settings` 指纹 | `lang_en.xml` `e155ee26…daf300c`；`settings/i18n.json` `e391237a…eac3d6`；`settings/Publish.json` `ff74a186…31b834`；`ui.fairy` `266f76be…6ef2788f0` |

### 1.2 当前发布产物指纹（未修改）

| 包 / ID | 产物 | 字节 | SHA256 | 备注 |
|---|---|---:|---|---|
| `Screen_Battle` / `mipzrni9` | `Content/UI/Screen_Battle/Screen_Battle.fui` | 18858 | `89edd9804499665bbded52c4def3879e5de5a056ef4c72f9413c90d1f6a0cbf3` | 旧包 20 组件/118 节点 |
| `Screen_Battle` / `mipzrni9` | `Content/UI/Screen_Battle/Screen_Battle_atlas0.png` | 68337 | `fe982044def844420f9eb866ebe2a45925c6cd997486b4c75553d081520c27e3` | 纯布局重发时须优先保持同摘要 |
| `Panel_Weapon` / `wpnk8m2q` | `Content/UI/Panel_Weapon/Panel_Weapon.fui` | 4276 | `c9fa44ca098bceabb635114e724f89195c827ed5c27ef437dd8745bb23da068f` | 旧包 6 组件/28 节点；当前无图集文件 |
| `Panel_Skill` / `skl7n4p2` | `Content/UI/Panel_Skill/Panel_Skill.fui` | 6433 | `ff1e1fa4311ea24401c090864ea40770cc236a8682d41d616317ea61ecdca507` | 旧包 6 组件/42 节点 |

### 1.3 源工程统计对照（同口径：逐组件直接 displayList，不展开实例）

| 包 | 旧发布 `.fui` | UI 工作树（C3 未提交） | UI HEAD（旧基线） | 主要差异 |
|---|---:|---:|---:|---|
| `Screen_Battle` | 20 / 118 | 20 / 120 | 20 / 118 | `BattleHudPanel` 13→12（去 artifact1/2，加 weaponSkill）；`SkillButton` 7→10（加 charge/keyHint/reason） |
| `Panel_Weapon` | 6 / 28 | 5 / 28 | 6 / 28 | 删除 `wpn5`（3 节点）；`WeaponMainPanelContainer` 13→14；`WeaponItem` 5→7 |
| `Panel_Skill` | 6 / 42 | 6 / 41 | 6 / 42 | `SkillItem` 11→9（去 levelText/btnUpgrade）；`SkillConfigPanelContainer` 11→12（加 weaponHint） |
| 合计 | **32 / 188** | **31 / 189** | **32 / 188** | 工作树源与旧发布已分叉；未执行发布 |

### 1.4 关键源 XML 指纹（工作树当前值；供冻结/回退）

| 文件 | SHA256 |
|---|---|
| `assets/Panel_Skill/SkillMainPanel/SkillConfigPanelContainer.xml` | `1e44cf496ff1d028e60f4ca93ca28bbbb6b9f63bf7fe516198e2d53442850568` |
| `assets/Panel_Skill/SkillMainPanel/SkillItem.xml` | `edfb66d3b6c18c24d7161b38b3335d269a7c1863ad1a079117229ca6ec757f96` |
| `assets/Panel_Skill/SkillMainPanel/SkillMainPanelContainer.xml` | `82bf4d71c2682157a5a6f2513c3deaadbb277e339657723d64520e9786972699` |
| `assets/Panel_Weapon/WeaponMainPanel/WeaponItem.xml` | `86fcde6b97c7f5a757b103199f7600ee2834d5ee1e2d3aa6737d87910426e268` |
| `assets/Panel_Weapon/WeaponMainPanel/WeaponMainPanelContainer.xml` | `45352e93a42b31ba4e8f7700fafd8ab9cc5936b80d2daef17ce30ef1f7bdc70d` |
| `assets/Panel_Weapon/package.xml` | `755572fb04da5dcaba875e29f6ad699742768fd7dafd4d81a96e6d954c8ea6b3` |
| `assets/Screen_Battle/BattleHudPanel.xml` | `b958645ce840281bb6a74e761bb67be0b0c479039819e5248306ca51ba745a38` |
| `assets/Screen_Battle/SkillButton.xml` | `fb30fc26971676857a254f8e6282708169b9e3c0484d721eeec2e71a787ea90e` |
| 删除项 `assets/Panel_Weapon/WeaponMainPanel/WeaponArtifactSlot.xml` | 工作树 absent；HEAD blob `674b73f`（`git show HEAD:assets/Panel_Weapon/WeaponMainPanel/WeaponArtifactSlot.xml`） |

---

## 2. 证据表

**表内缩写：**
- **R0（回退锚点）：** 批前 `Content/UI` 四个产物 SHA256（§1.2）、UI 源 HEAD `b7da549` 与其工作树 diff；若将来实施 C3 发布，先归档提交/记录批前指纹，失败或超范围时恢复精确字节与提交，禁止手补二进制。本次只读盘点本身没有产品写入，不需要回退产品。
- **V0（离线复核）：** 使用 `publish.md` §可重复离线检查的只读解析器（`P=AxmolFighter-UI`、`O=AxmolFighter-Client/Content/UI` 或隔离发布副本/输出），核对组件/节点 `(id,name,src,pkg)`、包 ID、依赖段与 XML；该模板只核身份顺序，坐标/尺寸/url/文本/关联/atlas/sprite 另需展开核对。当前状态下执行会看到已知的 C3 源差异，不能把旧“32/188”当当前一致。
- **V1（隔离发布，仅属 C3 Gate/UI）：** 只在批准后执行；FairyGUI 6.1.4、冻结副本、`/Volumes/Alice/OpencodeTmp` 独立临时目录并显式 `TMPDIR/TMP/TEMP`、校验挂载可写同卷、无符号链接、无现有 `FairyGUI-Editor` 会话；副本绝对输出路径、`allowGenCode=false`、i18n 指副本自身 `lang_en.xml`；逐包 `-batchmode -p … -b <单包> -logFile …`，日志核实 start/completed/无 `Publish error` 且退出 0 不等于通过；两次独立发布比对日志/清单/SHA256/包 ID/依赖/节点顺序/类型/关系/图集。**本轮不执行。**
- **V2（引擎/实机验收）：** 真实客户端或合格环境加载、卸包重进、武器面板、HUD 单一 `weaponSkill`、技能配置、动态图标 URL、视频播放/停播；C3 用户复测项。**本轮不执行。**
- **V3（C4 退役前前置）：** 仅在 C3 Gate 1 及 Oracle 明确通过、证据归档提交、独立 C4 批次获批后；再确认无运行时/动态消费者并按独立批次文档执行；不是当前动作。

| 旧组件/节点 | 源XML / 包产物 | 跨包引用 | 动态URL / 翻译 | 当前证据 | 未证边界 | 最小后续验证 | 回退点 |
|---|---|---|---|---|---|---|---|
| **Panel_Weapon** `wpn5 WeaponArtifactSlot`（旧双槽组件；旧 3 节点 `n0/n1/icon`） | 源：`assets/Panel_Weapon/WeaponMainPanel/WeaponArtifactSlot.xml` 被工作树删除；`assets/Panel_Weapon/package.xml` 删除 `<component id="wpn5">`。包：`Content/UI/Panel_Weapon/Panel_Weapon.fui`（4276 B, `c9fa…`）仍含 `wpn5` 3 节点。 | 仅包内 `wpn1 WeaponMainPanelContainer` 的 `n11_art1 artifactSlot1`、`n12_art2 artifactSlot2`（`src=wpn5`, `pkg` 空）引用；全 UI 源 `grep` 未见其他包引用 `wpn5`。 | 无 `ui://` 字面量；`icon` loader 可运行期承载图标（旧双槽图标用途）；无翻译键。 | 现包仍为旧结构；工作树已删除源文件并移除包入口；`Client/Source` 对 `WeaponArtifactSlot/artifactSlot/wpn5/n11_art1/n12_art2` 无命中；C4 B-2 冻结，`publish.md` 旧 32/188 与旧包一致、当前工作树已分叉。 | 静态字面量/XML 扫描不证明旧发布包不会被外部旧客户端、既有 app/AAB 或运行期字符串创建引用；未做二进制全字符串扫描；未在引擎加载旧包；未重发。 | C3 门禁下 V1 定向重发 `Panel_Weapon`；V0 确认包内无 `wpn5`、依赖段仅含原 `Common_Base`；V2 武器面板打开/预览/返回；C4 将来执行 V3 前再核零消费者。 | R0（恢复 `Panel_Weapon.fui` `c9fa…`；不手补二进制）。 |
| **Panel_Weapon** `wpn1 WeaponMainPanelContainer` 旧双槽/成长节点：`btnAppearance n3`、`btnSkill n4`、`btnLevel n5`、`btnStar n6`、`btnGrade n7`、`artifactSlot1 n11_art1`、`artifactSlot2 n12_art2`（旧 13 节点，旧文案“武装”/`Select an armament`） | 源：`assets/Panel_Weapon/WeaponMainPanel/WeaponMainPanelContainer.xml`（`4535…`）已改为 14 节点：移除上述旧节点，新增 `hint`、`divider`、`previewBack`、`weaponName`、`skillIcon`、`skillName`、`status`、`btnUse` 等并调整 `btnFormPreview/btnSkillPreview`。包：旧 `.fui` 仍 13 节点含旧节点/旧文本。 | 旧 `btnAppearance/btnSkill/btnSkillPreview/btnFormPreview/btnLevel/btnStar/btnGrade` → `rrzaah@Common_Base(xsbz3guo)`；新 `btnFormPreview/btnSkillPreview/btnUse` → `rrzaah@Common_Base`；根 `wpn0 btnBack → mwfiav@Common_Base`；dialog `rrzaaj@Common_Base`（WinFrameNormal）。**Common_Base 必须保留、不跟发**。 | `itemList defaultItem="ui://wpnk8m2qwpn2"`（本地）。新 `skillIcon` loader 由 `WeaponMainPanel.cpp:178` 动态 `setURL(variant(choice).skillIcon)`；配置 `weapon.lua` 含 `ui://Res_WeaponSkillIcons/` 488 处、`ui://Res_WeaponIcons/` 732 处。翻译：无 `lang_en` 键；旧/新文案为 XML 字面量。 | 工作树 diff 显示旧节点删除、新节点增加；当前 `WeaponMainPanel.cpp:39-41,99-100,177-179` 读取 `btnUse/weaponName/skillIcon/skillName/detailText`，旧发布包缺这些节点 → **C3 UI 验收阻断**；`Client/Source` 已无旧 `btnAppearance/btnLevel/btnStar/btnGrade/btnSkill` 等 UI 消费者（除无关同名词）。 | 仅源 XML/节点身份与源码读取证据；未在引擎确认旧包加载失败形式；动态图标 URL 的持包、解码、缺图/热更未测；布局、安全区、视频/形态预览交互未测；未执行 V1。 | V1 定向重发 `Panel_Weapon`；V0 核对旧节点消失、新节点/关联/属性，布局改动时要求 atlas 与基线同摘要；V2 三基职/转职武器面板（默认、预览、确认、返回、锁定、恢复默认）；V3 前不删除旧源/旧产物。 | R0（`Panel_Weapon.fui` `c9fa…` + UI HEAD/归档提交）。 |
| **Panel_Weapon** `wpn2 WeaponItem`（旧 5 节点含 `title` 等；工作树 7 节点，新增 `defaultMark n5`、`current n6`，调整 `title n4`） | 源：`assets/Panel_Weapon/WeaponMainPanel/WeaponItem.xml`（`86fc…`）已改；旧包 `.fui` 仍 5 节点。 | 无跨包组件引用（本地列表项）；`wpn1 itemList defaultItem="ui://wpnk8m2qwpn2"` 本地引用。 | 卡片图标 `item->setIcon` 来自 `variant(choice).icon` → `weapon.lua` 的 `ui://Res_WeaponIcons/` 动态 URL；`defaultMark/current/title` 为 XML/代码字面量“默认/使用中/职业默认”；无翻译键。 | 当前 `WeaponMainPanel.cpp:147,233` 读取 `defaultMark/current`，旧包缺节点 → 验收阻断；工作树 7 节点 vs 旧包 5 节点；旧 HEAD 5 节点。 | 未验证运行期列表项样式、选中/当前标记显示、图标解码/缺图；未做本地化导出一致性验证；未重发。 | V1 定向重发 `Panel_Weapon`；V0 检查 7 节点/属性、列表默认项；V2 武器目录滚动、默认/使用中标识、图标动态加载；V3 前保留。 | R0。 |
| **Panel_Weapon** `wpn3 WeaponSkillPreviewDialog` / `wpn4 WeaponFormPreviewDialog`（非旧双槽；三包内保护/视频边界） | 源：两个 dialog XML 未改（工作树 clean），各 2 节点（`loaderVideo` 或 `loaderAvatar` + `rrzaaj` 窗口框）；旧 `.fui` 各 2 节点与 HEAD 一致。 | `rrzaaj@Common_Base(xsbz3guo)`（WinFrameNormal，`xsbz3guo`）；须保留 Common_Base。 | `WeaponSkillPreviewDialog.cpp` 读取 `loaderVideo`，用配置 `weapon.lua` 的 `videoPath` 生成 `file://` 动态路径播放（D25 保护 45 个去重视频、183 真片引用等，视频非三包写域）；`WeaponFormPreviewDialog` 为 `loaderAvatar` 形态预览；标题“技能预览/形态预览”字面量；无翻译键。 | 两组件节点身份/数量（2/2）与 HEAD 一致；源码读 `loaderVideo`；publish.md 明示视频不在三包写域、不能改源/资源；工作树无此二文件 diff。 | 未播放/未验证空、占位、缺片、解码失败、关闭停播和跨平台音画；未验证 `loaderVideo` 在实际 FairyGUI 包中的加载；未做 V1/V2。 | V1 重发 `Panel_Weapon` 时保留这两个组件节点/属性不变，出现无关变更即停合；V0 对节点/属性/依赖摘要；V2 由用户按 C3 清单实测视频播放与关闭停播。 | R0（不覆盖视频/弹窗源；如发布误改，恢复旧产物与源）。 |
| **Screen_Battle** `k3hpa BattleHudPanel` 旧双槽节点 `n9_art1 artifact1`、`n10_art2 artifact2`（均 `src=q0skl` 本地 88×88）→ 工作树改为单一 `n13_wpn weaponSkill`（`src=q0skl`，596,600，88×88） | 源：`assets/Screen_Battle/BattleHudPanel.xml`（`b958…`）已改；旧包 `.fui` 仍 13 节点且含 `artifact1/artifact2`。 | 同包：`skillPad→s9pad`、`playerStatus→p5sts`、`pauseButton→u2pse`、`battleText→btxt5`、`partyHud→ph0001`；跨包：`autoButton→edc1y@Common_Base`、`joystick→j4stk@Common_Base`。须保留 Screen_Battle 内 SkillPad/SkillButton 及 Common_Base。 | `weaponSkill` 图标由 `HudView::readWeaponSkill` 动态提供并 `setIcon`（`BattleHudPanel.cpp:874-879`）；HUD `getPackages`（`BattleHudPanel.h:53-54`）持 `UI/Res_SkillIcons`、`Res_WeaponIcons`、`Res_WeaponSkillIcons`、`Res_BuffIcons`、`Common_Base`、`Screen_Battle`；`keyHint/reason` 由代码写入（非翻译键）；无 `lang_en` 键。 | 当前 `BattleHudPanel.cpp:465` 读取 `weaponSkill`；旧发布包仅有 `artifact1/2` → **C3 UI 验收阻断（旧包缺节点）**；当前源 20/120 vs 旧包 20/118；`Client/Source` 无 `artifact1/artifact2` 读取。 | 未启动客户端/未加载旧包，失败是断言/空指针还是忽略未证；未验证安全区/触控布局、0 无入口、冻结/隐藏、卸包重进、动态图标实际解码；未执行 V1。 | V1 定向重发 `Screen_Battle`；V0 核对 `artifact1/2` 消失、`weaponSkill` 存在、组件节点顺序/关联/依赖；V2 实机 HUD 与卸包重进、动态图标、0↔主动、触控/键鼠；V3 前不清理。 | R0（`Screen_Battle.fui` `89edd…` + atlas `fe982…`）。 |
| **Screen_Battle** `q0skl SkillButton` 旧 7 节点（`plateBack/plate/icon/cdMask/cd/title`）；工作树 10 节点，新增 `charge n7_ch`、`keyHint n8_ky`、`reason n9_rs` | 源：`assets/Screen_Battle/SkillButton.xml`（`fb30…`）已改；旧包 `.fui` 仍 7 节点。 | 共享组件：同包 `SkillPad s9pad` 的 `skill0…15/jump/dodge/attack/pageFlip/crazy/awaken` 全部引用 `q0skl`；`BattleHudPanel weaponSkill` 引用 `q0skl`；Panel_Skill 经跨包 `skillPad→s9pad(pkg=mipzrni9)` 间接依赖 `q0skl`。`e2abg`（`ui_xin_hud_jineng_bg.png`）被 `plateBack/plate` 本地引用，且被 Panel_Skill 的 `SkillItem` 直接 `url="ui://mipzrni9e2abg"` 引用。 | 图标由配置/`HudView` 动态 URL 提供（`Res_SkillIcons/Res_WeaponIcons/Res_WeaponSkillIcons`）；`charge/keyHint/reason/title` 为代码写入文本，无翻译键。 | 当前代码 `BattleHudPanel.cpp:469,499,828,855-856,879` 读取 `keyHint/charge/reason`，旧包缺这些节点 → **C3 UI 验收阻断**；`SkillPad` 22 节点在旧包/HEAD/工作树一致；`SkillItem.xml:12` 的 `e2abg` 引用存在；旧 `SkillButton` 7→工作树 10。 | 未验证新字段渲染、共享 CD/充能文字、普通 16 槽与 weaponSkill 同时加载/布局；未实际解码动态图标；未证明旧包下只会部分显示还是会失败；未执行 V1。 | V1 定向重发 `Screen_Battle`；V0 核对 `SkillButton` 10 节点、`SkillPad` 22 节点、`e2abg` 资源/图集、普通 `skill0…15` 引用；V2 普通技能页与 weaponSkill 实机验证；V3 前保留共享组件。 | R0。 |
| **Screen_Battle** `s9pad SkillPad`（22 节点：`skill0…15`、`jump/dodge/attack/pageFlip/crazy/awaken`；非旧双槽、C3 明确交叉保留面） | 源：`assets/Screen_Battle/SkillPad.xml` 未改；旧包 `s9pad` 22 节点与 HEAD 一致。 | 跨包：`Panel_Skill/SkillConfigPanelContainer.xml:11 n2_skl skillPad src=s9pad pkg=mipzrni9`；包内：`BattleHudPanel n3 skillPad→s9pad`；`SkillConfigPanel.cpp:280/302` 按 `skill{i}` 取节点；普通 `skill0…15` 不可删。 | 固定图标 `ui://mipzrni9e3dge`、`ui://mipzrni9b4atk`（同包）；技能图标由代码按配置动态 URL；无翻译键。 | 旧包/HEAD/工作树均 22 节点；源 XML 与包结构稳定；Panel_Skill 对 `s9pad` 的跨包依赖明确；C3 §6 要求保留 `s9pad/e2abg`、普通 `skill0…15`。 | 未验证跨包加载顺序/持包冲突、@拖放/清空/恢复默认/翻页、多指/键鼠、安全区；未执行 V1/V2。 | V1 发布三包时不得改 `SkillPad` 节点数/身份/依赖；V0 三方对照 `s9pad`/`q0skl`/`e2abg`/`skill0…15`；V2 技能配置与战斗 HUD 协同实测；V3 前保护不删。 | R0（恢复三包产物；不触碰 SkillPad 源）。 |
| **Panel_Skill** `skl2 SkillItem` 旧 11 节点含 `levelText n5`、`btnUpgrade n8`、`statusText n10`（旧位置 434,76/134×56）→ 工作树 9 节点：删 `levelText/btnUpgrade`，保留并移动/改字号 `statusText`（422,17/136×25），改 `descriptionText` | 源：`assets/Panel_Skill/SkillMainPanel/SkillItem.xml`（`edfb…`）已改；旧包 `.fui` 仍 11 节点含 `btnUpgrade`（`src=rrzaah pkg=xsbz3guo`）与 `levelText`。 | 旧 `btnUpgrade→rrzaah@Common_Base(xsbz3guo)`；新源无该按钮但仍保留 `btnBack` 等 Common_Base 依赖；`iconFrame n9_skl url="ui://mipzrni9e2abg"` 在 HEAD/工作树/旧包均跨包引用 Screen_Battle 的 `e2abg`（`SkillItem.xml:12`）。 | 技能图标由 `leaf->icon` 动态（`skill_leaf.lua`：`ui://Res_SkillIcons/`、`ui://Res_WeaponSkillIcons/` 共 1331/61+ 处）；`iconFrame` 固定跨包 URL `ui://mipzrni9e2abg`；旧文本“等级/升级/未装备/技能说明”等硬编码，无 `lang_en` 键；代码写 `statusText`“拖动图标/不可装配/正在查看/查看详情”。 | 当前 `SkillMainPanel.cpp:24`、`SkillConfigPanel.cpp:263` 读 `statusText`；旧包仍保留旧 `levelText/btnUpgrade` 与旧布局 → UI 验收残留；工作树 9 vs 旧包 11；`Client/Source` 对 `levelText/btnUpgrade` 无 UI 消费者（除无关 `TownScreen/Team` 同名词）；`e2abg` 跨包引用仍为 C3 保留边界。 | 未在引擎确认旧包显示旧按钮但无监听/新 statusText 位置是否重叠/裁剪；未验证 `iconFrame` 跨包纹理加载、列表复用、拖放；未做 V1。 | V1 重发 `Panel_Skill`；V0 检查 `levelText/btnUpgrade` 不在包内、`statusText` 新属性、`iconFrame` URL/`e2abg` 保留；V2 技能列表/配置/拖放/卸包重进；V3 前不删旧源/产物。 | R0（`Panel_Skill.fui` `ff1e…`）。 |
| **Panel_Skill** `skl1 SkillMainPanelContainer` 旧 `subtitleText`“当前职业技能 · 点击每项右侧按钮升级”、`detailText`“点击左侧技能查看说明与升级条件。”（9 节点；工作树仍 9 节点，仅文案变化） | 源：`SkillMainPanelContainer.xml`（`82bf…`）已改；旧包 `.fui` 仍为旧文案（属性未由身份模板独立解码，见边界）。 | `n3_skl btnConfigSlots→rrzaah@Common_Base(xsbz3guo)`；同包 `itemList defaultItem="ui://skl7n4p2skl2"`；外层 `skl0 btnBack→mwfiav@Common_Base`。 | 无动态 URL 消费（列表项本地 URL `ui://skl7n4p2skl2`）；旧/新文案为 XML 字面量，无 `lang_en` 键。 | 工作树 diff 明确替换旧成长文案；当前 `SkillMainPanel.cpp:95-99,123,142` 读 title/detailText/feedbackText/btnConfigSlots；旧包未重发，UI 验收会显示旧“升级条件”；节点身份数一致（9）。 | 旧包二进制文本属性未独立解码（`publish.md:85` 仅身份）；未实机确认字体/排版/安全区；未做本地化导出；未执行 V1。 | V1 重发后 V0/V2 检查 XML/显示文案无“升级”旧入口且新文案正确；记录 atlas/属性摘要；V3 前不删。 | R0。 |
| **Panel_Skill** `skl4 SkillConfigPanelContainer` 旧 11 节点 `listHeading="当前职业全部技能"`；工作树 12 节点改为“可装配技能”并新增 `weaponHint n11`“武器技能随武器自动装配，不占普通槽位。” | 源：`SkillConfigPanelContainer.xml`（`1e44…`）已改；旧包 `.fui` 仍 11 节点无 `weaponHint`。 | `n2_skl skillPad src=s9pad pkg=mipzrni9`（Screen_Battle）保留；`n4_skl btnClearSlot`/`n5_skl btnReset` → `rrzaah@Common_Base(xsbz3guo)`；`skillList defaultItem="ui://skl7n4p2skl2"` 本地；外层 `skl3 btnBack→mwfiav@Common_Base`。 | SkillPad/技能图标动态 URL 同上；`weaponHint` 为字面量新文本；无 `lang_en` 键。 | 工作树 12 vs 旧包 11；`SkillConfigPanel.cpp:48-56,280,302` 读取 skillPad/按钮/布局节点；`grep` 旧“当前职业全部技能/点击每项右侧”仅源旧快照/旧包；源保留 `s9pad` 跨包引用。 | 未验证新 Panel_Skill 与 Screen_Battle `s9pad/q0skl/e2abg` 联合加载；`weaponHint` 在旧包缺失仅静态确认；拖放/清空/恢复默认未实机；未执行 V1。 | V1 定向重发 `Panel_Skill`；V0 核 12 节点含 `weaponHint`、依赖含 `Screen_Battle`、跨包 `s9pad` 与 `SkillItem` 的 `e2abg` 未丢；V2 技能配置页实机；V3 前不删。 | R0。 |
| **Panel_Skill** `skl0 SkillMainPanel`、`skl3 SkillConfigPanel`、`skl5 SkillSlotItem`（非旧双槽；旧/工作树/HEAD 均 3/3/5 节点） | 源 XML 未改；旧包对应节点与 HEAD/工作树一致。 | `skl0/skl3 btnBack→mwfiav@Common_Base(xsbz3guo)`；`skl5` 本地无跨包。 | `skl5` 图标由代码按配置动态 URL；其余无新增 `ui://` 字面；无翻译键。 | 工作树 clean；节点身份一致；C3 保留面。 | 未实机验证打开/返回/按钮交互/字体；未执行 V1。 | V1 重发后 V0 确认三组件无漂移；随 `Panel_Skill` 一并 V2 验收；V3 前保留。 | R0。 |
| **跨包间接依赖** `Common_Base (xsbz3guo)` → `Res_Backgrounds (vwuvp1rv)`（非三包发布写域；三包依赖段） | 源：`assets/Common_Base/package.xml`、`assets/Common_Base/LoadingLayer.xml:4,17`；`Content/UI/Common_Base` 现包存在（未在本文四件）；`Common_Base.fui` 依赖段含 `[vwuvp1rv Res_Backgrounds]`。 | 三包直接依赖 `Common_Base`（`Screen_Battle`/`Panel_Weapon`/`Panel_Skill`）；`Common_Base` 的 `LoadingLayer` 以 `ui://vwuvp1rvjtkpb9`、`ui://vwuvp1rvjtkpb2` 使用 `Res_Backgrounds`；`AppContext.cpp:75-79` 常驻加载 `Res_Backgrounds/Res_GeneralIcons/Common_Base`；`StartupController.cpp:104` 检查 `Res_Backgrounds`。 | 间接依赖位于 `Common_Base` XML 的 `ui://` loader，不在三包内；无翻译键；`Res_Backgrounds` 不随三包发布、不跟删。 | `Common_Base.fui` 依赖段实测读取为 `Res_Backgrounds`；`publish.md:20` 明示依赖包纳入源副本/读校验但不跟发；当前 `Common_Base` 未改；D21 保护未匹配项。 | 未验证三包与常驻包实际加载/卸载顺序、冷启动/重进；未发布；`Res_Backgrounds` 纹理解码/缺图未测。 | V1 只发布三个目标包，不重发 `Common_Base/Res_Backgrounds`；V0 核对依赖段与三包输出未改变依赖包；V2 冷启动/加载层/战斗切换/卸包重进实测。 | R0（仅恢复三包产物；不触碰 Common_Base/Res_Backgrounds）。 |
| **动态 URL 资源包** `Res_WeaponIcons (rwpnicon)`、`Res_WeaponSkillIcons (rwpnskil)`、`Res_SkillIcons (nau0xlte)`、`Res_BuffIcons (6boi0z3c)`、`Res_PartnerIcons (prtk9m3q)`（现有包/动态持包消费，非三包删除对象） | `Content/UI` 现包齐全；`Res_WeaponSkillIcons` 源 `assets/Res_WeaponSkillIcons/package.xml` 有 Icons 树；`Res_PartnerIcons` **仅有产物无同名源目录**（D21 保护）。本次不修改这些包。 | `WeaponMainPanel.h:23` 持 `Res_WeaponIcons/Res_WeaponSkillIcons`；`BattleHudPanel.h:53-54` 持 `Res_SkillIcons/Res_WeaponIcons/Res_WeaponSkillIcons/Res_BuffIcons`；`SkillMainPanel.h:21`、`SkillConfigPanel.h:24` 持 `Res_SkillIcons/Res_WeaponSkillIcons`；`HudView.cpp:29-33` 的 `skillIcon` 从 `SkillDef.icon` 取值；各包 ID 在运行代码/配置/UI 源出现。 | 配置动态 URL：`weapon.lua` 732 处 `Res_WeaponIcons` + 488 处 `Res_WeaponSkillIcons`；`skill_leaf.lua` 61 行 `Res_WeaponSkillIcons`（全表 `Res_SkillIcons` 1331 处）；`buff.lua` 1095 处 `Res_BuffIcons`；`Res_PartnerIcons` 配置直命中 0 但 D21 全保留。翻译无（资源包非翻译键）。 | 静态持包清单 + 配置 URL 统计 + D21 保护结论；`Res_PartnerIcons` 无同名源目录是已知 D21 反例；`publish.md`/C3 §6 明示不能只用声明依赖/字面量推断。 | 未做运行期全部图标 URL 解码/缺图/热更/包卸载后释放；未穷尽视图构造的字符串（`HudView`/配置/反射）；未做二进制扫描；`Res_PartnerIcons` 来源与未来消费者未证。 | V0 核对三包不误删/误改这些资源包；V2 实机 Battle HUD/武器面板/技能面板图标加载与卸包重进；V3 前 D21 全部保留，不能因字面量未命中删除。 | 不触碰这些包；若误改，恢复 `Content/UI` 对应产物 SHA 与源（`Res_PartnerIcons` 无源，须先保留原产物备份，禁止手补/镜像删除）。 |
| **翻译键 / i18n** `lang_en.xml`、`settings/i18n.json`、三包源文案 | `AxmolFighter-UI/lang_en.xml`（`e155…`）无 `mipzrni9/wpnk8m2q/skl7n4p2/q0skl/wpn5` 键；`settings/i18n.json`（`e391…`）为 Windows 绝对路径；三包源 XML 无 `mz=`/翻译键属性，旧文案均为字面量；`lang_en.xml` 仅见 CharacterLobby/Common_Base/Screen_Login 条目。 | 共享 `Common_Base` 翻译键存在于 `lang_en.xml`（如 `xsbz3guorrzaah-n1_rrza` 等），三包按钮/窗口间接使用，不得误删/改写；`Content/UI/npc_functions.json` 有“武装升级/武装升星”、`skill_text.json` 有“升级”描述，它们是运行时文本表、非 `lang_en` 键、非三包写域。 | 本地化导出源为 `lang_en.xml`；`i18n.json:5` 指向原 Windows 路径，`publish.md:8` 要求隔离副本改指副本自身 `lang_en.xml`，**切勿改原件或触发本地化导出**。三包旧/新文案为 XML 字面量；无三包翻译键。 | `grep` `lang_en` 对目标包 ID 零命中；源 XML 无 `mz=`；`Client/Source` 无 `lang_en/i18n` 加载逻辑（只有运行时 JSON 文本读取）；`npc_functions.json` 的旧词属 NPC/功能文本，`skill_text.json` 属技能说明，均不在三包内。 | 未触发/未验证本地化导出；`.fui` 内字符串/键未全量解码；旧文本表（`npc_functions.json`、`skill_text.json`）是否需 C3/C4 处理未裁定，本文不主张删除；未实机语言切换（当前无消费者）。 | V1 隔离副本改 i18n 指向副本、不触发导出；发布前后比较 `lang_en.xml/i18n.json/Publish.json` 哈希；V0 核对三包文本不含新增/丢失键；V2 客户端文案验收；V3 不删共享键/文本表。 | `lang_en.xml` `e155…`、`settings/i18n.json` `e391…`、`settings/Publish.json` `ff74…` 原件不改；R0。 |

---

## 3. 保护边界与当前禁止动作（B-2 冻结）

- **D21 全保留：** `Screen_Launch`、`Res_WeaponSkillIcons`、`Res_PartnerIcons` 及所有未匹配 UI 条目全部保留；不得以静态字面量未命中、`grep` 无引用或包内资源无同名源目录为由删除。`Content/UI` 现有 33 个顶层条目 vs `AxmolFighter-UI/assets` 21 个包目录，多出的 JSON/PNG/`Res_PartnerIcons` 必须保留。
- **三包写域边界：** 只允许未来在 C3 发布门禁内定向 `Screen_Battle`、`Panel_Weapon`、`Panel_Skill` 源包、相关翻译和对应 `Content/UI` 产物；`Common_Base`、`Res_Backgrounds`、`Res_*` 依赖/动态包不跟发；不得镜像同步或清理 `Content/UI`。
- **禁止动作（当前）：** 不删 `AxmolFighter-UI` 三包源、不删 `Content/UI` 三包产物、不删除/手补二进制节点、不改 `lang_en.xml/i18n` 原件、不运行 FairyGUI 发布（尤其不以原工程直接传 `-b` 或 `-o` 裸跑）、不提交 C4 清理批。
- **发布属于 C3 Gate/UI 阻断：** 本表所有 V1/V2 是 C3 的 UI 发布与实机验收前置，不代表当前 C4 授权；C3 Gate 1 未通过（含召唤链暂缓、旧身份/反射/232/233/Watch/GhostColor 原子拆除 oracle 阻断、snapshot/replay 中间契约、WeaponSkill 新基线、双端回归、用户正式实测与归档提交），C4 Gate 0 仍 BLOCKED。
- **回退规则：** 任何将来发布/批次以批前干净提交与产物摘要为唯一锚点；失败或范围外变更（无关 atlas/文件/依赖）立即停合，整体恢复精确产物字节，禁止半迁移或手补二进制成为权威源。本文本身为只读新增文档，无产品回退需求。

---

## 4. 未证边界汇总（本文未执行项）

1. **未运行 FairyGUI 6.1.4 发布、未重发任何包、未创建隔离副本输出；** `publish.md` 的旧基线 32/188 只适用于旧发布包/旧 HEAD，不适用于当前 UI 工作树。
2. **未在引擎/客户端加载三包：** 旧包缺新节点、新包节点顺序/类型/关系/坐标/尺寸/关联/图集/sprite 属性、真实加载失败表现、安全区、输入、触控、解码、app/test 打包均未实证。
3. **旧包属性级证据有限：** `publish.md` 的离线模板只核 `(id,name,src,pkg)` 身份顺序和节点数；本文对旧 `.fui` 的文本/URL/几何等属性依据 HEAD XML 与身份一致推断，未独立逐属性解码 `.fui`。
4. **动态 URL 未实解码：** `Res_WeaponIcons`、`Res_WeaponSkillIcons`、`Res_SkillIcons`、`Res_BuffIcons` 的配置/持包静态证据充分，但所有运行期 URL 的拼装、缺图、卸载、重入未实测；`Res_PartnerIcons` 仅有产物无源目录、配置无非直接命中，D21 保护不等于已证明无消费者。
5. **翻译/i18n 未触发导出：** 三包无 `lang_en` 键、旧文案为字面量；但未验证本地化导出实际行为与二进制字符串全集；`npc_functions.json`/`skill_text.json` 中的旧词属另行边界，不属本表写域。
6. **未支付 C3/C4 门禁：** C3 Gate 1 未通过、工作树未归档提交、Oracle 对 C4 Gate 0/B-1 仍阻断；本文所有“后续验证”均为预案，不构成发布、删除或提交授权。

---

## 5. 本次只读扫描范围

- **源工程：** `AxmolFighter-UI/assets`（21 个 `package.xml`、`Panel_Weapon/WeaponMainPanel` 与 `Panel_Skill/SkillMainPanel` 相关 XML、`Screen_Battle` 相关 XML）、`AxmolFighter-UI/settings/Publish.json`、`settings/i18n.json`、`lang_en.xml`、`ui.fairy`，含 `git status`/`git diff`/`git show HEAD` 的旧/新差异；未写源工程。
- **发布产物：** `AxmolFighter-Client/Content/UI` 三包 `.fui` 及 `Screen_Battle_atlas0.png`；用 `publish.md` 的只读内存解析口读取 FGUI v7 包头、组件/节点身份、包 ID/依赖段，并统计工作树/HEAD/旧包组件与节点数；未写 `Content/UI`。
- **跨包与包内引用：** 全 UI 源 XML 扫描 `pkg=`/`src=`（重点 `wpn5`、`q0skl`、`s9pad`、`e2abg`、`rrzaah`、`mwfiav`、`rrzaaj`、`mipzrni9`、`wpnk8m2q`、`skl7n4p2`、`xsbz3guo`）及 `package.xml` 组件清单；读取 `LoadingLayer.xml`、`SkillItem.xml`、`BattleHudPanel.xml`、`WeaponMainPanelContainer.xml` 等完整节点。
- **运行期消费者旁证：** `AxmolFighter-Client/Source/ui`、`Source/AppContext.cpp`、`Source/mugen/sim/view/HudView.cpp`、`Source/mugen/conf/tables`、`Source/ui/input` 等的只读 `grep`/片段读取（旧节点名、新节点名、`getPackages`、`getChild`、`ui://`、持包/图标 URL）；`AxmolFighter-Config/table/{weapon,skill_leaf,buff,armament}.lua` 的 `ui://Res_*` 动态 URL 计数。
- **翻译/文本：** `lang_en.xml` 对 `mipzrni9/wpnk8m2q/skl7n4p2/q0skl/wpn5` 的全部键命中检查（0 命中）；三包源 XML 的 `mz=`/翻译属性检查（0 命中）；`Content/UI/npc_functions.json`、`skill_text.json` 的旧词命中定位（仅属边界说明，未修改）。
- **明确未包含：** 未运行 FairyGUI 6.1.4 或任何编辑器、未创建临时目录/副本、未发布/重签/本地化导出、未修改 `Content/UI` 或 `AxmolFighter-UI`、未构建客户端、未做二进制全量字符串/运行期加载/实机/翻译导出/图集解码测试；`AxmolFighter-Client/Content` 中与本任务无关的 `mugen/config/config.bin`、`lower_report.txt` 脏项仅记录、未触碰。
