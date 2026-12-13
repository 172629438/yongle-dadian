# HarmonyOS 参考文件加载指南

本目录为 `harmonyos-development` 技能的支撑材料。`SKILL.md` 是发现入口 + 高频核心；下面这些文件**按需加载**，不要一次全读。

> 2026-12-07 重构：原 170KB 的 SKILL.md 已拆成「25KB 主文件 + 18 个主题分册」，原有 12 个规则速查册全部保留（其中 `performance.md` 与新分册同名，旧内容已保留为 `performance-rules.md`）。

## 两组文件，别混用

**规则速查组**（精简的 Defaults / Guidance / 检查清单，写码和 review 时先看）
`platform-baseline.md` · `arkts-rules.md` · `arkui-components.md` · `state-management.md` · `navigation.md` · `stage-model.md` · `permissions.md` · `native-api-compatibility.md` · `build-sign-release.md` · `performance-rules.md` · `ai-development-tools.md` · `api26-preview.md`

**主题分册组**（从原 SKILL.md 切出的完整技术细节，查 API 和用法时看）
`platform-releases.md` · `arkui-widgets.md` · `kits-overview.md` · `deveco-build.md` · `stability-security.md` · `testing-runtime-ohpm.md` · `official-refs.md` · `api21-errors.md` · `multi-device.md` · `kits-core.md` · `kits-ui-web.md` · `kits-media.md` · `kits-account-push.md` · `kits-io-payment.md` · `app-linking-share.md` · `ux-adaptation.md` · `gestures-window-list.md` · `performance.md`

## 意图路由

| 用户意图 | 先读 | 再读 |
|---|---|---|
| 版本 / SDK / DevEco Studio / API baseline | `platform-baseline.md` | `platform-releases.md`（各版本更新明细） |
| 某个 Kit 怎么用（位置/天气/通知/存储） | `kits-core.md` | `kits-overview.md`（全量 Kit 目录） |
| ArkUI 布局、组件、渲染 | `arkui-components.md` | `arkui-widgets.md`（Tabs/Swiper/WaterFlow/Grid/输入/路由/弹窗/表单/视觉特效） |
| ArkTS 语法或 TS 迁移 | `arkts-rules.md` | — |
| 状态装饰器与数据流 | `state-management.md` | `arkts-rules.md` |
| Navigation 与页面栈 | `navigation.md` | `state-management.md` |
| Stage 模型生命周期 | `stage-model.md` | — |
| 权限与隐私弹窗 | `permissions.md` | — |
| 构建 / CI / 签名 / 打包 / 发布 | `build-sign-release.md` | `deveco-build.md`（hvigor / build-profile 细节） |
| 编译报错、常见坑、崩溃 | `api21-errors.md` | 主文件 §ArkTS strict-mode errors / §Common gotchas |
| 性能、大列表、内存、启动 | `performance-rules.md` | `performance.md`（冷启动与内存优化细节） |
| 多设备 / 折叠屏 | `multi-device.md` | — |
| Web 组件、服务卡片、地图 | `kits-ui-web.md` | — |
| 相机 / 音频 / 混淆 | `kits-media.md` | — |
| 扫码 / 华为账号 / 接续 / 推送 / 媒体会话 | `kits-account-push.md` | — |
| 资源访问 / 支付 / OCR / 文件 / 播放器 / 图片 | `kits-io-payment.md` | — |
| 深链 / 分享 | `app-linking-share.md` | — |
| 软键盘 / 深色模式 / 上传下载 / 横竖屏 / 手势 / 沉浸式 / 列表操作 | `ux-adaptation.md` | `gestures-window-list.md` |
| 测试 / ArkCompiler / TaskPool / OHPM / 调试 | `testing-runtime-ohpm.md` | — |
| 官方样例与外部参考 | `official-refs.md` | — |
| 后台任务 / 安全编码 | `stability-security.md` | — |
| DevEco Code/CLI、Agent Framework、A2A | `ai-development-tools.md` | `api26-preview.md` |
| HarmonyOS 7 preview 细节 | `api26-preview.md` | `platform-releases.md` |

## 生产默认

除非用户明确要 HarmonyOS 7 / API 26 preview，否则以 **API 24 Release** 为生产默认。
