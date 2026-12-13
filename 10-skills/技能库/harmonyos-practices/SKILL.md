---
name: harmonyos-practices
description: HarmonyOS NEXT 开发实操指南合集——分层架构（UI/Data/Logic、MVVM、Repository）、ArkUI 布局排错（溢出/无限约束/组件变形）、hypium 单元测试与集成测试。当用户设计鸿蒙应用架构、重构项目结构、排查 ArkUI 布局问题、或编写/运行鸿蒙测试（hypium / onDeviceTest / E2E）时触发。
---

# HarmonyOS NEXT 实操指南

四大实操主题合一：**架构分层** · **布局排错** · **单元测试** · **集成测试**。
（离线 API 参考见 `harmonyos-docs`；DevEco 自动化见 `harmony-next`；项目知识包见 `harmonyos-development`。）

---

## 一、架构分层（UI / Data / Logic）

严格关注点分离；**禁止**在 UI 组件里混业务逻辑或数据获取。

### 三层职责

| 层 | 内容 | 要点 |
|---|---|---|
| **UI（表现层）** | MVVM：Views + ViewModels | View 只做布局与简单交互；用 `@ComponentV2`；数据由 `@Param` 传入。ViewModel 用 `@ObservedV2`+`@Trace` 暴露状态，构造注入 Repository |
| **Data（数据层）** | Services + Repositories | Service 是无状态工具类（HTTP/DB/系统能力），返回原始模型；Repository 消费 Service、转领域模型、管缓存/离线/重试 |
| **Logic（领域层，可选）** | Use Cases | **仅当**逻辑复杂或跨 ViewModel 复用时才加；置于 ViewModel 与 Repository 之间 |

### 推荐项目结构

```text
entry/src/main/ets/
├── data/  (models/ repositories/ services/)
├── domain/ (models/ use_cases/)
└── ui/    (core/  features/[feature]/view_models|views)
```

### 实现一个新功能（清单）

- [ ] 1. 定义 Domain Models（`@ObservedV2`+`@Trace`，与后端解耦）
- [ ] 2. 实现 Services（HTTP / DB / 系统能力）
- [ ] 3. 实现 Repositories（转领域模型 + 缓存/错误处理）
- [ ] 4. 评估是否需要 Logic 层（复杂→UseCase；简单 CRUD→跳过）
- [ ] 5. 实现 ViewModel（注入 Repository/UseCase，暴露状态与命令）
- [ ] 6. 实现 View（`@ComponentV2`，`@Param` 收数据，`@Event` 回调）
- [ ] 7. 注入依赖（EntryAbility 或全局单例）
- [ ] 8. 验证测试（跑单元测试）

### 关键代码模式

**Service（原始 API 交互）**

```typescript
import { http } from '@kit.NetworkKit';
export class ApiClient {
  async fetchUser(id: number): Promise<UserApiModel> {
    let req = http.createHttp();
    try {
      let r = await req.request(`${BASE}/user/${id}`, {
        method: http.RequestMethod.GET,
        expectDataType: http.HttpDataType.OBJECT,
        connectTimeout: 15000, readTimeout: 15000
      });
      if (r.responseCode === 200) return r.result as UserApiModel;
      throw new Error(`请求失败: ${r.responseCode}`);
    } finally { req.destroy(); }   // ← 必须 destroy
  }
}
```

**Repository（单一数据源 + 缓存 + 模型转换）**

```typescript
export class UserRepository {
  private cached: User | null = null;
  constructor(private apiClient: ApiClient) {}
  async getUser(id: number): Promise<User> {
    if (this.cached?.id === id) return this.cached;
    const m = await this.apiClient.fetchUser(id);
    this.cached = new User(m.id, m.full_name, m.avatar_url, m.created_at); // 字段清洗
    return this.cached;
  }
}
```

**ViewModel（状态 + 加载/错误）**

```typescript
@ObservedV2
export class ProfileViewModel {
  @Trace user: User | null = null;
  @Trace isLoading = false;
  @Trace errorMessage = '';
  constructor(repo: UserRepository) { this.useCase = new GetUserProfileUseCase(repo); }
  async loadProfile(id: number) {
    this.isLoading = true; this.errorMessage = '';
    try { this.user = await this.useCase.execute(id); }
    catch (e) { this.errorMessage = (e as Error).message; }
    finally { this.isLoading = false; }
  }
}
```

**View（精简，`@Param` 收 + `@Event` 回）**

