# 二进制逆向深水区（PE/ELF + Go/Rust）

## 工具链选择

| 工具 | 定位 | 本机状态 |
|---|---|---|
| **IDA Pro** | 首选全功能反汇编/反编译（65+ MCP 工具） | 需确认 IDADIR |
| **Ghidra** | 免费全功能，headless 批量 | 未装 |
| **radare2** | CLI 快速侦察/脚本化 | 未装 |
| **procdump** | 进程转储 | 已装（tools\procdump） |
| **UPX** | 加壳/脱壳 | 已装（tools\upx） |

## 通用流程

1. **概况**：架构、入口点、字符串、段、导入分类（加密/网络/文件IO/注册表）
   - 导入表是硬门：未写导入分析证据，不进入深挖结论
   - .NET 无传统 IAT，用模块/元数据摘要
   - 干净导入表 → 动态加载嫌疑 → 动态 API 断点验证
2. **关键函数**：反编译 + 反汇编 + 调用者/被调用者
3. **数据流**：xrefs_to → callgraph → trace_data_flow
4. **记录优化**：加注释、重命名、声明类型
5. **报告**：report.md 记录步骤与发现

## 加壳处理

- 检测：UPX/Themida/VMP/OLLVM/其他壳特征
- UPX 壳：`upx -d` 直接脱（已装）
- IAT 修复失败：记 `E-iat-repair-fail`，转动态调试抓 API，禁止静态死磕
- 混淆代码：先字符串解密、导入哈希去除、控制流平坦化去除

## Go 二进制

- 识别：`runtime.main`、Go 特有节（`.gopclntab`）
- 恢复：pclntab → 函数名/行号恢复
- 反编译：Ghidra/IDA + Go 类型恢复插件

## Rust 二进制

- 识别：panic strings、`_ZN` 符号（stripped 后消失）
- 恢复：惯用模式识别（Result/Option 布局）
- 反编译：IDA/Ghidra

## 动态调试

- x64dbg / WinDbg（user-mode）
- Frida 动态插桩：API hook、覆盖率、行为分析
- 注意：调试器检测（IsDebuggerPresent、TracerPid、ptrace）

## 坑位清单（来自实战）

- System32 文件无权限 → 复制到临时目录再开
- 带自动分析打开大文件看起来像卡死 → 设长超时，不是死锁
- 孤儿 worker 进程锁数据库 → 不 `taskkill /F /T`（会杀 GUI），复用或降级 Temp 副本
- 进制转换：不要手算，用工具（如 idapro_int_convert / python）
- C++ STL：先用 FLIRT/Lumina 识别库函数再分析业务逻辑
