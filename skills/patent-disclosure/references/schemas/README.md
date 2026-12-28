# 发明交底 Schema

| 文件 | 用途 |
|------|------|
| `formula_plan.schema.yaml` | 发明方案含公式时，记录来源、符号与可核验状态 |
| `structure.schema.yaml` | 发明案需要装置结构图时，整理已知部件与连接关系 |
| `figure_plan.schema.yaml` | 使用结构图时，记录附图来源、排序及关联 |
| `structure_lineart_brief.schema.yaml` | 可选结构线稿描述，禁止自创部件和件号 |
| `structure_lineart_compose.schema.yaml` | 可选结构线稿按已知部件拼装 |

公式说明见 `references/formulas/`；结构图仅在发明方案确有需要时按 `prompts/fill_structure_schema.md` 与 `prompts/image_gen.md` 处理。
