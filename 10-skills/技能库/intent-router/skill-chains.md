# Skill Chains · 场景全链路

15 条完整工作链。每条链定义了：触发场景 → 步骤顺序 → skill 间数据流。

---

## 1. 🔧 代码开发全链路

**触发**: 新功能开发、从零写代码、重构

```
spec-driven-development  →  定义需求和验收标准
        ↓
quiet-musing             →  架构决策前深推理
        ↓
source-driven-development → 查官方文档，不靠训练记忆
        ↓
spec-driven-development  →  PRD → 垂直切片任务分解
        ↓
test-driven-development  →  先写测试，Red-Green-Refactor
        ↓
        ↓
code-review-and-quality  →  5轴+OWASP审查
        ↓
code-simplification      →  重构精简
        ↓
git-workflow             →  规范提交 + changelog
```

## 2. 🔍 代码审查全链路

**触发**: PR review、代码审计、安全检查

```
code-review-and-quality  →  5轴审查 + OWASP Top 10 + 语言专项
sql-review               →  SQL注入/N+1/索引（如有DB代码）
trailmark                →  代码图分析（调用链/攻击面）
code-simplification      →  精简建议
code-qc                  →  自动5阶段质量审计（pytest+ruff+mypy）
```

## 3. ⚡ 储能测算全链路

**触发**: 储能项目容量测算、充放电策略、经济性分析

```
ess-report               →  解析 S2026 管道数据 → 项目标准化描述（入口）
        ↓
ess-calculator           →  MILP优化 + 多季节加权 + 双计费模式（质量门7道）
        ↓
python-dataviz           →  负荷曲线 + 电价对比图（储能专属模板）
        ↓
daily-report             →  储能日报精简模板输出（项目进度）
        ↓
minimax-docx / minimax-xlsx → 方案报告 / 数据表格
```

**入口分流**：用户直接给负荷曲线+电价 → 跳过 ess-report 从 ess-calculator 开始；
用户粘贴 S2026 管道数据 → 先 ess-report 解析再测算。

## 4. 📋 技术规范审核全链路

**触发**: 招标技术规范书、技术协议偏差审核

```
tech-spec-review         →  逐子节精读 + 偏差标记 + 风险/成本
        ↓
longi-cni-storage        →  精控产品参数基准（大储看 tsr §3，工商业看 lcs §1-§22）
        ↓
office-suite            →  读取规范书 + 输出偏差表（母版注入法）
        ↓
office-format-analyzer  →  验证输出格式一致性
```

## 5. 📚 深度研究全链路

**触发**: 市场分析、竞品研究、技术调研

```
megasearch               →  6源并行检索（中/英/学术/GitHub/新闻）
        ↓
deep-research-pro        →  多源交叉验证 + 结构化报告
        ↓
mckinsey-research        →  战略框架分析（12维度）
        ↓
world-model              →  因果图 + 反事实推演
        ↓
minimax-docx / pptx-pro  →  Word报告 / McKinsey风格PPT
```

## 6. 🎨 设计/原型全链路

**触发**: UI设计、交互原型、app mockup、设计评审

```
huashu-design            →  高保真HTML原型 + 设计方向顾问
        ↓
frontend-design          →  生产级前端（如需）
        ↓
ui-ux-pro-max            →  色彩/字体/风格数值化验证
        ↓
prototype                →  快速抛掉式原型（仅验证一个假设）
        ↓
browser-testing-with-devtools → 交互测试
        ↓
rigor-guard              →  输出审查
```

## 7. 📊 PPT/演示全链路

**触发**: 做PPT、美化PPT、品牌演示

```
pptx-pro                 →  McKinsey设计 + 70布局 + 9防护栏
brand-pptx               →  品牌模板提取/应用
huashu-design            →  HTML高保真演示
template-replicator      →  从模板复刻格式
```

## 8. 📄 文档处理全链路

**触发**: 处理PDF/Word/Excel、文档转换、格式分析

```
office-documents         →  通用读写
docling-parser           →  高精度解析（15+格式/OCR/表格97.9%）
office-format-analyzer   →  逐段逐字格式分析
        ↓
minimax-docx             →  专业Word创建/编辑
minimax-xlsx             →  Excel创建/编辑/公式
minimax-pdf              →  PDF生成/填充
        ↓
template-replicator      →  格式复刻
brand-docx / brand-xlsx  →  品牌模板套用
```

