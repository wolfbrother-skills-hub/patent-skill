# 申请文件中的可编辑 Word 公式

适用于四项申请文件的新稿和迭代稿。这里的“可编辑公式”指 DOCX `word/document.xml` 中的 `m:oMath` 对象；普通文字、截图和仅在 Markdown 中看起来像公式的表达都不算。

## 先判断字母的角色

逐案检查四份 Markdown，尤其检查说明书中的实施例、状态转换、故障轨迹和测试向量。不能只搜等号、运算符或下划线：独立的 `i`、`A`、`B`、`R`，以及 `hE`、`vd`、`op_AB` 也可能是数学记号。

| 类型 | 处理 | 示例 |
| --- | --- | --- |
| 变量、集合、状态、主体代号、序号、摘要、函数或谓词 | 写入 `\(…\)`，用明确上下标和完整表达 | `\(i\)`、`\(h_E\)`、`\(\mathrm{op}_{AB}\)`、`\(\operatorname{Complete}(P_s,a_{\mathrm{now}})\)` |
| 运算、比较、撇号、函数参数 | 相关部分放在**同一个**公式对象内 | `\(w+1\)`、`\(v'\)`、`\(t_1<t_2<t_3\)`、`\(S(q)\)` |
| 协议、语言、算法、产品和专利文献名称 | 保留文字，不做公式 | DID、JSON、HSM、Rust、TypeScript、公布号 |
| JSON 测试向量、URL、代码字段、接口名、错误码和资源路径 | 保持原样；必要时用 Markdown 行内代码标明 | `{"a":1}`、`next_sequence`、`BuildSnapshot`、`E_TARGET_VERSION`、`R/public` |

不可仅凭字母形状决定：`R` 在“资源 `R`”中是变量，在路径 `R/public` 中则是示例路径的一部分。不要用一条正则把所有单字母或字段名替换成公式；这种做法会把 `{"a":1}` 改坏，也会把 `E_TARGET_VERSION` 拆成公式和普通文字。对疑难记号，先读上下文和它的定义，再决定写成公式、代码还是中文叙述。

## 源稿写法

1. 公式源稿用 `\(…\)`；块级用独占行的 `\[`、`\]` 或 `$$`。不要用普通括号包 LaTeX。修改 Markdown 后重新生成 DOCX，不只在 Word 里手改。
2. 上下标、撇号及增量必须在公式内部。例如 `\(h_{i-1}\)`、`\(d_i\)`、`\(v'\)`、`\(j+1\)`。不要写 `\(v\)'`、`\(j\)+1`、`\(r\)*`。
3. 函数及其参数写在同一对象。例如 `\(\operatorname{Complete}(P_s,a_{\mathrm{now}})\)`；不要写 `Complete(\(P_s\),\(a_now\))` 或 `\(K\)(\(a\))`。
4. 数字索引与多字母下标须按含义写，不能仅做排版猜测。例如片段序号 `i`、前序摘要 `h_{i-1}`、本片摘要 `d_i`；`hE` 究竟是 `h_E` 还是另一个字段，应先查定义。
5. 对超长、含中文字段的“伪公式”，优先改成中文条件句与几个短公式，不要把整段中文塞进一条公式。

## 定稿核验

在四件套的同一目录运行：

```bash
python skills/patent-application/tools/emit_application_docx.py --dir <申请文件目录>
python skills/patent-application/tools/audit_application_math.py --dir <申请文件目录> --all-candidates
python skills/patent-application/tools/audit_application_format.py --dir <申请文件目录>
python skills/patent-application/tools/audit_application_pages.py --dir <申请文件目录>
```

`APPLICATION_DOCX: ok=1 written=4 failed=0` 和 `APPLICATION_MATH: ok=1` 都是必要条件。后者逐份比较 Markdown 公式数量与 `m:oMath` 数量，检查 Word 普通正文中的公式源记法，并将拆开的表达列为错误。`REVIEW` 清单不是自动错误：逐项打开相应行，确认其为公式、技术名称或原样示例；需要修改时重出四份 Word 并重跑核验。`--all-candidates` 用于看完整清单，不能只看默认显示的前 20 种。对审查过的非公式项，不要为了让候选数归零而改写正文。

公式数量一致只能证明源稿公式被写成 Word 对象，不能证明符号定义和含义正确，也不能代替逐页查看公式的显示与分页。尤其抽查首次定义、实施例中的递推式、撇号与上下标、包含英文的代码示例，以及用户指出的遗漏处。修改公式可能影响分页，须重跑格式和实际页数检查。
