# 专利交底书编写

仅撰写**发明专利**交底书。检索时仍可参考其他类型的公开专利文献。
<!-- 使用 HTML 表格：避免 GitHub 管道表把左列挤窄 -->
<table>
<colgroup>
<col width="1%">
<col>
</colgroup>
<thead>
<tr><th align="left" nowrap width="1%">能力</th><th align="left">说明</th></tr>
</thead>
<tbody>
<tr><td nowrap width="1%"><strong>专利类型</strong></td><td>发明专利</td></tr>
<tr><td nowrap width="1%"><strong>项目扫描</strong></td><td>按优先级读文档和代码；Word / PPT 会先转成 Markdown 再扫</td></tr>
<tr><td nowrap width="1%"><strong>附图</strong></td><td>按发明方案选择框图、流程图或必要的结构图</td></tr>
<tr><td nowrap width="1%"><strong>专利点</strong></td><td>候选点讨论与融合</td></tr>
<tr><td nowrap width="1%"><strong>查新</strong></td><td><strong>优先</strong> <a href="http://epub.cnipa.gov.cn/">国知局 · 中国专利公布公告</a>；异常或无果时再换其他检索。结果填入模板的相关技术和背景技术栏</td></tr>
<tr><td nowrap width="1%"><strong>交底书成稿</strong></td><td>复制内置 DOCX 模板，仅在原有表格单元格中填入方案、附图和实施例</td></tr>
<tr><td nowrap width="1%"><strong>交付命名</strong></td><td>技术交底书-{案件名}.docx；修订时旧稿备份至 versions/</td></tr>
<tr><td nowrap width="1%"><strong>自检 / 迭代</strong></td><td>核对技术逻辑、栏目、附图及模板结构；补材料后重新基于原模板填写</td></tr>
<tr><td nowrap width="1%"><strong>蒸馏参考（旁路）</strong></td><td>点名蒸馏档，或说「参考某几份专利的思路」时，按其切法划分第五章必要与优选特征；和本案不合的条目跳过，交付时说明用了哪些</td></tr>
</tbody>
</table>

使用示例：

- 发明：[批任务调度](examples/example_batch_job_scheduler/)（扫 `knowledge/`）—「按发明写交底，项目路径 …/knowledge/」

保护型 1+N 专利布局是独立子技能，见 [`../patent-layout/README.md`](../patent-layout/README.md)。本包交付末块只提示口令，不跑分解或分件。
