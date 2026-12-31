# 交底包工具

## 正式交底书

使用 `../assets/技术交底书模板.docx`，以 UTF-8 JSON 准备各栏目内容，以 PNG 准备附图。字段见 `../assets/disclosure_fields.example.json` 和 `../prompts/invention/template_reference.md`。

```powershell
python -X utf8 skills/patent-disclosure/tools/fill_disclosure_template.py `
  --case-dir "<案件目录>" `
  --data "<案件目录>\交底书填写内容.json"
```

脚本在案件目录复制模板，仅填写现有表格的指定单元格，核对表格结构、属性和固定栏目，输出 `技术交底书-{案件名}.docx`。若目标已存在，旧版先备份至 `versions/`。生成后仍须用 Word 打开检查图片、分页和文字。

## 辅助工具

- `crawl/cnipa_epub_search.py`：查找公开专利，结果作为交底书相关技术和背景的证据。院内智慧芽入口可按 `patent-caict-tools` 流程使用。
- `docx_to_md.py`、`pptx_to_md.py`、`pdf_to_md.py`：读取已有材料；转换结果只作过程材料。
- `cad_scan.py`、`step_to_views.py`、`image_gen.py`：按案件需要准备附图素材。图像核对后才填入模板。
- `check_formula_plan.py`：有公式计划时检查符号和计算；最终说明填入模板实施方式栏。
- `iteration_dialog_log.py`：可记录修订时间、原因和交付文件。

仓内保留 `mermaid_render.py`、`md_to_docx.py` 等历史转换工具以读取或处理旧稿。正式交底书不通过这些工具重新排版；其字体、字号、表格和页面设置均以 DOCX 模板为准。
