# 申请文件 · 迭代

用户在**已有申请产出目录**上改权要、附图、说明书、摘要或点名补图时走本文，不要整案从门禁空写。用户明确要求「按交底重新出一套」时除外。

先 **`Read`** `prompts/iteration_context.md`。

## 何时

| 意图 | `--kind` |
|------|----------|
| 补图、补表、补实施例、按用户点名嵌入场景图 | `merge` |
| 改独权步骤、从图框文、从属层、摘要字数、对照表对不上 | `correct` |

不要求用户说出「迭代」。

## 落盘

以该案现有申请文件目录为基准（默认 `outputs/patent-application/{案件标识}/`；已有项目可用该案的 `申请文件/`）。

1. 在该案申请文件目录中修改本轮涉及的 Markdown / YAML / 图，不创建日期子目录；修改前核对 Git 状态，保留用户已有改动。
2. 对未涉及的文件保持原样；由 Git 记录修订前后的版本。
3. 动过附图则重跑 `render_invention_figures.py`；动过权要则重跑 `audit_claims.py`；交付前跑 `check_support.py`。
4. 按 `references/editable_word_math.md` 复核本轮涉及的英文字母和数学表达；`emit_application_docx.py` 出本目录 Word。运行 `audit_application_math.py --dir <申请文件目录> --all-candidates`，逐项审查 `REVIEW` 清单、修复拆开的公式并确认 Markdown 与 Word 原生公式数量相符。再运行 `audit_application_format.py` 与 `audit_application_pages.py`；涉及任一材料的改动均核对四份 Word 的最终页数。
5. 按 `issues.md` 写本目录 `问题清单.md`，对话末尾提醒。
6. 追加修订记录：

```bash
python skills/patent-application/tools/iteration_dialog_log.py \
  --case-dir <申请文件目录> \
  --kind merge \
  --user "{用户说明摘要}" \
  --summary "{摘要摘录}" \
  --artifacts "权利要求书.md,说明书.md,说明书摘要.md"
```

`--kind` 纠正用 `correct`。日志文件名默认 `申请文件修订对话记录.md`，持续追加在同一申请文件目录，由 Git 跟踪历史。

## 对话

同一条回复须有 **「合并摘要（留档）」** 或 **「纠正摘要（留档）」**（2～5 句：改了什么、是否重跑对照/出图、问题清单是否已更新），然后再做 `issues.md` 的清单提醒。
