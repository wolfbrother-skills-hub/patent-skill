---
name: patent-disclosure-skill
description: "中国专利技能：挖掘专利点并撰写发明专利交底书；规划保护型1+N专利布局；将已有交底改写为申请文件四件套；规划发明母案与分案并核对原始披露；依据发明人材料衔接交底与申请；点名时把申请文件合并成文风，并按案件蒸馏权要选择思路，写交底或申请时可参考蒸馏结果；按著录项目检索公布公告，点名海外时检索美欧日韩等海外专利；解读中国及海外专利文献；基于已入库解读生成专利地图；对照审查政策撰写简报；辅助审查意见答复；编制权利要求对照表底稿（不构成法律意见）。| China patents: mine patent points and draft invention patent disclosures; plan protective 1+N patent layouts; convert an existing disclosure into application documents; plan invention divisionals and check original disclosure; sequence disclosure and application from inventor materials; on request, merge drafting style from application documents and split claim-selection playbooks by case, then apply them when drafting disclosures or applications; search CNIPA bibliographic records, and overseas patents via Google Patents on request; interpret Chinese and overseas patent documents; generate a patent map from an interpreted vault; prepare examination-policy briefs; assist office-action responses; and prepare claim-chart worksheets (not legal opinions)."
version: "5.8.0"
user-invocable: true
argument-hint: "[可选：项目路径 / 交底书 / 申请底稿 / 发明分案 / 交底申请一起做 / 院内专利工具 / 专利蒸馏 / 专利检索 / 专利号或 PDF / 专利地图 / 专利布局 / 专利围栏 / 政策简报 / 审查答复 / 对照表]"
allowed-tools: Read, Write, Edit, Grep, Glob, WebSearch, Bash
---

# 中国专利技能

按用户意图 `Read` 对应入口的 `SKILL.md`，再按该流程执行。**先查「路由判定表」定去向，再看「通则」。**

## 能力总览

| 能力 | 做什么 | 入口 |
|------|--------|------|
| **交底** | 发明专利点挖掘 → 查新 → 成稿 → 迭代 | `skills/patent-disclosure/SKILL.md` |
| **专利布局** | 保护型 1+N：分解 → 突围 → 功效矩阵 → 立项，出单文件页面；确认后分件派工交底（须点名） | `skills/patent-layout/SKILL.md` |
| **申请文件** | 已有交底 → 权要 / 说明书 / 摘要 / 附图；发明母案与分案规划、原始披露核对 | `skills/patent-application/SKILL.md` |
| **案卷** | 按发明人/工程师给的材料一趟写出交底书和申请文件 | `skills/patent-docket/SKILL.md` |
| **专利蒸馏** | 申请文件合并成文风；思路按案件从交底与权要对照抽出 | `skills/patent-distill/SKILL.md` |
| **检索** | 公布站高级查询（发明人/申请人/分类号/名称/摘要等）；单图或权要可先抽关键字再查；点名海外时用 Google Patents 查美欧日韩等 | `skills/patent-search/SKILL.md` |
| **院内专利工具** | 从 CRP 进入知识产权管理服务平台；以智慧芽数据库为主要检索入口，Eureka AI 查新和交底书撰写为可选补充 | `skills/patent-caict-tools/SKILL.md` |
| **解读** | 公开号（中国或海外）/ PDF / 全文 → 通俗笔记 + 图谱 | `skills/patent-reader/SKILL.md` |
| **对照表** | 独权特征 vs 对比文件 / 产品 / 标准，逐格证据与强弱（须点名；底稿，非法律意见） | `skills/patent-chart/SKILL.md` |
| **专利地图** | 已解读入库的案例摊成五种图（语义地形） | `skills/patent-map/SKILL.md` |
| **审查答复** | 审查意见问答与草稿；库薄时引导案例入库 | `skills/patent-oa/SKILL.md` |
| **政策简报** | 对照国知局口径，说明对交底写法/本稿的影响；改技能仅为旁路 | `skills/patent-exam-policy/SKILL.md` |

## 路由判定表

「**须点名**」= 只有用户明确说出该行触发词才进入，**禁止**由写交底或读专利自动进入。

