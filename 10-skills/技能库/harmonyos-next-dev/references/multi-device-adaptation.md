# 多设备适配参考

## 概述

HarmonyOS 应用需要适配手机、平板、折叠屏、2in1 设备等多种屏幕形态。ArkUI 提供了断点系统、响应式布局、栅格策略等组件。

## 断点系统

```typescript
// 断点常量（通过 $breakpoint 获取）
// sm: 0-320vp（小屏手机）
// md: 321-600vp（大屏手机/小平板）
// lg: 601-840vp（平板/折叠屏展开）
// xl: 841+（2in1/大屏平板）

@Entry
@Component
struct AdaptiveLayout {
  // 监听断点变化
  @State currentBreakpoint: string = 'sm';

  aboutToAppear() {
    this.currentBreakpoint = this.getUIContext()?.getBpSync() || 'sm';
  }

  get isTablet(): boolean {
    return this.currentBreakpoint === 'lg' || this.currentBreakpoint === 'xl';
  }

  build() {
    Column() {
      // 根据断点选择布局
      if (this.isTablet) {
        this.tabletLayout();
      } else {
        this.phoneLayout();
      }

      Text(`当前断点: ${this.currentBreakpoint}`)
        .fontSize(12)
        .margin({ top: 8 })
    }
    .width('100%')
    .height('100%')
    .onBreakpointChange((bp: string) => {
      this.currentBreakpoint = bp;
    })
  }

  @Builder
  phoneLayout() {
    Column() {
      Text('Phone Layout')
      // 单列布局
    }
  }

  @Builder
  tabletLayout() {
    Row() {
      Text('Tablet Layout')
      // 多列布局
    }
  }
}
```

## 响应式布局

```typescript
// 1. 百分比宽度
Text('自适应宽度').width('50%')

// 2. layoutWeight 分配剩余空间
Row() {
  Text('左').layoutWeight(1)   // 1/3
  Text('中').layoutWeight(2)   // 2/3
  Text('右').layoutWeight(1)   // 1/3
}

// 3. constrainSize 约束
Flex() {
  Text('自适应')
}
.constraintSize({
  minWidth: 100,
  maxWidth: 400,
  minHeight: 40
})

// 4. AspectRatio 保持比例
Image($r('app.media.photo'))
  .width('100%')
  .aspectRatio(16 / 9)  // 保持 16:9
```

## Navigation 自适应

```typescript
@Entry
@Component
struct AdaptiveNavigation {
  private navStack: NavPathStack = new NavPathStack();

  build() {
    Navigation(this.navStack) {
      // Navigation 自动适配
      // - 手机：全屏推入
      // - 平板/2in1：分栏显示（左侧导航、右侧内容）
      Column() {
        ForEach(this.menuItems, (item: MenuItem) => {
          Text(item.title)
            .width('100%')
            .height(48)
            .padding(12)
            .onClick(() => {
              this.navStack.pushPath({ name: 'Detail', param: item });
            })
        })
      }
    }
    .title('主菜单')
    .hideTitleBar(false)
    // 导航栏模式
    .navBarMode(this.getCurrentNavMode())
    // 支持分栏布局
    .navBarWidth(this.isWideScreen() ? 280 : '100%')
  }

  getCurrentNavMode(): NavigationMode {
    let bp = this.getUIContext()?.getBpSync() || 'sm';
    if (bp === 'xl' || bp === 'lg') {
      return NavigationMode.SPLIT;  // 分栏模式
    }
    return NavigationMode.STACK;    // 堆叠模式
  }

  isWideScreen(): boolean {
    return ['lg', 'xl'].includes(this.getUIContext()?.getBpSync() || 'sm');
  }
}
```

## 折叠屏适配

```typescript
@Entry
@Component
struct FoldableAdaptation {
  @State isFoldable: boolean = false;
  @State isFolded: boolean = true;

  aboutToAppear() {
    // 检测折叠屏
    let uiContext = this.getUIContext();
    // 折叠状态
    uiContext?.on('foldStatusChange', (foldStatus: FoldStatus) => {
      this.isFolded = foldStatus === FoldStatus.FOLDED;
      this.isFoldable = true;
    });
  }

  build() {
    Column() {
      if (this.isFoldable) {
        if (this.isFolded) {
          // 折叠态：单列布局
          this.singleColumnLayout();
        } else {
          // 展开态：双列布局
          this.dualColumnLayout();
        }
      } else {
        // 普通手机
        this.phoneLayout();
      }
    }
  }
}
```

## 栅格策略

```typescript
// GridCol / GridRow 响应式栅格
GridRow({
  columns: { sm: 4, md: 8, lg: 12, xl: 12 },
  gutter: { x: 12, y: 12 },
  breakpoints: {
    reference: BreakpointsReference.WINDOW,
    breakpoints: [320, 600, 840]  // sm/md/lg/xl 断点
  }
}) {
  // 每个 GridCol 自动适应列数
  GridCol({ span: { sm: 2, md: 4, lg: 3 } }) {
    Text('Item 1').height(100).backgroundColor('#f5f5f5')
  }
  GridCol({ span: { sm: 2, md: 4, lg: 3 } }) {
    Text('Item 2').height(100).backgroundColor('#eee')
  }
}
```

## 尺寸单位

