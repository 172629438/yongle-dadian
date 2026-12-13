# Skill Contract Schema v1.0

类型化契约。每个 skill 声明输入/输出/前置/产出，让 intent-router 从关键词匹配升级为类型推演。

## 数据类型标记

### 通用
| Type | 含义 |
|------|------|
| `document` | 任意文档 (.docx/.pdf/.txt) |
| `code` | 源代码 |
| `file-path` | 文件路径引用 |
| `json` | 结构化 JSON |
| `config` | 配置/设置 |

### 表格/数据
| Type | 含义 |
|------|------|
| `xlsx` | Excel 电子表格 |
| `csv` | 逗号分隔值 |
| `tabular-data` | 任意表格数据 |

### 文本/报告
| Type | 含义 |
|------|------|
| `spec` | 规格/需求说明书 |
| `report` | 结构化报告 |
| `analysis` | 分析结论 |
| `review-result` | 审查结果 |

### 设计/UI
| Type | 含义 |
|------|------|
| `design` | 设计产物 |
| `html` | HTML 页面 |
| `xaml` | XAML 标记 |
| `css` | 样式表 |

### 数值/图表
| Type | 含义 |
|------|------|
| `metric` | 数值指标 |
| `chart` | 可视化图表 |
| `schedule` | 时序数据 |

### 储能领域
| Type | 含义 |
|------|------|
| `energy-load-curve` | 负荷曲线数据 |
| `energy-tariff` | 分时电价 |
| `energy-project-data` | 项目元数据 |
| `energy-config` | 储能配置方案 |

### PPT/演示
| Type | 含义 |
|------|------|
| `pptx` | PowerPoint 文件 |
| `slide-deck` | 演示文稿内容 |

## Contract 字段

```yaml
contract:
  inputs:           # 该 skill 需要的输入数据
    - name: xxx     # 语义名称
      type: xxx     # 数据类型标记
      required: true|false
      desc: "一句话"
  outputs:          # 该 skill 产出的数据
    - name: xxx
      type: xxx
      desc: "一句话"
  requires:         # 前置 skill (按 name 引用)
    - skill-name
  provides:         # 下游能力标记 (一个 skill 可提供多个能力)
    - capability-tag
```

## 类型匹配规则

```
skill-B.inputs[i].type == skill-A.outputs[j].type
  → skill-A.output → skill-B.input 可串联

skill-B.requires 包含 skill-A.name
  → 硬前置依赖，必须 A 先于 B
```

## 示例

```yaml
# ess-calculator
contract:
  inputs:
    - name: load-curve
      type: energy-load-curve
      required: true
      desc: "负荷曲线 CSV (时间, 有功功率)"
    - name: tariff
      type: energy-tariff
      required: true
      desc: "分时电价 (时段, 电价)"
  outputs:
    - name: ess-config
      type: energy-config
      desc: "推荐储能配置 (功率/容量/策略)"
    - name: economic-analysis
      type: analysis
      desc: "经济性分析 (IRR/NPV/回本周期)"
  requires: []
  provides:
    - ess-sizing
    - economic-analysis
```

```yaml
# ess-report
contract:
  inputs:
    - name: project-data
      type: energy-project-data
      required: true
      desc: "管道分隔项目数据 (S2026格式)"
  outputs:
    - name: project-description
      type: report
      desc: "标准化项目进度描述"
  requires: []
  provides:
    - project-reporting
```

类型推演: `ess-calculator.outputs[0].type (energy-config)` 与 `ess-report.inputs[0].type (energy-project-data)` 不匹配 → 不能直接串联。但它们在同一链条的不同阶段——calculator 产配置，report 产日报。链条通过元数据关联而非类型传递。