```typescript
@ComponentV2
export struct ProfileView {
  @Param viewModel: ProfileViewModel = ...;
  @Event onNavigateBack: () => void = () => {};
  aboutToAppear() { this.viewModel.loadProfile(1); }
  build() { /* 只做布局：加载态 / 错误态 / 数据态 */ }
}
```

**依赖注入**：HarmonyOS 无内置 DI 容器 → 用**全局单例工厂**；跨组件共享状态用 `@Provider`/`@Consumer`。每次创建新 ViewModel 避免状态污染。

### Flutter → HarmonyOS 对照

| 概念 | Flutter | HarmonyOS |
|---|---|---|
| 状态管理 | ChangeNotifier | `@ObservedV2`+`@Trace`+`@ComponentV2` |
| 依赖注入 | provider / get_it | 手动单例 或 `@Provider`/`@Consumer` |
| UI 组件 | StatelessWidget | `@ComponentV2` struct |
| 传参 | 构造参数 | `@Param`（↓）+ `@Event`（↑） |
| 网络 | http package | `@kit.NetworkKit` |
| 本地存储 | shared_preferences | `@kit.ArkData`(preferences) |
| 数据库 | sqflite | `@kit.ArkData`(relationalStore) |
| 路由 | go_router | `Navigation`+`NavPathStack` |
| 列表 | ListView.builder | `List`+`ForEach`/`LazyForEach` |

---

## 二、布局排错

规则：**父传约束 → 子算尺寸 → 父定位置**；约束链断裂即出错。

### 错误信号 → 根因

| 现象 | 根因 |
|---|---|
| List 不显示/被截断 | `List` 在 `Column` 中未指定高度约束 |
| Text 被省略号截断 | `Text` 在 `Row` 中超宽，无 `.layoutWeight()` |
| 组件溢出屏幕 | `Row`/`Flex` 子组件总宽超出父容器 |
| TextInput 宽度异常 | `TextInput` 在 `Row` 中未获确定宽度 |
| 组件不按预期拉伸 | 缺 `.layoutWeight()` / `.flexGrow()` |
| Scroll 内 Column 高度异常 | `Scroll`+`Column` 中 Column 高度未确定 |

### 约束属性速查

| 属性 | 作用 | 位置 |
|---|---|---|
| `.layoutWeight(N)` | 按权重分配 **Flex 主轴**剩余空间 | Row/Column/Flex 直接子组件 |
| `.flexShrink(N)` | 空间不足时压缩（默认 0） | Flex 子组件 |
| `.flexGrow(N)` | 空间富余时扩展（默认 0） | Flex 子组件 |
| `.constraintSize({...})` | 尺寸约束 | 任何组件 |
| `.alignSelf(ItemAlign.Stretch)` | 覆盖父对齐 | Flex 子组件 |

### 修复速查

| 问题 | 修法 |
|---|---|
| List/Scroll 在 Column 不显示 | 加 `.layoutWeight(1)` 或 `.height(X)` |
| Row 子组件溢出 | 给溢出组件加 `.layoutWeight(1)` 或 `.flexShrink(1)` |
| TextInput 在 Row 异常 | 加 `.layoutWeight(1)` |
| 组件不拉伸 | 加 `.layoutWeight(1)`，确认父容器是 Flex/Row/Column |
| Scroll+Column 嵌套 | Column 靠内容撑开，**不要**加 `.layoutWeight()`；Scroll 本身要高度 |

### 核心原则

1. **弹性属性只对 Flex 直接子组件生效**（Row/Column/Flex）。
2. **Scroll 不是 Flex**：其子组件不能用 `.layoutWeight()`。
3. **优先百分比**：`.width('100%')` > `.layoutWeight(1)`。
4. **TextInput 在 Row 必加 `.layoutWeight(1)`**。
5. 每个修复后用 Previewer 多设备（手机/平板/折叠屏）验证。

---

## 三、单元测试（hypium）

- **目录**：`entry/src/test/`，文件名 `*.test.ts` / `*.test.ets`
- **装依赖**：`ohpm install --save-dev @ohos/hypium`
- **运行**：`hvigorw onDeviceTest -p module=entry`（加 `-p coverage=true` 出覆盖率）
- **限制**：本地 JS 引擎，**不能访问系统 API / 真实 DB / HTTP**（用 Mock）

### 核心 API

