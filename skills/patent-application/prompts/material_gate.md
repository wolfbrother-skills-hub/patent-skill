# 申请文件 · 材料门禁

检查是否有同案发明交底书，并拒绝非发明类型。内容争议不要在这一步停。

```bash
python skills/patent-application/tools/material_gate.py --case-dir <交底目录>
```

可选：`--disclosure`、`--type invention`。

以退出码和 `APPLICATION_GATE:` 为准。PowerShell 红字不是失败。

门禁会读取 DOCX 内容，排除损坏或未填写的模板。若返回的 `disclosure=` 是 DOCX，运行本包 `tools/extract_disclosure_docx.py --input <交底DOCX> --output-dir <申请产出目录>/交底导入`，读取生成的 `交底书内容提取.md`；Word 原生线框图以节点结构写入该文件，旧版嵌入图片仍输出到 `附图/`。原交底书不变。旧案 Markdown 可直接读取。

| 退出码 | 动作 |
|--------|------|
| 0 | 继续 |
| 2 | **终止**，列出缺失项，引导交底技能 |
| 1 | 修正路径后再跑 |

| 类型 | 必须存在 |
|------|----------|
| 发明 | 交底书 `.md` 或 `.docx` |