| 单位 | 说明 | 使用场景 |
|------|------|---------|
| vp | 虚拟像素（推荐） | 字体、布局尺寸 |
| lpx | 逻辑像素（基于设计稿） | 屏幕适配 |
| px | 物理像素（不推荐） | 极少情况 |
| % | 百分比 | 宽度占比 |
| fr | 弹性因子 | layoutWeight / Grid |

## 开发建议

1. **默认用 vp**，不要硬编码 px
2. **使用百分比宽度** 而非固定值
3. **用断点 + 栅格** 实现自适布局
4. **测试覆盖** 手机/平板/折叠屏/2in1
5. **折叠屏监听** `foldStatusChange` 事件动态调整布局

## 窗口沉浸式（edge-to-edge 真全面屏）

> 2026-10-06 实机（Pura 90 形态模拟器 1320×2856）全站沉浸式改造实测沉淀。

### 两条路线怎么选
| 方案 | 接口 | 能否让**滚动内容**延伸至避让区 | 代价 |
|------|------|------------------------------|------|
| 窗口全屏布局 | `setWindowLayoutFullScreen(true)` | ✅ 能（内容真正穿过状态栏/手势条） | 每页手动避让 |
| 组件安全区（默认） | `expandSafeArea` / `safeAreaPadding` / `background()` | ❌ 滚动内容无法延伸（仅背景） | 简单、自动适配方向/窗口模式 |

官方最佳实践**推荐组件级方案**（简单、自动适配），但若产品要的是「滚动时内容从状态栏/手势条下方穿过」的现代 edge-to-edge，**只有窗口全屏方案能做到**——此时必须逐页手动避让。

### 窗口全屏方案落地骨架（EntryAbility.onWindowStageCreate）
```typescript
const win: window.Window = windowStage.getMainWindowSync();
win.setWindowLayoutFullScreen(true);                 // 1. 全屏（布局范围扩至整屏，系统不再自动避让）
win.setWindowBackgroundColor(isDark ? '#0A0B0D' : '#F1F3F5'); // 2. 窗口背景=页面色，消冷启动/转场白边
// 3. 测量避让区（px→vp）
const top = win.getWindowAvoidArea(window.AvoidAreaType.TYPE_SYSTEM).topRect.height;
const bot = win.getWindowAvoidArea(window.AvoidAreaType.TYPE_NAVIGATION_INDICATOR).bottomRect.height;
AppStorage.setOrCreate('safe_top', win.getUIContext().px2vp(top));
AppStorage.setOrCreate('safe_bottom', win.getUIContext().px2vp(bot));
// 4. 监听避让区变化（窗口模式/旋转/折叠态）
win.on('avoidAreaChange', (d: window.AvoidAreaOptions) => { /* 按 d.type 更新 */ });
// 5. 系统栏图标色（浅底深图标 / 深底浅图标）
win.setWindowSystemBarProperties({ statusBarContentColor: isDark ? '#FFFFFF' : '#000000',
  navigationBarContentColor: isDark ? '#FFFFFF' : '#000000' });
```

### 实测硬经验（踩坑清单）
1. **时序**：`setWindowLayoutFullScreen` + 避让区测量 + 窗口背景都要放在 `loadContent` **之前**，冷启动首帧即沉浸、无跳变；`loadContent` 回调里再用 UIContext 校正一次。
2. **`getUIContext()` 在 loadContent 前可能不可用**：px→vp 回退 `display.getDefaultDisplaySync().densityPixels`（`vp = px / densityPixels`）。
3. **避让区可能为 0**（部分模拟器/无手势条设备）：务必 `vp > 0 ? vp : 0` 兜底，否则贴边/裁剪。
4. **Navigation/Tabs 底部栏自动延伸**这一行为，官方文档在「组件安全区方案」语境下描述；实测在窗口全屏方案下 Tabs 的 bar 仍会延伸到底部（图标自动避手势条），但**其内容区不会自动避让**，需在 tab 内容滚动容器手动加 `safe_top`/`safe_bottom`。
5. **程序内 `setColorMode` 切深浅色不一定触发 `onConfigurationUpdate`**：必须在切色处显式桥接刷新 `setWindowSystemBarProperties`（否则切深色后状态栏图标仍是黑色、看不清）。做法：封装 `SafeArea.syncByContext(ctx, isDark)`，Set证页切色时调用。
6. **固定元素**（FAB / 底部固定按钮 / 底部交易条 / BottomSheet 弹层）底部间距 = 原值 + `safe_bottom`；**滚动容器**首项 top = 原值 + `safe_top`、末项 bottom = 原值 + `safe_bottom`。
7. **AppBar 正确写法**：外层 `Column` 承载 `padding({top: safeTop})` + 背景（让栏背景延伸至状态栏），内层 `Row` 固定 `height_titlebar` 承载内容——若直接在固定 height 的容器上加 padding，会把内容区高度压扁。
8. **冷启动白边**：`setWindowBackgroundColor` 消除应用窗口白边，但系统**启动图** `start_window_background`（color.json，默认 #FFFFFF）是独立资源，冷启动 splash 阶段仍可能白闪；要彻底消除须改该资源（且深浅色需分别配置）。
9. **模拟器实测有效**：emulator (127.0.0.1:5555) 的 `TYPE_SYSTEM` / `TYPE_NAVIGATION_INDICATOR` 均返回非 0，edge-to-edge 与手势条避让均可验证（截图命令 `hdc shell snapshot_display -f <path>`，交互 `hdc shell uitest uiInput swipe/click`）。

