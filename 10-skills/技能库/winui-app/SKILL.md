---
name: winui-app
description: "WinUI 3 桌面应用：创建、开发、设计、重构、排错（C# + Windows App SDK），含 XAML、控件、导航、窗口、主题、无障碍、性能、部署。触发：WinUI3、Windows桌面应用、XAML。"
contract:
  inputs:
    - { name: app-requirement, type: spec, required: false, desc: "应用需求描述" }
  outputs:
    - { name: winui-project, type: xaml, desc: "WinUI 3 项目(.csproj/.xaml)" }
    - { name: app-package, type: config, desc: "MSIX 打包配置" }
  provides: [winui-dev, windows-desktop]
license: MIT
default-enabled: true
---

# WinUI App

Use this skill for WinUI 3 and Windows App SDK work that needs grounded setup guidance, app bootstrap, modern Windows UX decisions, or concrete implementation patterns.

## Required Flow

1. Classify the task as environment/setup, new-app bootstrap, design, implementation, review, or troubleshooting.
2. If the task is about preparing a machine for WinUI, auditing readiness, or creating a brand new app, start with setup-and-scaffold flow before broader design, implementation, or troubleshooting work:
   - Pick the app name when the request is for a new app.
   - Use the exact name the user gave when it is already a safe folder name.
   - If the user did not give a name, derive a short PascalCase name from the request.
   - Create the project in the user's current workspace unless they asked for another location.
   - Verify the template is available: `dotnet new list winui`
   - Scaffold: `dotnet new winui -o <name>`
   - Verify by building: `dotnet build` against the generated `.csproj`
   - Launch and confirm a real top-level window appears.
3. Make the packaging model explicit before creating or refactoring. Default to packaged for Store-like workflows, unpackaged for CLI build-and-run loops.
4. For any work that creates or changes a WinUI app, build and launch before responding to the user. When work is complete, leave the final verified app running.
5. Treat launch verification as incomplete until the app shows objective success signals (responsive window, expected title, etc.).
6. Prefer Microsoft Learn for requirements, WinUI Gallery for control usage, WindowsAppSDK-Samples for scenario-level APIs.
7. Build toward WinUI and Fluent guidance first. Treat native WinUI shells, controls, and chrome as defaults.

## Design Rules

- Do not invent app-specific controls or custom chrome to replace stock WinUI behavior unless the user explicitly asks for it.
- When customization is needed, first compose, template, or restyle built-in WinUI controls before adding CommunityToolkit dependencies.
- Use CommunityToolkit only when built-in WinUI controls do not cover the need cleanly.
- Support both light and dark mode by default.
- Use theme-aware resources, system brushes, and WinUI styling hooks instead of hard-coded colors.
- Make scroll ownership explicit for collection layouts.
- Do not add extra `Border` wrappers around sections unless the border does distinct work.
- Treat responsiveness as a shell-plus-page problem. Plan wide, medium, and phone-width behavior.
- For grouped command surfaces, favor `CommandBar` before building custom button groups.

## Common Routes

| Request | Reference |
| --- | --- |
| Check PC readiness | foundation-environment-audit-and-remediation |
| Install prerequisites | foundation-environment-audit-and-remediation |
| Start new app | foundation-setup-and-project-selection |
| Recover from XAML compiler failures | foundation-template-first-recovery |
| Build, run, verify | build-run-and-launch-verification |
| Review app structure | foundation-winui-app-structure |
| Shell, navigation, windowing | shell-navigation-and-windowing |
| Controls and layout | controls-layout-and-adaptive-ui |
| Mica, theming, typography, icons | styling-theming-materials-and-icons |
| Accessibility, keyboarding | accessibility-input-and-localization |
| Performance diagnostics | performance-diagnostics-and-responsiveness |
| CommunityToolkit | community-toolkit-controls-and-helpers |
| Lifecycle, notifications, deployment | windows-app-sdk-lifecycle-notifications-and-deployment |
| Review checklist | testing-debugging-and-review-checklists |

Reference files are in the `references/` directory. Load the matching file when the route is selected.

## Prerequisites

| Tool | Min | Install |
|------|-----|---------|
| .NET SDK | 8.0 | `winget install Microsoft.DotNet.SDK.10` |
| WinApp CLI | 0.3 | `winget install Microsoft.WinAppCLI` |
| WinUI 3 templates | — | `dotnet new install Microsoft.WindowsAppSDK.WinUI.CSharp.Templates` |
| Developer Mode | enabled | Registry: `AllowDevelopmentWithoutDevLicense = 1` |
| Visual Studio | Community 2026+ | `winget install Microsoft.VisualStudio.Community` + WinUI workload |

## Key Principles

- C# is primary. Mention C++/WinRT only when the difference is material.
- Preserve existing codebase conventions instead of forcing generic sample structure.
- WinUI native controls are the baseline. Don't drift into bespoke systems.
- Support light+dark by default unless user explicitly wants single-theme.
- Favor built-in WinUI controls before CommunityToolkit.
- Keep environment readiness, packaging choice, and startup verification as separate checks.

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/winui-app/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## Startup & Build Diagnostics（2026-10-19 从 `build-run-and-launch-verification.md` 提炼·CRITICAL）

**“启动成功”必须有客观证据，不能以构建通过代替**：主窗口句柄非零 / 窗口标题符合预期 / 进程响应且有可见 shell / 无启动异常。四项任一不满足 = 未验证。

**排查顺序（照这个走，不靠猜）**：
1. 先分清**环境问题**还是**应用启动崩溃**。
2. 进程在出窗口前就退出 → 依次看：`App.xaml` → 合并资源字典 → converters → `MainWindow` → 启动期用到的服务。
3. 怀疑启动/清单问题 → **与同打包模式的 `dotnet new winui` 全新脚手架对比**（最快隔离手段，比大幅手术快得多）。
4. `MSB3073` / `XamlCompiler.exe` 这类不透明错误 → **先简化回模板生成的启动与共享资源形态**，再逐步加回；最小 `App.xaml` + 最小 `MainWindow` 是合法隔离步骤。
5. 诊断信息看起来陈旧或与当前文件不符 → **先 clean build 一次**，再动手。
6. 长期修法是把共享资源恢复到模板形态，**不是把样式拆成内联**。

**六条高频坑**（每条都真实踩过）：
- `dotnet run` 报 bootstrapper / deployment / COM activation 错 → **不是代码 bug，是启动路径或打包方式选错了**。
- **unpackaged 下 `ApplicationData.Current` 会挂**，即使编译完全通过——所有依赖包身份的 API（持久化/通知/存储/激活）都要 guard 或替换。
- **任何 CPU 有歧义时，本地验证用 `x64`**。
- **重建前先停旧实例**（旧进程会锁输出文件）。
- 验完后**留一个成功实例开着给用户看**（除非用户明确不要或它阻碍下一步）。
- 精简密集区块时**先删冗余外层表面，再加自适应规则**——层数越少，跨断点越干净。

**自适应写法的三条判据**：按**有效像素**而非设备假设设计；**最小支持宽度必须完全可用**；窄宽时**减控件**（次要项下沉到 shell 或收进 overflow）而不是把桌面多栏压扁。断点意图要写清：货架何时变堆叠、页脚何时丢非必要项、页面何时从桌面画布变单列。
