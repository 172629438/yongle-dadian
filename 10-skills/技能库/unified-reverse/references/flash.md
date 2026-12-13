# Flash / SWF 逆向深水区（FFDEC 全解析）

## 工具链（已装，C:\Users\LENOVO\.hanako\tools\）

| 组件 | 路径 | 说明 |
|---|---|---|
| FFDEC GUI | `ffdec\ffdec.exe` | 图形界面：树状资源浏览、脚本编辑、素材预览 |
| FFDEC CLI | `ffdec-cli.cmd`（封装于 `tools\bin\`） | 命令行：批量 dump / export / convert |
| FFDEC 主 jar | `ffdec\ffdec-cli.jar` / `ffdec\ffdec.jar` | java -jar 直接调用 |
| SOL 编辑器 | `ffdec\soleditor.bat` | Flash SharedObject 存档编辑器 |
| 运行环境 | `jdk-21.0.12.1+1-jre\` | Temurin JRE 21 LTS，绿色免安装 |
| flashlib | `ffdec\flashlib\` | 含 playerglobal32_0.swc，AS3 API 参考 |

启动封装已写好：`cmd /c "C:\Users\LENOVO\.hanako\tools\bin\ffdec-cli.cmd -help"`

## FFDEC CLI 常用命令

```bash
# 完整 dump（反编译全部资源到目录）
ffdec-cli -dumpSWF game.swf -dump ./out

# 按类型导出
ffdec-cli -export script ./scripts game.swf     # AS 脚本
ffdec-cli -export image ./images game.swf       # 图片
ffdec-cli -export sound ./sounds game.swf       # 声音
ffdec-cli -export font ./fonts game.swf         # 字体
ffdec-cli -export text ./texts game.swf         # 文本
ffdec-cli -export movie ./movies game.swf       # 动画元件

# 查看全部命令
ffdec-cli -help
ffdec-cli -listconfigs

# 反编译单个脚本为可读 AS3
ffdec-cli -decompileScript game.swf com/example/Main.as -o Main_dec.as
```

## Flash 游戏逆向标准流程

### Phase 1 — 打开与轮廓
1. GUI 打开 swf 或 CLI dump
2. 看库结构：`.swf` 内资源树（图片/声音/脚本/元件）
3. 确认 AS 版本（AS1/2/3 差异很大，AS3 用 ABC 字节码）

### Phase 2 — 定位逻辑
- 在脚本树中搜关键词：装备名、`gold`、`hp`、`level`、`drop`、`exp`
- 造梦西游系：装备属性、法宝、坐骑、存档校验往往在特定 class
- 用 xref 找数值引用来源

### Phase 3 — 修改
- 常量值直接改（血量上限、掉落率、价格）
- 逻辑分支改（if 条件反转、固定判定）
- 注意：改完需要 Save 重打包，**保留原始备份**

### Phase 4 — 素材提取/替换
- 导出图片→PS 修改→FFDEC 内替换（png 支持好）
- 音效同理；字体替换注意字符集

### Phase 5 — 重打包验证
- Save 输出新 swf
- 用 Flash Player 独立版 / 浏览器插件验证（本机可能需装 Flash 模拟器）

## 存档修改（SOL）

Flash 存档两种形态：
1. **SharedObject (.sol)**：本地文件，用 soleditor.bat 打开编辑
   - 位置：`%APPDATA%\Macromedia\Flash Player\#SharedObjects\<随机目录>\<域名>\<游戏>\`
2. **存档码**：游戏内复制的一串编码文本，解码后可改

soleditor 用法：双击 `soleditor.bat` → 打开 .sol → 查看/修改键值 → 保存。

## 造梦西游系改版实战要点

- 改版 = 反编译原版 swf → 改 AS3 → 重打包
- 装备/法宝数值：搜中文装备名或拼音类名
- 关卡/掉落：找战斗逻辑 class，掉落表是数组或 switch
- 立绘/图标：`export image` 后改图替换
- **风险**：改坏会闪退，务必先备份原文件；重打包后文件大小变化正常
- 如果改版目标不是 swf 而是 Unity（如 zmxy_res-unity），走游戏引擎路线（Unity/IL2CPP）
- 如果目标有 pygame 版本（如 zaomeng_demo-pygame.zip），直接是 Python 源码，无需逆向

## 常见坑

- FFDEC 需要 Java 21（已装），报 `no main manifest` 说明 jar 调用方式不对
- dump 大 swf 慢，CLI 加 `-timeout` 或用 GUI 分步
- AS3 混淆（如用 Obfuscator）时类名乱码，先跑 FFDEC 的自动反混淆
- .sol 文件被游戏进程占用时先关闭游戏再编辑