## 9. ⚡ 性能优化全链路

**触发**: 性能分析、优化、加速

```
perf-optimizer           →  cProfile/py-spy/Scalene 诊断 + 瓶颈分析 + benchmark
autoresearch             →  自动搜索最优参数
code-qc                  →  质量审计（确保优化未劣化）
observability-and-instrumentation → 监控埋点
```

## 10. 🐛 调试全链路

**触发**: 疑难bug、生产事故、根因分析

```
fswe Module 15 (Debugging) → 6步工作流 + RCA模板
quiet-musing             →  深度推理框架
world-model              →  因果图 + 反事实分析
doubt-driven-development →  每个假设对抗审查
```

## 11. 🤖 Agent自管理全链路

**触发**: skill维护、记忆管理、能力进化

```
agent-memory             →  经验捕获 → 固化 → 进化 → 审计
intent-router            →  技能路由 + 质量审计
agent-evolver            →  能力缺口检测 + 新skill建议 + skills_scanner扫描
metacognition            →  自我反思 + Hebbian学习
context-engineering      →  上下文优化
agent-safety             →  技能安全审计（18检查/5维信任评分）
```

## 12. 🚀 部署/CI全链路

**触发**: 部署、发版、CI/CD配置

```
cicd-pipeline            →  CI/CD流水线配置
shipping-and-launch      →  上线前检查清单 + 回滚方案
git-workflow             →  分支管理 + changelog
code-qc                  →  质量门（pytest+ruff+mypy全部PASS）
sql-review               →  数据库迁移审查
```

---

## 13. 🪟 Windows 桌面开发全链路 (NEW)

**触发**: WinUI 3 / WPF / Windows App SDK 桌面应用开发

```
winui-app               →  环境审计 + 项目脚手架 + 打包模型选择
        ↓
quiet-musing            →  架构决策深推理
        ↓
huashu-design           →  Fluent Design 视觉设计
        ↓
spec-driven-development →  转 PRD 规格
        ↓
code-review-and-quality →  MVVM/x:Bind/安全审查
        ↓
shipping-and-launch     →  MSIX 打包 + 签名 + Store 提交
```

---


---

## 14. 🌐 HTML 全栈开发全链路 (NEW)

**触发**: 建 Web 应用、SaaS 产品、前后端项目

```
saas-scaffolder          →  Next.js 14+ 脚手架 (Auth/DB/支付/API)
  或 fswe                →  18模块工程最佳实践 (API/REST/性能/容错/DB)
        ↓
huashu-design            →  高保真 HTML 设计
        ↓
frontend-design          →  生产级前端页面
        ↓
api-and-interface-design →  REST/GraphQL 接口设计
        ↓
spec-driven-development  →  PRD 规格化
        ↓
code-review-and-quality  →  5轴审查 + OWASP
        ↓
shipping-and-launch      →  部署上线
```

## 15. 📋 储能业务日报全链路 (NEW)

**触发**: 写日报/周报、储能项目进度汇报

```
current_status           →  读取今日时间/上下文/会话记忆
        ↓
ess-report               →  解析当日 S2026 管道数据（16字段）
        ↓
daily-report             →  储能精简模板逐条输出（不附加表格/备注）
        ↓
memory/YYYY-MM-DD.md     →  写入当日上下文存档
```

**输出铁律**：
- MUST 逐条精简模板：`{项目名称}，BD{BD}，{渠道}渠道AR{AR}。已完成负荷分析、电价匹配、容量测算，配置方案{功率}MW/{容量}MWh；输出{交付物}。`
- MUST 字段缺失标"待确认"，不编造
- NEVER 附加表格或备注

---

## 自动串联规则

1. **链内自动串联**: 同一场景链内的 skill，前一个的输出 = 后一个的输入，自动顺序执行
2. **跨链调用**: 当一个链的步骤需要另一个链的能力时（如"开发全链路"做完后自动调"审查全链路"），标注跨链引用
3. **最小加载**: 不是整条链每次都走完。根据任务复杂度自动截断（简单改动只走前3步）
4. **用户可见**: 链启动时展示全链地图，标注当前进度
