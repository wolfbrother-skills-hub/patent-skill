# 交底书模板栏目对照

本文件只说明**填什么**。交付文件的表格与字体直接来自 [`技术交底书模板.docx`](../../assets/技术交底书模板.docx)，不得从本文件重建版式。

| 模板位置 | JSON 字段 | 内容要点 |
| --- | --- | --- |
| 发明名称 | `invention_name` | 与文件名、摘要和保护点一致；写具体技术对象与方法。 |
| 中英文关键词 | `keywords_zh`、`keywords_en` | 各取能反映技术对象和核心手段的词。 |
| 相关技术检索结果三栏 | `references_papers`、`references_patents`、`references_open_source` | 分别填写可核查的题名、作者或公开号、日期和出处；没有则写“无”。背景中出现的关键专利也应填到相应栏。 |
| 摘要、代表性附图 | `abstract`、`native_figures.representative` | 用短段落概述场景、问题、方案和效果；代表图默认由 2～5 个可编辑线框组成。 |
| 技术领域 | `technical_field` | 写技术领域，不只写产品宣传名称。 |
| 背景技术 | `background` | 最接近技术、公开出处、实际处理过程和具体不足；不把对比文件的内容当成本案实施方式。 |
| 要解决的技术问题和有益效果 | `problem_and_effects` | 问题、关键处理机制及其实际带来的技术效果相互对应。 |
| 所有的实施方式 | `embodiments` | 模块职责、接口或数据、逐步流程、主例、异常例、参数与恢复方式。 |
| 可替代的技术方案 | `alternatives` | 替代实现及优缺点；确无则写“无”。 |
| 附图及附图说明 | `figures_text`、`native_figures.diagrams` | 图号、步骤或部件标记与实施方式对应；默认以 Word 原生黑白线框图填入原有附图单元格。 |
| 着重保护的技术创新点 | `protection_points` | 必要特征、协同效果和优选特征。 |

发明人及技术问题联系人字段在模板中已有默认值，脚本允许用 `inventor_name`、`inventor_mobile`、`inventor_landline`、`inventor_email`、`contact_name`、`contact_mobile`、`contact_landline`、`contact_email` 覆盖。填写结果必须回读 DOCX 检查，不因脚本运行成功就推断内容足够或版式正确。

`native_figures` 包含 `representative` 和 `diagrams`。每个 `diagrams` 项给出 `caption`、`layout`、`steps`；`layout` 可取 `snake`（6 步折返）、`horizontal`（2～3 步）或 `vertical`（2～5 步）。步骤数量按案件选择，不为凑图而硬拆。默认代表图框宽 2.45 英寸、正文框宽 1.56 英寸、箭头列宽 0.39 英寸；截图发现过宽或间距过大时，可分别用 `representative_width`、图内 `box_width` 和 `gap_width` 微调。框线与文字均为黑色，不设置填充色和背景色；有连接方向时保留箭头。旧稿的 `representative_image` / `figure_images` 仍可读取，但不作为新交底书默认方式。

在先技术的比较应保留证据层级：题名用于初筛，摘要用于理解方案，权利要求和说明书用于核对具体特征。若核心区别仍待全文复核，交底可以成文，但交付说明要明确这一缺口，不能据题名直接宣称新颖性或创造性。