| 用户这样说 | 前置门禁（不满足就停下说明） | 进入 | 明确不要做 |
|------------|------------------------------|------|------------|
| 发明专利挖掘、交底书、交底查新；`/patent-disclosure`、`/交底书` | 仅撰写发明专利材料 | 交底包 | 查新不进入检索包 |
| 专利布局、专利围栏、族树、保护型1+N、做围栏、`/patent-layout` — **须点名** | 须有核心件：定稿交底、草稿+材料、申请文件（权要+说明书）、或已公开/授权专利（公开号/PDF）。四种皆可；没有则停，说明先写交底或先读专利 | 布局包 | 不进专利地图。未确认立项，不分件写多篇。不自动写交底正文 |
| 发明分案（含上下文中的「先做分案一」）、母案与分案规划、分案原始披露核验 — **须点名** | 规划可先列材料缺口；分案四件套须同案交底目录并先核验原始申请 | 先走申请文件包 `prompts/divisional.md`；仅写交底时再转发明交底 | 只撰写点名的案件；缺原始支持先交规划或核对稿 |
| 申请文件、申请底稿、申报材料；`/申请底稿`、`/patent-apply` — **须点名** | **须指定发明交底目录**；缺交底书则停，引导先补交底 | 申请文件包 | — |
| 交底申请一起做、从零出交底和申请、一条龙、帮写交底再出申请、按清单改、会稿、案卷；`/patent-docket` — **须点名** | 状态写 `outputs/docket/`；清单缺口最多来回三轮，缺事实问人、不编 | 案卷包（再由它 `Read` 交底或申请入口） | 只写交底，或只出四件套时，不进案卷 |
| 专利蒸馏、蒸文风、蒸思路；`/专利蒸馏`、`/patent-distill` — **须点名** | 须有本地交底、申请文件或公开全文；只有公开号则停 | 蒸馏包 | 不把推测写成可调用策略 |
| 按著录字段查公布公告、个人公开清单、以图或权要生成检索式；`/patent-search` | 无 | 检索包 | 结果不写成交底查新 |
| 院内专利工具、CRP 的智慧芽/AI 查新/AI 交底书、通过单位平台辅助检索或撰写；`/patent-caict-tools` | 需有单位平台访问权限；用户自行完成登录。除本用户已明确的数据库优先偏好外，须点名 | 院内专利工具包 | Eureka AI 查新与 AI 交底书不作为必经步骤；额度耗尽时不反复尝试 |
| 海外检索、查美国 / 欧洲 / 日本 / 韩国专利、PCT 检索、「包含某国」— **须点名** | 没提国家时走公布站 | 检索包海外旁路 | 不进交底查新；限流即停，不重试 |
| 读专利、给出公开号（含海外号）或 PDF 且目标是「读懂」；`/patent-read`、`/读专利` | 无 | 解读包（**优先**） | 不跑交底成文，不自动进对照表；海外号不顺带做海外检索 |
| 对照表、claim chart、无效对照、FTO 初筛、侵权对照；`/patent-chart` — **须点名** | 左列须有公开号 / PDF / 权要 / `claim_features.json` / 交底 5.1；缺特征清单则派解读包 | 对照表包 | 不出法律意见 |
| 专利地图、案例地图；`/专利地图`、`/patent-map` — **须点名** | 需已有解读入库的 vault | 专利地图包 | 不因读专利或写交底进入 |
| 审查意见、OA、案例入库；`/oa` — **须点名** | 库薄时先引导入库 | 审查答复包 | — |
| 政策简报、政策雷达；`/政策简报`、`/patent-brief`、`/patent-exam-policy`；「技能进化 / `/patent-evolve`」同一入口 — **须点名** | 无 | 政策简报包 | 无点名不改技能文件 |

## 组合路由

一次请求要依次进入多个包时查本表。经本表进入的包视为已点名；中间步骤的包不单独出「交付后请确认」，由最后一个包收尾。没命中本表时按「路由判定表」单包进入。

| 场景 | 用户这样说 | 前置判定 | 依次进入 | 明确不要做 |
|------|------------|----------|----------|------------|
| 参考写作 | 写交底或申请，并「参考 / 按 / 仿照」某些专利或蒸馏档的写法、文风、思路 | 已是蒸馏档则直接写作；本地申请文件或公开全文先过写作门禁再蒸馏；只有公开号或只是本案技术材料则不蒸馏；交底里分不清是学写法还是当现有技术，问一句 | 蒸馏包（需要时，校验到 `DISTILL_OK`）→ 写作包，按其 `prompts/distill_ref.md` 读取 | 不从蒸馏档取技术事实；没提参考不主动找蒸馏档 |
| 布局读入专利 | 专利布局，且核心件是公开号 / 专利 PDF / 本地专利全文 | 须点名布局；已有同号 `claim_features.json` 且未要求重读则跳过解读 | 解读包（布局派工：只要 `claim_features.json` + 通俗笔记）→ 布局包 | 不入库、不做图谱、不写交底正文；不凭公开号猜权要；Word 交底由布局包自转 md，不进交底包重写成文 |

## 通则

