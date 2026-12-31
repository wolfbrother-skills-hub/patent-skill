---
name: patent-disclosure
description: "中国发明专利交底书：专利点挖掘、轻量查新与成文。"
user-invocable: false
---

# 交底书编写

## 用途

挖专利点、轻量查新、撰写发明专利交底书。分步指令在本包 **`prompts/`**。

## 何时用

用户说发明专利挖掘、交底书、交底查新，或 `/patent-disclosure`、`/交底书`。本包只撰写发明专利材料。
「专利布局 / 专利围栏 / 族树 / 做围栏」不走本包，由根路由进入布局包。不要因写申请、读专利、对照表、做布局自动进入。

## 输入

发明人材料、项目目录、可选 `.tex`；联系人在 `prompts/intake.md` 收敛，不全可推断并注明假设。交底查新默认使用 `--type all` 覆盖相关现有技术；模板填表、线稿、CAD、公式核查和 PDF 读取使用本包 `tools/`。

可选：用户点名的蒸馏档，按 `prompts/distill_ref.md` 读取第五、六章的切法，不提供事实。

## 步骤

| 步骤 | 文件 |
|------|------|
| Step 1 | `prompts/intake.md` |
| Step 2 | `prompts/project_scan.md`；有 `.tex` 再 `Read prompts/tex_scan.md` |
| Step 3–4 | `prompts/invention/patent_points_analyzer.md` 挖点 |
| 附图 | 按发明案需要使用 `image_gen.md`、`fill_structure_schema.md` 与结构线稿工具；用户指定外部生图时再 `Read prompts/image_gen_ext.md` |
| Step 5 | `prompts/prior_art_search.md`（轻量查新，LLM 摘要精排）。有专利 MCP 则走 A0 并 `Read prompts/patent_mcp.md`，跳过公布站；否则 3～4 个手段短语、一词一页 |
| Step 5.5 | 同文件「**D1 锁定与区别特征 Fk**」：主比对钉一篇最接近 + 逐特征表（可 D2 补行）+ **三态门禁**，落 `查新与区别定位_*.md`。三态都进 Step 6/7；**不过**仍成文但创造性降级 |
| 旁路 · 蒸馏参考 | 用户点名蒸馏档，或经根路由「组合路由」带来档案路径时，Step 5.5 之后 `prompts/distill_ref.md`；没有则跳过 |
| Step 6 | `prompts/disclosure_preview.md`：**默认不等人**，直接 Step 7。仅用户点名「预览 / 先看方向 / 确认后再写」才停。方向摘要写入定稿回复、**交付后请确认**之前 |
| Step 7 | `prompts/invention/disclosure_builder.md` + `template_reference.md` |
| Step 8 | `prompts/disclosure_self_check.md` |
| 迭代 | `iteration_context.md` / `merger.md` / `correction_handler.md` |
| 交付对话 | 定稿回复末块 `prompts/delivery_confirm.md`（标题固定 **交付后请确认**；首篇可提示专利布局口令，不进入布局流程） |

查新：`prompts/prior_art_search.md`。有专利 MCP 则走 A0、按 `prompts/patent_mcp.md` 检索并跳过公布站；否则脚本 `tools/crawl/cnipa_epub_search.py`（整仓路径 `skills/patent-disclosure/tools/crawl/cnipa_epub_search.py`）。

## 护栏

- 细则在各步 prompt。
- 禁止假 D1，禁止空喊创新性强。未披露部件写入 `uncertain`，不进入权要或说明书。
- 蒸馏档与删除测试或本包规定冲突时，以本案为准，跳过该条并在交付里说明。
- 用户点名专利布局时停本包，由根路由进入布局包；本包交付末块只提示口令，不跑分解或分件。

## 产出物

按内置 `assets/技术交底书模板.docx` 填写的 `技术交底书-{案件名}.docx`，查新与区别定位过程稿，可选附图源文件。正式交底书用 `tools/fill_disclosure_template.py` 复制模板并填写原有表格；默认在附图单元格绘制 Word 原生黑白线框图，不用 Markdown 转 Word 生成。生成后按 `prompts/disclosure_self_check.md` 导出逐页截图并目视检查图的比例和分页。修订时旧版备份到案件目录 `versions/`。对话末块标题 **交付后请确认**。
