---
name: patent-application
description: "申请文件：把已有交底写成权利要求书、说明书、摘要与说明书附图；规划发明母案与分案并核对原始披露。四件套须指定交底目录。内容争议写入问题清单，交付后请确认须摘要清单。申请文件直接放在案件目录，修订由 Git 跟踪。须显式触发。"
user-invocable: false
---

# 申请文件

## 用途

把已有交底写成权利要求书、说明书、摘要与说明书附图（四件套：Markdown + Word + 黑白图）。Word 必须从本包集成的四份 DOCX 模板复制后填写；不得以空白 Word 或 Markdown 默认样式直接生成。内容歧义不阻塞主文件，缺口写入问题清单。

## 何时用

须用户点名（申请文件 / 申请底稿 / 申报材料 / 权利要求书 / `/申请底稿` / `/patent-apply`，或发明母案与分案的规划、撰写或核验）。写四件套须**指定交底材料目录**。案卷会稿调度本包时视为已点名，仍须有交底目录。

## 输入

四件套使用同案交底目录中的 `技术交底书-{案件名}.docx` 及其附图；旧案的时间戳 `.md` / `.docx` 仍可读。发明人/申请人未填只记清单，不终止、不挡案卷轮次。发明分案的补充材料见 `prompts/divisional.md`。

可选：用户点名的蒸馏档（文风与权要切法），按 `prompts/distill_ref.md` 读取，只辅助写法，不提供事实。

## 步骤

1. **`Read`** `prompts/guardrails.md` → `intake.md`。发明分案按 `divisional.md` 决定本轮交付。只交规划或核对稿时：写完 `分案核对稿.md` 后跑 `emit_divisional_html.py --dir <产出目录>`，见到 `DIVISIONAL_HTML` 再结束。Agent 不读、不回写 HTML。只写交底时转发明交底流程。
2. 已有申请产出上改稿（未要求整案重写）：**`Read`** `iteration_context.md`；若为发明分案，按 `divisional.md` 核对本轮改动，支持不足时仅交核对稿并出 HTML。材料支持改动时按 `iteration.md` 更新同一目录（有蒸馏参考同样先按 `distill_ref.md` 读取），到此结束
3. 跑 `tools/material_gate.py --case-dir <交底目录>`；退出码 2 则停。若选中 DOCX，先用本包 `tools/extract_disclosure_docx.py --input <交底DOCX> --output-dir <申请产出目录>/交底导入` 提取 UTF-8 过程稿；交底中的 Word 原生线框图会提取为可读的节点结构，旧版嵌入图片会另存，再读取过程稿。有蒸馏参考则接着 **`Read`** `prompts/distill_ref.md`，跑 `tools/distill_ref.py` 并逐条适配
4. **`Read`** `references/application_depth_guide.md` 和 `references/application_page_targets.md`，建立技术事实台账和权项支撑矩阵；不得只把交底的六步流程压缩重排。`claim_strategy.md` → `claims_builder.md` → `figure_plan.md` → `figures.md` → `specification_builder.md` → `numeral_register.md` → `consistency.md`。
5. 跑 `tools/audit_application_depth.py --dir <产出目录>`。低于披露深度门槛则继续从交底、代码、设计及可复核的技术事实展开；合理短案须有具体的 `application_depth_exception.md`。按 `references/editable_word_math.md` 逐一判断英文记号与公式写法，再按 `templates/README.md` 选择模板，调用 `tools/emit_application_docx.py --dir <产出目录>`：脚本逐件先复制模板，再写标题、正文、表和图。**必须确认 `APPLICATION_DOCX: ok=1 written=4 failed=0`**，失败时旧 DOCX 可能仍在目录，不能交付。随后跑 `tools/audit_application_math.py --dir <产出目录> --all-candidates`，逐项审查 `REVIEW` 记号并确认 `APPLICATION_MATH: ok=1`；再跑 `tools/audit_application_format.py --dir <产出目录>` 和 `tools/audit_application_pages.py --dir <产出目录>`。任一项不合要求时修订后重出并重检。
6. **`Read`** `issues.md`，写 `问题清单.md`（不入正式文件），并在**同一条交付回复**末块 **`## 交付后请确认`** 给出路径、摘要条目、请用户先看清单。

整仓路径：`python skills/patent-application/tools/…`。

```bash
python skills/patent-application/tools/emit_divisional_html.py --dir outputs/patent-application/{案件标识}
```

## 护栏

- 细则 `prompts/guardrails.md`。Word 与附图脚本只用本包 `tools/`。默认模板为 `caict-20261218-kaiti`；两份参考递交稿的字体不同，整案只使用一个模板配置。若用户明确要求另一份参考稿格式，传 `--template-profile caict-20261218-songti`。
- 蒸馏档与交底或本包规定冲突时，以交底和本包为准，跳过该条并在交付里说明。
- Agent 不读、不回写分案核对 HTML；写作包只读 Markdown。四件套与问题清单不另出 HTML。
- 四项申请材料按用户参考稿的 Word 实际分页验收：摘要正文 1 页加摘要附图 1 页，权要 4 页，说明书 25–35 页，说明书附图 3–5 页。不得靠空话或调整字体凑页数；详见 `references/application_page_targets.md`。

## 产出物

`outputs/patent-application/{案件标识}/`（已有项目可直接使用该案的 `申请文件/`）：发明申请四件套（Markdown + Word + 黑白图）+ 旁路 `问题清单.md`。直接放在该目录，不创建日期子目录；修订由 Git 跟踪。对话末块标题 **交付后请确认**。

说明书内容量和可实施细节应达到 `references/application_depth_guide.md` 的交付门槛；`audit_claims.py` 和 `check_support.py` 的结构通过不能替代该门槛。

发明分案按 `prompts/divisional.md` 先交规划或核对结果，再按用户要求及材料情况进入四件套。写了 `分案核对稿.md` 时另有 **`分案核对-*.html`**（给人看；单文件）。Agent 不读 HTML。