- **工具归属**：正式发明交底书复制交底包内置的 DOCX 模板，并用 `fill_disclosure_template.py` 填写原有表格，默认生成 Word 原生黑白线框附图，再按交底包要求导出页面截图检查；旧 Markdown 转 Word 工具不用于交底成稿。申请文件包也须分别复制其四项 DOCX 模板后填写，并运行内容深度检查，不能以数千字的流程概要充作申请文件。线稿、CAD 和检索工具仍在交底包；解读填表用解读包 `prompts/fill_`*。布局把用户交底 Word 转 md 用布局包 `import_core_docx.py`，不要丢回交底包重写成文。
- **脚本归属**：只用当前子技能自己的 `tools/`。同一能力已有本包副本时，跑本包这一份。
- **可见浏览器协作**：需要人工核验检索页面、处理可见网页交互或让用户参与浏览器操作，且宿主已安装 `playwright-persistent-chrome` skill 时，先读取该 skill 的 `SKILL.md` 并按其浏览器流程执行。它提供 Node.js 浏览器交互；本仓 Python 爬虫、Mermaid 出图及 Python 单测仍使用 `requirements.txt` 中的 Python `playwright`，两者不共用运行时。
- **本用户的院内检索偏好**：今后准备专利材料、需要核查现有技术时，优先使用 `patent-caict-tools` 的智慧芽专利数据库流程。Eureka AI 查新和 AI 交底书撰写只作补充；其中一项额度耗尽就跳过该项，两项均耗尽时院内网页服务只用数据库，交底与申请材料继续按本技能的本地写作流程完成。无需为每次数据库检索重新询问是否使用院内入口；登录和人工验证仍由用户在可见浏览器完成。
- **调度视同点名**：由案卷调度申请文件视为已点名申请文件，**仍须**有交底目录。由对照表派解读 / 检索、由布局派解读、由布局确认后派交底视为已点名该包。经「组合路由」进入的包视为已点名。
- **子技能封面**：各 `skills/*/SKILL.md` 统一六段：用途 / 何时用 / 输入 / 步骤 / 护栏 / 产出物。细则仍 `Read` 该包 `prompts/`。根文件只做路由，不套这六段。
- **交付末块**：各子技能交付回复末块标题统一为 **交付后请确认**；跨包口令以上表为准，交底**不得**在此节把申请、案卷、专利地图、对照表列为下一步。**例外**：交底首篇定稿后可在末块提示可做专利布局，须用户再说触发词才进入布局包。检索与专利地图可不设此节。

## 能力自述（用户问「你能做什么 / 还能做什么」时）

按**能力总览**复述 12 项，每项一句并给出触发说法；说明**申请文件 / 案卷 / 专利蒸馏 / 专利地图 / 专利布局 / 审查答复 / 政策简报 / 对照表 / 海外检索须点名**才会进入。院内专利工具通常须点名，但本用户已指定在准备专利材料时优先用智慧芽专利数据库核查现有技术；Eureka 两项仍为可选补充。本节只用能力总览，不用交底的「交付后请确认」。

## 目录

```
SKILL.md                         # 本文件：子技能路由入口
skills/patent-disclosure/        # 交底（含填表/线稿/CAD/公式/docx）
skills/patent-caict-tools/       # 院内网页工具：数据库优先；Eureka AI 服务按需补充
skills/patent-layout/            # 专利布局（须显式；保护型 1+N）
skills/patent-application/       # 申请文件四件套（须显式；须指定交底目录）
skills/patent-docket/            # 案卷：交底到申请一趟串起来（须显式）
skills/patent-distill/           # 专利蒸馏：文风与权要选择思路（须显式）
skills/patent-search/            # 著录检索
skills/patent-reader/            # 解读
skills/patent-chart/             # 对照表（须显式）
skills/patent-map/               # 专利地图（须显式；读 vault，本机页面）
skills/patent-oa/                # 审查答复
skills/patent-exam-policy/        # 政策简报（技能进化为旁路）
```

## 环境与约定

- **默认语言**：面向用户的检索清单、交底书、申请文件、案卷 TRACKER、解读和审查答复用简体中文；脚本机读前缀与 JSON 字段名保持稳定。
- **材料撰写范围**：交底、申请文件、案卷及专利布局仅生成发明专利材料。检索、解读和对照仍可读取其他专利类型的公开文献作为现有技术。
- **脚本路径**：相对本技能仓库根（本文件所在目录）。整仓：`python skills/patent-disclosure/tools/…`。当前工作区不是本仓库时，把技能安装目录接到命令前面。单独拷走某一子包时，该包内用 `python tools/…`。路径只写仓库相对路径。
- **用户产出**：只写当前工作区 `outputs/`（解读 `outputs/patent_reader/`，检索 `outputs/patent-search/`，对照表 `outputs/patent-chart/`，政策 `outputs/exam-policy/`，审查答复 `outputs/oa/`，申请文件 `outputs/patent-application/`，案卷 `outputs/docket/`，专利蒸馏 `outputs/patent-distill/`，专利布局 `outputs/{案件}/fence/`）。调用脚本时 cwd 用工作区根；`-o` / `-w` 用上述相对路径。

## 执行前核对

```
□ 已 Read 对应 skills/*/SKILL.md，未把本文件当成交底或申请正文
□ 去向以「路由判定表」为准；须点名的包，用户没点名就停
□ 一次请求涉及多个包时，先查「组合路由」
□ 脚本只用当前子技能自己的 tools/（见「通则」）
□ 交付回复末块标题为「交付后请确认」
```
