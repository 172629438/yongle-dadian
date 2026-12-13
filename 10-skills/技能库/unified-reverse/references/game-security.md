# 游戏安全深水区（内存/引擎/反作弊）

## 攻击面分级（Escalation Model）

| 层级 | 技术 | 工具 |
|---|---|---|
| **User-Mode** | 内存读写、注入、Hook、overlay | Cheat Engine、x64dbg、Frida |
| **Kernel-Mode** | 驱动级读写、回调 | 内核驱动、KDU |
| **Below-OS** | DMA、hypervisor | 专用硬件/虚拟化 |

## 核心概念

- **内存操作**：值扫描（精确/模糊/变值）、指针链、结构重建
- **注入**：DLL/Shellcode 注入、APC、线程劫持
- **Hook**：inline hook、VMT hook、Detours、MinHook、Frida

## 作弊分类速查

- 视觉类 ESP：读取实体列表 → 渲染 overlay（D3D/OpenGL/Vulkan）
- 瞄准辅助：视角计算 + 输入模拟；AI 视觉类用 YOLO 目标检测
- 移动类：加速、瞬移、无碰撞
- 其他：无敌、一击必杀、掉落倍率

## 内存工具

- **Cheat Engine**：进程内存扫描/查找/修改、指针扫描、反汇编
- **ReClass.NET**：内存结构重建
- **x64dbg**：x86/x64 调试、条件断点、trace
- **Process Hacker**：系统级分析

## 引擎专项

### Unity
- Mono：dnSpy 直接反编译（IL）
- IL2CPP：**IL2CPPDumper** 导出元数据 + IDA/Ghidra 分析 native
- CE Mono Helper：Unity 调试
- 游戏资源：AssetStudio / UABE 提取

### Unreal
- **Dumper-7**：SDK 生成（GNames/GObjects）
- 结构：UObject/UClass/UFunction 层次
- 资源：FModel / UAssetGUI

### Source / Godot / 自定义引擎
- Source：NetVar 解析、插桩
- Godot：GDScript 反编译、资源解包
- 自定义：先识别引擎指纹（字符串/结构特征）

## 反作弊对抗（研究向）

- **反调试**：TracerPid、ptrace、调试器检测、时间检查
- **反汇编/完整性**：代码校验、page guard 陷阱
- **脱壳**：VMP/Themida/OLLVM——先用 DBI 追踪，再静态修复
- **DBI 框架**：Frida、DynamoRIO、Pin、TinyInst、QBDI
- **DBI 陷阱技术**：分支替换为 fault 哨兵 → 异常捕获 → 模拟 → 恢复

## 修改游戏的一般路径（老游戏/单机）

1. **存档修改优先**：找存档文件（.sol/.sav/.dat/JSON）→ 解析结构 → 改数值
2. **内存修改**：CE 扫描数值 → 找地址 → 改/锁
3. **脚本/资源修改**：游戏是 Python/Lua/JS → 直接改源码
4. **二进制 patch**：关键跳转 nop / 数值常量
5. **重打包**：资源替换后重打包（Unity/APK/Flash 各自工具链）

## 严谨性

- 结论分级：观察/推断/确认
- 每次修改记录：工具版本、目标哈希、改动字节、验证结果
- 关键结论多工具交叉验证
