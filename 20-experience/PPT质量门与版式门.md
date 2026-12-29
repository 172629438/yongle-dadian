<!--
来源仓：Hana-home / Hana-company
原路径：reports/ppt-audit-20261228/PPT制作能力深度优化-20261228.md · reports/ppt-audit-20261228/overlap-boundary.md · SKILL 经验新增（设计与演示，2026-12-29）
收录日期：2026-12-29
收录方式：摘编（判据与实测数字保留；实例名与客户品牌已泛化）
脱敏：无客户名、无绝对路径
-->

# PPT 质量门与版式门（2026-12-28 / 12-29 新增）

> 来源：Hana-home 的 PPT 链审计（12-28）与 12-29 的布局门、重叠门。
> 这一批讲的是**门本身对不对**——门会说谎，也会打架。

---

## 一、门会说谎

1. **假硬门**：`layout_validator.py` 是**库不是 CLI**（无 main guard）。`python layout_validator.py <deck>` 实跑 **exit 0 零输出**——看起来全绿，其实什么都没查。真闸门入口是 `pptx_gate.py <deck> --tol-mil 20`，再配 `pptx_deep_dump.py <deck> <outdir>`。
   判据：**一个「闸门」跑完要有输出；零输出 + exit 0 = 假门**。写工具文档前先确认它是库还是 CLI。
2. **两套阶段编号打架**：「十阶段流水线」表实为 0–10 共 **11 行**；另一张「审美动作」表另编 0–9。同一份 SKILL 里「第 6 / 9 阶段」「第 3 阶段」互相指错。→ 统一为**十一阶段（0–10）**，并把全库 grep「十阶段」清零（4 处漏网都改完才算）。
3. **「三选一」的旧文案**：实际在岗造页路线有**七条**（三选一 + 表外四条：ppt-master / guizang-ppt-skill / ppt-agent-akxan / slides）。表外路线要写「什么时候用 · 输出去哪 · NOT-for」，用了就别再混第二条 HTML 路线。

## 二、质检三套口径（别互相冒充）

| 门 | 查什么 | 谁负责 |
|---|---|---|
| 内容质量门 | 内容对不对 | ai-output-qa 五维（硬门）；pptx-pro 六维补充 |
| 版式门 | 版式指标过不过 | `pptx_gate.py` 硬项 |
| 视觉验收 | 人眼看到的对不对 | ds-vision 逐页读图 |

`deck_lint` 只作硬指标参考，别当闸门替身。

## 三、端到端实战（真 deck，6 页）

1. `pptx_gate.py <deck> --tol-mil 20` → **exit 1**：对齐 PASS（0 漂移）；**字体 FAIL**（缺字体 + 未嵌入）；版式体检/标题校验有提示输出。
2. `pptx_deep_dump.py` → deepdump.json + .txt（6 页 · 18.898×10.63in）。
3. `pptx_render.py --out ... --width 1600 --height 900` → 每页 PNG。
4. **读图拿到真问题**：封面副标题被背景日光吞掉（白字白底对比度不够）→ 一条真缺陷；其余页正常。
5. `deck_lint` exit 1 BLOCK（P0 字号 9–10pt 六处）；`pptx_placeholder_scan` PASS。

**结论**：门会亮红（字体硬项 + deck_lint P0），几何与渲染链通，读图能拿问题。——**这个结论本身要跑出来，不能写出来。**

## 四、尺度门与重叠门 → 见 `60-patterns/演示-尺度门与重叠门.md`

（同一天另一篇写全了：layout_scale 尺子、墨迹感知重叠门 layout_collision、比例门 §2.4 / 重叠门 §2.5 接进 pptx_gate。这里不重写。）

## 五、风格参照（style_ref）

- 非品牌规范客户：**必须从 awesome-design-md 的 134 套里选 1 个 `style_ref`** 写进 brief + 6 个 style_tokens（不许凭感觉配色）；第 9 阶段视觉验收要对照该 style_ref 的 Do's and Don'ts。
- 有品牌规范 → 用 `longi-visual-system` 那一路；两者互斥，先定语言再选版式。

## 六、重叠边界

44 个 PPT 相关技能分三圈：**22 上桌（造 deck 链）/ 5 邻接（读·解析·同族）/ 5 词面噪声**（被「汇报/答辩」词面拉进来的，不进链）。
五组重叠各归一口：大纲（deck-suite 0–1）· 模板复用（pptx-native-pipeline / template-replicator / ppt-master / brand-pptx 各管段）· 设计语言（判断层 / 参数层 / 执行层三分）· 质检（三套口径见上）· 读解析（office-suite 总入口）。

## 七、其他经验

- 指向已归档脚本的引用（`render_wps.py` → 改指 `render.py`）要在审计里一条条改，改完复检计数（bad 168 → 164）。
- `pptx_gate` 的字体 FAIL 常是**本机字体环境**（缺字体），不是工具 bug —— 别修错对象。
- 22 件 PPT 工具做完三件事：`py_compile` · `import` · CLI 实跑（`--help` rc=0 或真 deck 实跑），22/22 通过才算过。

---

## 编者注

**这一批最值钱的一条是「假门」。** 检查器永远返回 0 的形状，和真检查器一模一样——所以**每个门都要先用已知错误的输入喂它，看它会不会亮红**（`01-core/12条常驻内核.md` 第 5 条）。`layout_validator` 那一次就是没喂。
