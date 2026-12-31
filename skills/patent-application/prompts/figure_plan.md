# 申请文件 · 图型决策

权要写完后、画附图之前：按权要语言选定图型，写入产出目录 `figures/figure_plan.yaml`。交底目录已有的 `figure_plan.yaml` 只当材料，不要覆盖。

不得无论案件差异都只画“六步串联流程＋四模块串联框图”。根据必要技术特征和实施例判断是否还需状态转换、数据结构、并发时序或异常恢复图。图的数量服从说明书清晰表达，不机械追求参考稿的 6—9 张；少于三张时按深度指引复核是否有未画出的关键关系。

合同：`references/schemas/application_figure_plan.schema.yaml`。

## 决策（按权要原文，可多选）

| 权要语言 | `kind` |
|----------|--------|
| 「包括以下步骤」/「步骤一…」 | `flowchart` |
| 系统/装置 + 模块、单元、处理器 | `block_diagram` |
| 内部、内设、腔体、剖视 | `section` |
| 可拆卸、分解、依次套设、从…拆出 | `exploded` |
| 第一/第二状态、锁定/触发、切换至 | `multi_state` |
| 点名场景图 | `source_image` |

发明方法独权默认要流程图；另有系统独立权项则加框图。不要为了凑套图去画权要没写到的剖视/爆炸。

剖视 / 爆炸 / 多状态：优先用交底 `relates_to` 已标明的入文线稿升格。交底没有对应图则 `source: pending`，记问题清单，禁止编内部结构。

每条写清 `reason` 和 `covers`（可见件号或模块名）。

```bash
python skills/patent-application/tools/plan_figures.py \
  --claims <产出>/权利要求书.md \
  --type invention \
  --out <产出>/figures/figure_plan.yaml
```

发明案已有结构图清单时，可加 `--disclosure-plan <交底>/figure_plan.yaml`。看 `APPLICATION_FIG_PLAN:`。再按 `figures.md` 出图，种类须落在本清单里。
