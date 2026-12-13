# APK / Android 逆向深水区

## 工具状态（本机验证）
| 工具 | 状态 | 安装方式 |
|---|---|---|
| jadx | **未装** | GitHub Release ZIP → `%USERPROFILE%\Tools\jadx\` |
| apktool | **未装** | GitHub Release JAR + wrapper bat |
| frida / frida-ps | **未装** | `pip install frida-tools` |
| adb | **未装** | winget / Android Platform-Tools |
| JEB Pro | 未装（商业） | 手动安装+许可证 |

> 注意：这些工具当前机器上不存在，要用先装（pip / winget / GitHub Release）。

## 工作流

### 1. Triage（先摸轮廓，不改包）
```bash
jadx -d jadx_out app.apk                # Java 层
apktool d app.apk -o apktool_out        # smali + 资源
# 看：AndroidManifest.xml、主包名、activity/service/receiver、lib/ 有无 .so
```

### 2. Java 逻辑观察
优先读：MainActivity、Application、登录/网络/加密/风控类。
关键词：`login` `sign` `encrypt` `cipher` `token` `root` `certificate` `okhttp` `retrofit` `webview`

### 3. Smali 与资源层
jadx 不完整/混淆重/要 patch 时切 apktool_out：
- `smali*/` 改字节码
- `res/values/strings.xml` 看配置
- patch 重点：`android:exported`、调试标记、root 检测返回值、登录验证分支、证书校验

### 4. 重建与安装
```bash
apktool b apktool_out -o rebuilt.apk
# 需要 zipalign + apksigner 签名
```

### 5. 动态 Hook（Frida）
```bash
frida-ps -U
frida -U -f com.example.app -l hook.js
frida-trace -U -f com.example.app -j '*!*certificate*'
```
Hook 面：登录函数、OkHttp/Retrofit/WebView、javax.crypto/MessageDigest、root 检测、SSL pinning。

### 6. Native .so 分流
信号：Java 只是 JNI 包装 / 核心签名在 .so / `System.loadLibrary()` 后逻辑消失。
切二进制路线（IDA/Ghidra/radare2），见 binary.md。

## 禁止
- 不先看 manifest 和主入口就写 Hook
- 不一开始盲目改 smali
- Java 反编译不完整 ≠ 不可分析（切 smali 或 native）

## 常见威胁形态速查（识别用）
- 透明/隐藏图标：`aapt dump badging` + manifest theme → 可疑
- Magisk/远程执行特征：`curl|sh`、脚本格机 → 记录特征不执行
- 持久化：`service.d` / `priv-app` → 恶意持久化线索