| 概念 | 说明 |
|---|---|
| `describe(name, fn)` | 测试套件（分组） |
| `it(name, filter, fn)` | 用例；`filter`：0=运行 / 1=跳过 / 2=仅此用例 |
| `expect(v)` | 断言入口 |
| `beforeAll/afterAll` | 套件级钩子 |
| `beforeEach/afterEach` | 用例级钩子 |

**断言**：`assertEqual` / `assertDeepEquals` / `assertNull` / `assertNotNull` / `assertTrue` / `assertFalse` / `assertLarger` / `assertSmaller` / `assertThrowError` / `assertContain`

### 工作流

- [ ] 1. 确定测试目标（ViewModel / Repository / 工具函数）
- [ ] 2. `src/test/` 建 `xxx.test.ts`
- [ ] 3. `describe()` 包裹
- [ ] 4. 测初始状态
- [ ] 5. 测交互/逻辑（调方法验 `@Trace` 属性）
- [ ] 6. 测边界/错误
- [ ] 7. 运行
- [ ] 8. 反馈循环至全绿

### 测试策略速查

| 目标 | 策略 |
|---|---|
| ViewModel | 实例化 → 调方法 → 断言 `@Trace` 属性 |
| Repository | Mock Service → 验 API→Domain 转换 + 缓存 |
| UseCase | Mock Repository → 验业务规则 + 异常 |
| 工具函数 | 直接调用 → 边界值 + 异常输入 |
| Service | Mock HTTP → 验请求参数 + 错误码 |

```typescript
import { describe, it, expect } from '@ohos/hypium';
class MockApiClient extends ApiClient {           // Mock 依赖
  async fetchUser(id: number): Promise<UserApiModel> { return { id: 1, full_name: '张三', avatar_url: '', created_at: 0 }; }
}
describe('UserRepository', () => {
  it('should_transform_fields', 0, async () => {
    const repo = new UserRepository(new MockApiClient());
    const u = await repo.getUser(1);
    expect(u.name).assertEqual('张三');            // full_name → name
  });
});
```

---

## 四、集成测试（hypium + hdc，真机/模拟器）

- **目录**：`entry/src/ohosTest/ets/test/`，文件名 `*.test.ets`
- **运行**：`hvigorw onDeviceTest -p module=entry`
- **设备**：`hdc list targets`；日志 `hdc hilog -T hypium`
- **特点**：真机环境，**可访问系统 API / 真实 RDB / 真实网络**；**无 Widget 级交互 API**（不像 Flutter 的 `tester.tap()`），靠"直接调组件方法 + 系统 API"验流程

### 单元测试 vs 集成测试

| 维度 | 单元 (`src/test/`) | 集成 (`src/ohosTest/`) |
|---|---|---|
| 环境 | 本地 JS 引擎 | 真机/模拟器 |
| 系统 API | ❌ | ✅ |
| DB/HTTP | Mock | 真实 |
| `getContext()` | ❌ 需注入 | ✅ 可用 |
| 速度 | 毫秒 | 秒 |

### 适合集成的场景

DB CRUD 全流程 · Preferences 持久化 · HTTP API 集成 · 跨 Ability 跳转（Want 传参）· 文件读写 · 权限流程。
**不适合**：纯逻辑（用单元测试）、UI 样式（用 Previewer）、第三方 SDK（Demo 手验）。

### 数据准备 / 清理

```typescript
beforeAll(async () => { rdbStore = await relationalStore.getRdbStore(getContext(), { name: 'test.db', securityLevel: relationalStore.SecurityLevel.S1 }); });
afterAll(async () => { if (rdbStore) { await rdbStore.executeSql('DELETE FROM users'); await rdbStore.close(); } });
```

### 常见问题

| 问题 | 解决 |
|---|---|
| `onDeviceTest` 找不到设备 | `hdc list targets` 确认 |
| 测试超时 | 异步用例用 `async/await` |
| `getContext()` 不可用 | 仅 `ohosTest` 目录有 Context |
| 套件未加载 | 检查入口文件是否导入并调用测试函数 |
| 覆盖率空 | 加 `-p coverage=true` |

---

## 通用原则（四主题共享）

1. **数据单向流动**：Service → Repository → (UseCase) → ViewModel → View。
2. **View 精简**：不写业务逻辑、不直接调 Service/Repository。
3. **单一数据源**：Repository 是数据唯一入口，缓存在此统一管理。
4. **验证优先**：改布局 → Previewer 多设备验；改逻辑 → hypium 测试；改流程 → 集成测试。
5. **DI 从简**：单例工厂够用，别引入重框架。
