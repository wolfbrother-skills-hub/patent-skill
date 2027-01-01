# 申请文件工具

| 脚本 | 前缀 | 退出码 |
|------|------|--------|
| `material_gate.py` | `APPLICATION_GATE:` | 0 齐全；2 缺材料；1 用法错误 |
| `audit_claims.py` | `APPLICATION_CLAIMS:` | 0 无 ERROR；1 有 ERROR |
| `plan_figures.py` | `APPLICATION_FIG_PLAN:` | 0 无 ERROR；1 有 ERROR |
| `check_numeral_register.py` | `APPLICATION_NUMERALS:` | 0 无 ERROR；1 有 ERROR |
| `render_invention_figures.py` | `APPLICATION_FIG:` | 0 已出 SVG；PNG 失败不单独当致命（看 png_fail） |
| `check_support.py` | `APPLICATION_SUPPORT:` | 0 无 ERROR；1 有 ERROR |
| `audit_application_depth.py` | `APPLICATION_DEPTH:` | 0 通过内容量复核；1 未达复核门槛，需展开或提供具体短案说明 |
| `audit_application_format.py` | `APPLICATION_FORMAT:` | 0 四份 Word 页面与段落格式同所选模板；1 有差异 |
| `audit_application_pages.py` | `APPLICATION_PAGES:` | 0 四份 Word 的实际分页符合参考范围，且摘要嵌图独占第二页；1 不符合或 Word 排版引擎不可用 |
| `audit_application_math.py` | `APPLICATION_MATH:` / `REVIEW` | 0 四份源稿公式与 Word 原生公式数量相符、无拆开的表达或普通正文公式源残留；1 有结构错误。`REVIEW` 英文记号须逐项人工分类 |
| `compose_application_figure.py` | `APPLICATION_FIG:` | 0 已出 SVG（PNG 看 png=）；仅用于发明案点名结构图 |
| `iteration_dialog_log.py` | `LOG_FILE=` | 0 已追加 |
| `distill_ref.py` | `DISTILL_REF:` / `DISTILL_REF_STYLE:` / `DISTILL_REF_CASE:` / `DISTILL_REF_APPLY:` / `DISTILL_REF_BLOCK:` / `DISTILL_REF_SKIP:` / `DISTILL_REF_SUMMARY:` | 0 筛选完成（找不到或不适用只记 skip，不挡写作）；用法错误为 2 |
| `emit_application_docx.py` | `DOCX:` / `APPLICATION_DOCX:` / `LATEX_DELIM:` | 逐项复制所选 DOCX 模板并填写；0 四项全部写出；任一 Markdown 缺失或公式/附图写入失败则退出码 1 |
| `build_caict_templates.py` | `templates=` | 仅在更新参考版式时，从用户提供的两份递交稿重建无案件内容的模板 |
| `emit_divisional_html.py` | `DIVISIONAL_HTML:` / `DIVISIONAL_HTML_ERROR:` | 0 已出单文件页；2 无核对稿、解析失败或 JS 语法检查不过 |

```bash
python skills/patent-application/tools/material_gate.py --case-dir outputs/{案件}
python skills/patent-application/tools/render_invention_figures.py \
  --plan outputs/patent-application/{案}/figures/invention_figures.yaml \
  --out-dir outputs/patent-application/{案}/figures
python skills/patent-application/tools/audit_claims.py outputs/patent-application/{案}/权利要求书.md
python skills/patent-application/tools/plan_figures.py \
  --claims outputs/patent-application/{案}/权利要求书.md \
  --out outputs/patent-application/{案}/figures/figure_plan.yaml
python skills/patent-application/tools/check_support.py --dir outputs/patent-application/{案}
python skills/patent-application/tools/audit_application_depth.py --dir outputs/patent-application/{案}
python skills/patent-application/tools/emit_application_docx.py --dir outputs/patent-application/{案}
python skills/patent-application/tools/audit_application_math.py --dir outputs/patent-application/{案} --all-candidates
python skills/patent-application/tools/audit_application_format.py --dir outputs/patent-application/{案}
python skills/patent-application/tools/audit_application_pages.py --dir outputs/patent-application/{案}
python skills/patent-application/tools/compose_application_figure.py \
  --source <线稿或场景图> --fig 3 --out-dir outputs/patent-application/{案}/figures
  --case-dir outputs/{案件} \
  --out outputs/patent-application/{案}/视图检查清单.md
# 需与另一份递交稿的宋体版式一致时，加 --template-profile caict-20261218-songti
python skills/patent-application/tools/emit_divisional_html.py --dir outputs/patent-application/{案}
```

`emit_divisional_html.py` 读同目录 `分案核对稿.md`，用本文件 `view_dict()` 把界面文案写进单文件 HTML。页面打开后不联网；生成时默认请求一次 GitHub 把 star / fork 数写进文件，离线加 `--offline`。Agent 不读 HTML。

四件套交付前须看到 `APPLICATION_DOCX: ok=1 written=4 failed=0`，再运行格式和页数检查。生成失败时原有 DOCX 可能留在目录，不得将其当作本轮输出。

宣传语词库：`references/promo_terms.yaml`（`lexicon.py` 加载；权要与摘要共用）。增删词条不必改脚本。  

`distill_ref.py` 只读蒸馏档，不写任何文件。测试见 `tests/test_distill_ref.py`。

```bash
python skills/patent-application/tools/distill_ref.py --ref <档案目录或档案id> --type invention --stage application
```
