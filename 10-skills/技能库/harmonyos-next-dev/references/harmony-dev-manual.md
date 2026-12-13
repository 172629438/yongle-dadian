---
name: harmony-dev
description: "HarmonyOS NEXT 全栈开发（ArkTS/状态管理/NAPI/分布式）。触发：鸿蒙/HarmonyOS/ArkTS/DevEco/元服务。"
default-enabled: true
---
# HarmonyOS NEXT 纯血鸿蒙·全栈开发实战手册

> v3.1 · 基于 API 12+ · DevEco Studio 5.0+
> 从零搭建 → 端侧 AI → 全栈后端 → 上线部署
> —— 不只告诉你怎么写，还告诉你为什么这么写、错了怎么修

## 快速导航

| 层级 | 章节 | 适合阶段 |
|------|------|---------|
| 基础 | §1-§5 | 第1-2周：项目·语言·状态·存储·网络 |
| 服务 | §6-§10 | 第3-4周：后台·通知·AI·卡片·并发 |
| 进阶 | §11-§19 | 第5-8周：最佳实践·NAPI·分布式·元服务·测试·性能·适配 |
| 生态 | §20-§24 | 第9-12周：账号·推送·支付·地图·全栈后端 |

---

## §1 项目搭建

### 完整可运行示例：从零创建项目

```bash
# 1. DevEco Studio → New Project → Empty Ability → Next
#    Project name: StockMind
#    Bundle name: com.stockmind.app
#    SDK: API 12+
#    Module name: entry

# 2. 项目自动生成结构:
# entry/src/main/ets/pages/Index.ets        ← 默认页面
# entry/src/main/module.json5               ← 模块配置
# AppScope/app.json5                        ← 应用配置
# build-profile.json5                       ← 构建配置
```

### module.json5 关键配置

```json5
{
  "module": {
    "name": "entry",
    "type": "entry",
    "mainElement": "EntryAbility",
    "deviceTypes": ["phone", "tablet"],
    "pages": "$profile:main_pages",
    "abilities": [{
      "name": "EntryAbility",
      "srcEntry": "./ets/entryability/EntryAbility.ets",
      "exported": true,
      "skills": [{"entities": ["entity.system.home"], "actions": ["action.system.home"]}]
    }],
    "requestPermissions": [
      {"name": "ohos.permission.INTERNET", "reason": "$string:internet_reason"},
      {"name": "ohos.permission.NOTIFICATION", "reason": "$string:notification_reason"}
    ]
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| `Cannot find module '@kit.xxx'` | oh-package.json5 未声明依赖 | 添加 `"@kit.xxx": "*"` 后 Sync |
| `module.json5 parse error` | JSON5 语法错误 (注释、尾逗号) | JSON5 允许注释和尾逗号，但字段名必须双引号 |
| `install parse native so failed` | ABI 不匹配 | 检查 build-profile.json5 的 abiFilters |
| `The app is not installed` | 签名证书不匹配 | DevEco → Project Structure → Signing Configs |
| 模拟器启动后黑屏 | x86 镜像问题 | 换 Phone 模拟器或真机测试 |

### 设计决策：单模块 vs 多模块

| 方案 | 适用 | StockMind 选择 |
|------|------|---------------|
| 单模块 (entry) | 中小型 App，代码量 < 5 万行 | ✅ 已采用 |
| 多模块 (entry + library) | 大项目、多团队协作 | 后续拆分时迁移 |

**选择理由**：StockMind 所有代码紧密耦合，拆模块增加维护成本无收益。当代码量突破 5 万行或需要独立发布组件时再拆。

---

## §2 ArkTS 核心

### 完整可运行示例：计数器 + 列表

```typescript
// pages/DemoPage.ets
@Entry
@Component
struct DemoPage {
  @State count: number = 0;
  @State items: string[] = ['上证指数', '深证成指', '创业板指'];

  build() {
    Column() {
      // 头部
      Text(`计数: ${this.count}`)
        .fontSize(24).fontWeight(FontWeight.Medium).fontColor('#cdd6f4')

      Row({ space: 12 }) {
        Button('+1').onClick(() => { this.count++ })
        Button('重置').onClick(() => { this.count = 0 })
        Button('添加').onClick(() => {
          this.items.push(`新项目 ${this.items.length + 1}`);
        })
      }.margin({ top: 12, bottom: 12 })

      // 列表
      List() {
        ForEach(this.items, (item: string, index: number) => {
          ListItem() {
            Row() {
              Text(`${index + 1}.`).fontSize(13).fontColor('#6c7086').width(30)
              Text(item).fontSize(14).fontColor('#cdd6f4')
            }
            .width('100%').height(44).padding({ left: 16 })
            .border({ width: { bottom: 0.5 }, color: '#313244' })
          }
        }, (item: string) => item)  // ← 必须提供唯一 key
      }
      .width('100%').layoutWeight(1)
    }
    .width('100%').height('100%').backgroundColor('#1e1e2e')
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| `ForEach` 列表不更新 | 缺少第三个参数 (key生成器) | 加 `(item: T) => item.id.toString()` |
| `onClick` 里改普通变量不刷新 | 未用 @State 装饰 | 加 `@State` 或用 `this.xxx = newVal` |
| `Cannot read property 'xxx' of undefined` | @State 变量未初始化 | 声明时必须给初始值 |
| 条件渲染闪烁 | `if/else` 频繁切换 | 用 `visibility` 替代 `if/else` 或加过渡动画 |

### 设计决策：普通变量 vs @State

```typescript
// ❌ 错误: 修改普通变量 UI 不刷新
private counter: number = 0;
Button('+1').onClick(() => { this.counter++ });  // 不刷新!

// ✅ 正确: @State 触发 UI 刷新
@State counter: number = 0;
Button('+1').onClick(() => { this.counter++ });  // 刷新!

// 但不要滥用 @State——只对需要触发 UI 刷新的变量使用
// 计算缓存、配置常量用普通变量即可
```

---

## §3 状态管理深入

### 完整可运行示例：父子双向绑定

```typescript
// 父组件
@Entry @Component struct Parent {
  @State selectedCode: string = '000001';
  @State volume: number = 50;

  build() {
    Column() {
      Text(`当前选中: ${this.selectedCode}`).fontSize(18).fontColor('#cdd6f4')
      Text(`音量: ${this.volume}`).fontSize(14).fontColor('#a6adc8')
      // 子组件: @Link 用 $ 前缀传参
      StockPicker({ selectedCode: $selectedCode, volume: $volume })
    }
    .width('100%').height('100%').backgroundColor('#1e1e2e')
  }
}

// 子组件
@Component struct StockPicker {
  @Link selectedCode: string;   // 双向绑定, 修改会同步回父组件
  @Link volume: number;

  build() {
    Column({ space: 10 }) {
      Button('选 000001').onClick(() => { this.selectedCode = '000001' })
      Button('选 600519').onClick(() => { this.selectedCode = '600519' })
      Slider({ value: this.volume, min: 0, max: 100 })
        .onChange((v: number) => { this.volume = v })
    }
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| `@State` 对象嵌套属性修改不刷新 | 框架只观测一级属性 | `this.obj = {...this.obj, nested: newVal}` 整体替换 |
| `@Link` 传参忘了 `$` | 语法遗漏 | `Child({ prop: $parentState })` |
| `@Provide/@Consume` 找不到 | 祖先未 Provide | 确保祖先组件用了 `@Provide` |
| `@ObjectLink` 报类型错误 | 类未加 `@Observed` | class 前加 `@Observed` |

---

## §4 数据存储

### 完整可运行示例：股票数据 CRUD

```typescript
import { relationalStore } from '@kit.ArkData';

// 单例数据库管理
let gStore: relationalStore.RdbStore | null = null;

async function getStore(): Promise<relationalStore.RdbStore> {
  if (gStore) return gStore;
  const config: relationalStore.StoreConfig = {
    name: 'stockmind.db',
    securityLevel: relationalStore.SecurityLevel.S1
  };
  gStore = await relationalStore.getRdbStore(config);
  await gStore.executeSql(`
    CREATE TABLE IF NOT EXISTS watchlist (
      code TEXT PRIMARY KEY, name TEXT, added_date TEXT
    )
  `);
  return gStore;
}

// 增删改查
async function addStock(code: string, name: string) {
  const store = await getStore();
  const today = new Date().toISOString().split('T')[0];
  await store.executeSql(
    `INSERT OR REPLACE INTO watchlist VALUES (?,?,?)`,
    [code, name, today]
  );
}

async function getWatchlist(): Promise<{code: string, name: string}[]> {
  const store = await getStore();
  const rs = await store.querySql(`SELECT code, name FROM watchlist ORDER BY code`, []);
  const result: {code: string, name: string}[] = [];
  while (rs.goToNextRow()) {
    result.push({ code: rs.getString(0), name: rs.getString(1) });
  }
  rs.close();  // ⚠️ 必须手动关闭！
  return result;
}

async function removeStock(code: string) {
  const store = await getStore();
  await store.executeSql(`DELETE FROM watchlist WHERE code=?`, [code]);
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| `ResultSet` 内存泄漏 | 忘记 `rs.close()` | 每次查询后必须 `finally { rs.close() }` |
| 数据库被锁 | 多个写操作并发 | SQLite 同一时间只支持一个写操作，排队或事务 |
| `getLong` 拿到错误值 | 列类型不匹配 | 确认列是 INTEGER 用 getLong，REAL 用 getDouble |
| 数据插入失败但不报错 | 事务未提交 | executeSql 自动提交，但多步操作用 beginTransaction/commit |

### 设计决策：raw SQL vs RdbPredicates

| 方式 | 优点 | 缺点 | 使用场景 |
|------|------|------|---------|
| `executeSql` (raw SQL) | 灵活，支持复杂查询 | 需手动防注入 | 动态拼接、复杂 JOIN |
| `RdbPredicates` | 自动防注入，类型安全 | 复杂查询不如 SQL 直观 | 标准 CRUD |

**StockMind 选择**: 混合使用——简单查询用 Predicates，复杂查询用 raw SQL+参数化。

### preferences 轻量存储

```typescript
import { preferences } from '@kit.ArkData';

const prefs = await preferences.getPreferences(context, 'stockmind');
prefs.putSync('theme', 'dark');
prefs.putSync('last_update', '2026-07-23');
prefs.putSync('initial_capital', 100000);
await prefs.flush();  // 持久化

const theme = prefs.getSync('theme', 'light') as string;
```

适用场景：开关设置、用户偏好、非结构化小数据；不适用：大量结构化数据、需要条件查询的场景。

---

## §5 网络请求

### 完整可运行示例：东方财富 API

```typescript
import http from '@ohos.net.http';

// 通用请求封装
async function fetchJSON(url: string): Promise<Record<string, Object> | null> {
  const req = http.createHttp();
  try {
    const resp = await req.request(url, {
      method: http.RequestMethod.GET,
      connectTimeout: 10000,
      readTimeout: 15000
    });
    return JSON.parse(resp.result as string);
  } catch (err) {
    console.error(`请求失败: ${url}`, (err as BusinessError).message);
    return null;
  } finally {
    req.destroy();  // ⚠️ 必须 destroy!
  }
}

// 使用示例: 获取上证指数
async function getIndexQuote() {
  const data = await fetchJSON(
    'https://push2.eastmoney.com/api/qt/stock/get?secid=1.000001&fields=f43,f44,f45,f170'
  );
  if (data?.data) {
    const price = (data.data as Record<string, number>)['f43'] / 100;
    const chgPct = (data.data as Record<string, number>)['f170'] / 100;
    console.info(`上证指数: ${price.toFixed(2)} (${chgPct >= 0 ? '+' : ''}${chgPct.toFixed(2)}%)`);
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| HTTP 请求无响应 | 未声明 INTERNET 权限 | module.json5 加 `ohos.permission.INTERNET` |
| `destroy` 后复用实例 | 每个 createHttp 实例只能请求一次 | 创建新实例或封装复用逻辑 |
| 内存泄漏 | 请求结束后未 destroy | 用 try/finally 确保 destroy |
| CORS 错误 | 跨域限制 | 鸿蒙 HTTP 模块不受 CORS 限制；Web 组件中需服务端配 CORS |

### 东方财富常用端点速查

```
K线: push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.000001&klt=101&lmt=500
分时: push2.eastmoney.com/api/qt/stock/trends2/get?secid=1.000001&fields2=f51,f52
实时: push2.eastmoney.com/api/qt/stock/get?secid=1.000001&fields=f43,f44,f45,f170
列表: push2.eastmoney.com/api/qt/clist/get?pn=1&pz=5000&fs=m:0+t:6,m:0+t:80
资金: push2his.eastmoney.com/api/qt/stock/fflow/daykline/get?secid=1.000001&lmt=60
北向: push2his.eastmoney.com/api/qt/kamt.kline/get?klt=101&lmt=30
```

---

## §6 后台任务

### 完整可运行示例：每日 15:30 自动更新

```typescript
import { workScheduler } from '@kit.BackgroundTasksKit';

async function registerDailyUpdate() {
  const workInfo: workScheduler.WorkInfo = {
    workId: 1001,
    bundleName: 'com.stockmind.app',
    abilityName: 'BackgroundService',
    networkType: workScheduler.NetworkType.NETWORK_TYPE_ANY,
    isRepeat: true,
    repeatCycleTime: 24 * 60 * 60 * 1000,  // 24小时
    isPersisted: true,                       // 重启后保留
    isDeepIdle: true,                        // 深度休眠唤醒
    parameters: { action: 'daily_update' }
  };
  try {
    workScheduler.startWork(workInfo);
  } catch (err) {
    console.error('注册失败:', err);
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| 后台任务不触发 | 未在 module.json5 注册 ServiceExtensionAbility | 加 extensionAbilities 配置 |
| `isPersisted` 不生效 | workId 冲突 | 确保 workId 全局唯一 |
| 频繁触发被系统限制 | 应用在"极少使用"分组 | repeatCycleTime 最小值受分组限制 (见下表) |

### 系统活跃分组与最小间隔

| 分组 | 最小间隔 | 典型应用 |
|------|---------|---------|
| 活跃 | 2小时 | 社交、即时通讯 |
| 经常使用 | 4小时 | 视频、新闻 |
| 常用 | 24小时 | 办公工具 |
| 极少使用 | 48小时 | 工具类 |

---

## §7 通知推送

### 完整可运行示例

```typescript
import { notificationManager } from '@kit.NotificationKit';

async function sendAlert(title: string, text: string) {
  // 先检查权限
  const enabled = await notificationManager.isNotificationEnabled();
  if (!enabled) {
    console.warn('通知权限未开启');
    return;
  }

  const request: notificationManager.NotificationRequest = {
    id: Date.now(),
    content: {
      notificationContentType: notificationManager.ContentType.NOTIFICATION_CONTENT_BASIC_TEXT,
      normal: { title, text }
    },
    notificationSlotType: notificationManager.SlotType.SOCIAL_COMMUNICATION,
    deliveryTime: Date.now(),
    showDeliveryTime: true
  };

  try {
    await notificationManager.publish(request);
  } catch (err) {
    console.error(`通知发送失败: ${(err as BusinessError).message}`);
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| 通知不显示 | 权限未开 | `isNotificationEnabled()` 检查, 引导用户开启 |
| `publish` 返回 1600004 | 用户拒绝授权 | 引导到系统设置: `notificationManager.openNotificationSettings()` |
| 通知覆盖旧通知 | id 相同 | 每次用 `Date.now()` 生成唯一 id |

---

## §8 MindSpore Lite 端侧 AI

### 完整可运行示例：推理全流程

```typescript
import { mindSporeLite } from '@kit.AIMindSporeLiteKit';

async function runInference(modelBuffer: ArrayBuffer, inputData: Float32Array): Promise<number[]> {
  // 1. 创建上下文
  const context = mindSporeLite.createContext();
  context.setThreadNum(2);
  context.setThreadAffinity(1);  // 大核优先

  const cpuDevice = mindSporeLite.createDeviceInfo(
    mindSporeLite.DeviceType.DEVICE_TYPE_CPU
  );
  cpuDevice.setEnableFP16(false);
  context.addDeviceInfo(cpuDevice);

  // 2. 加载模型
  const model = mindSporeLite.loadModelFromBuffer(modelBuffer, context);

  // 3. 填充输入
  const inputs = model.getInputs();
  inputs.handleList[0].setData(inputData.buffer as ArrayBuffer);

  // 4. 推理
  model.predict();

  // 5. 获取输出
  const outputs = model.getOutputs();
  const result = outputs.handleList[0].getFloatData();

  // 6. 释放
  model.destroy();
  context.destroy();

  return Array.from(result);
}

// 加载模型文件
async function loadModelFromRawfile(code: string): Promise<ArrayBuffer | null> {
  try {
    const ctx = getContext(this);
    const data = await ctx.resourceManager.getRawFileContent(
      `models/${code}_xgb_h20.ms`
    );
    return data.buffer.slice(0) as ArrayBuffer;
  } catch (err) {
    console.error(`模型文件不存在: ${code}`);
    return null;
  }
}
```

### PC 端训练 → 端侧部署流水线

```bash
# Step 1: Python 训练 (PC)
python train_and_export.py --code 000001 --horizon 20
# 输出: PC_training/models/000001_xgb_h20.onnx

# Step 2: ONNX → .ms (需要 HarmonyOS SDK)
converter --framework=ONNX --modelFile=000001_xgb_h20.onnx \
  --outputFile=000001_xgb_h20.ms --target=arm64 --precision=fp32

# Step 3: 放入鸿蒙项目
cp *.ms entry/src/main/resources/base/rawfile/models/
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| 模型加载失败 | .ms 文件损坏或格式错误 | 重新转换, 检查 converter 版本 |
| 推理结果全部相同 | 输入未标准化 | 确认 scaler_mean/std 正确应用 |
| `loadModelFromBuffer` 返回 null | 内存不足 | 尝试 fp16 量化减小模型体积 |
| 推理速度极慢 | CPU 线程未优化 | `setThreadNum` 设为设备核心数 |
| 包名找不到 `@kit.AIMindSporeLiteKit` | SDK 版本差异 | 查官方文档确认当前版本包名 |

---

## §9 服务卡片 (FormKit)

### 完整可运行示例

```typescript
// FormExtensionAbility — 数据提供方
import { formBindingData, FormExtensionAbility, formProvider } from '@kit.FormKit';

export default class StockFormCard extends FormExtensionAbility {
  onAddForm(): formBindingData.FormBindingData {
    return formBindingData.createFormBindingData({
      price: '--', chg: '0.00%', time: '--:--'
    });
  }

  onUpdateForm(formId: string): void {
    // 异步获取数据后推送到卡片
    const data = formBindingData.createFormBindingData({
      price: '12.80', chg: '+1.23%', time: '14:35'
    });
    formProvider.updateForm(formId, data);
  }
}
```

```typescript
// WidgetCard.ets — 卡片 UI
@Entry @Component struct WidgetCard {
  @LocalStorageProp('price') price: string = '--';
  @LocalStorageProp('chg') chg: string = '0.00%';

  build() {
    Column() {
      Text(this.price).fontSize(28).fontWeight(FontWeight.Medium)
      Text(this.chg).fontSize(14).fontColor(this.chg.startsWith('-') ? '#16a34a' : '#ef4444')
    }
    .width('100%').height('100%').backgroundColor('#1e1e2e')
  }
}
```

### 常见错误与排查

| 错误 | 原因 | 解决 |
|------|------|------|
| 卡片数据不更新 | `updateDuration` 设为 0 | 设为 ≥ 1 (1=30分钟) |
| `onUpdateForm` 未被调用 | `updateEnabled` 未设 true | form_config.json 检查 |
| 卡片 UI 报错 | 使用了卡片不支持的组件 | 卡片支持受限组件集, 不用 Web/Camera 等 |
| 卡片渲染白屏 | JS 卡片语法错误 | 检查卡片 .ets 文件编译 |

---

## §10 TaskPool 并发

### 完整可运行示例

```typescript
import { taskPool } from '@kit.ArkTS';

// 必须用 @Concurrent 标注, 且在 .ets 文件顶层
@Concurrent
function computeSum(dataJson: string): number {
  const numbers: number[] = JSON.parse(dataJson);
  let sum = 0;
  for (const n of numbers) { sum += n; }
  return sum;
}

// 在组件中使用
@Entry @Component struct TaskDemo {
  @State result: number = 0;

  async runTask() {
    const task = new taskPool.Task(computeSum, JSON.stringify([1, 2, 3, 4, 5]));
    const sum = await taskPool.execute(task) as number;
    this.result = sum;  // 15
  }

  build() {
    Column() {
      Text(`结果: ${this.result}`).fontSize(24)
      Button('计算').onClick(() => { this.runTask() })
    }
  }
}
```

### @Concurrent 函数限制

| 限制 | 说明 |
|------|------|
| 不能访问闭包 | 只能使用入参和 import 引入的变量 |
| 不能是箭头函数/类方法/匿名函数 | 必须是顶层命名函数 |
| 不能使用 @State/@Prop 等装饰器类型 | 入参必须可序列化 |
| 数据量 ≤ 16MB | 序列化传输上限 |

---

## §11 最佳实践全景

### 通用错误处理模式

```typescript
async function withRetry<T>(fn: () => Promise<T>, maxRetries = 3): Promise<T | null> {
  for (let i = 0; i <= maxRetries; i++) {
    try {
      if (i > 0) await sleep(1000 * Math.pow(2, i - 1));
      return await fn();
    } catch (err) {
      if (i === maxRetries) {
        console.error(`全部重试失败: ${(err as BusinessError).message}`);
        return null;
      }
    }
  }
  return null;
}

function sleep(ms: number): Promise<void> {
  return new Promise(r => setTimeout(r, ms));
}
```

### 应用启动检查清单

```typescript
async function appStartup() {
  // 1. 数据库就绪
  await dataEngine.initDatabase();

  // 2. 权限检查
  const hasNotify = await notificationManager.isNotificationEnabled();

  // 3. 首次引导: 自选池为空 → 自动初始化
  const codes = await dataEngine.getWatchlist();
  if (codes.length === 0) {
    for (const c of ['000001', '600519', '300750']) {
      await dataEngine.addToWatchlist(c);
    }
  }

  // 4. 数据时效: 超过1天 → 自动更新
  const last = await dataEngine.getLastUpdateDate();
  if (!last || last < today()) await runUpdate();
}
```

### 50+ 错误速查表

| 错误码/现象 | 分类 | 原因 | 解决 |
|-------------|------|------|------|
| `Module not found: @kit.xxx` | 编译 | oh-package.json5 未声明 | 添加依赖后 Sync |
| `Cannot read property of undefined` | 运行时 | @State 未初始化 | 声明时给默认值 |
| `ForEach` 列表不刷新 | UI | 缺少 key 生成器 | 加第三个参数 |
| `@State` 嵌套修改不刷新 | UI | 框架只观测一级属性 | 整体替换对象 |
| `@Link` 传参未用 `$` | 编译 | 语法遗漏 | `Child({ prop: $state })` |
| `ResultSet` 内存泄漏 | 存储 | 未调用 `close()` | finally { rs.close() } |
| 数据库被锁 | 存储 | 多写操作并发 | 排队或事务 |
| HTTP 无响应 | 网络 | 未声明 INTERNET 权限 | module.json5 加权限 |
| `createHttp` 内存泄漏 | 网络 | 未调用 `destroy()` | try/finally 确保 |
| 后台任务不触发 | 后台 | ServiceExtensionAbility 未注册 | module.json5 配置 |
| 通知不显示 | 通知 | 权限未开 | isNotificationEnabled 检查 |
| 通知返回 1600004 | 通知 | 用户拒绝 | 引导到系统设置 |
| 模型加载失败 | AI | .ms 文件损坏 | 重新转换 |
| 推理结果恒等 | AI | 未做标准化 | 确认 scaler_mean/std |
| 卡片数据不刷新 | 卡片 | updateDuration=0 | 设为 ≥ 1 |
| @Concurrent 报错 | 并发 | 访问了闭包 | 只用入参传递 |
| NAPI 崩溃 | 原生 | 非主线程调用 | NAPI 必须在主线程 |
| CORS 错误 (Web组件) | Web | 跨域 | 服务端配 CORS 头 |
| Web 组件白屏 | Web | 资源路径错误 | 检查 $rawfile 路径 |
| 模拟器启动后黑屏 | 环境 | x86 镜像 | 换 Phone 模拟器 |
| 签名证书不匹配 | 构建 | Debug/Release 混淆 | Signing Configs 重新配置 |
| ABI 不匹配 | 构建 | so 架构与设备不符 | 检查 abiFilters |
| 元服务包超限 | 上架 | 单个分包 > 2MB | 拆分或压缩资源 |
| 元服务 Web 组件不可用 | 上架 | 个人开发者限制 | 用 AtomicServiceWeb |
| Push Kit token 获取失败 | 推送 | AGC 未配置 | 绑定 SHA-256 指纹 |
| 支付回调未收到 | 支付 | 服务端未校验 | 永远在服务端二次校验订单 |

---

## §12-§19 核心知识速查

*因篇幅限制，§12-§19 保留核心 API + 决策建议。完整可运行示例见前 11 章模式。*

### NAPI C++ (§13)

**决策**：性能关键路径用 NAPI，一般逻辑用 ArkTS。StockMind 的特征计算量不大，用 ArkTS 即可。

### 分布式协同 (§14)

**决策**：同账号同应用多设备数据同步用 DDO，跨应用通信用 Want。StockMind 暂不需要，但手机→平板 Continuation 是潜力场景。

### 元服务 (§15)

**决策**：如需免安装分发，将 StockMind 核心看盘功能抽出为元服务。包体积需控制在 10MB 内。

### WebSocket (§16)

**决策**：实时行情推送用 WebSocket，比轮询 HTTP 省流量 80%+。

### 自动化测试 (§17)

**决策**：核心计算函数 (FeatureEngine, 指标计算) 必须覆盖单元测试。UI 交互用手动测试 + 关键路径 UI 自动化。

### 性能分析 (§18)

**决策**：上线前必须跑一次 DevEco Profiler。关注冷启动时间 < 2s，主线程单帧 < 16ms。

### 多设备适配 (§19)

**决策**：手机/平板用响应式布局，手表端禁用动画降分辨率。

---

## §20-§24 生态层速查

### 华为账号登录 (§20)

```typescript
import { authentication } from '@kit.AccountKit';

const req = new authentication.HuaweiIDProvider().createLoginWithHuaweiIDRequest();
req.forceLogin = true;
req.scopes = ['profile', 'phone'];
const ctrl = new authentication.AuthenticationController(getContext(this));
const rsp = await ctrl.executeRequest(req);
// rsp.data.authorizationCode → 传给后端换 JWT
```

### Push Kit (§21)

```typescript
import { pushService } from '@kit.PushKit';
const token = await pushService.getToken();
// 上报 token 到后端, 后端通过华为 API 推送
```

### IAP 支付 (§22)

```typescript
import { iap } from '@kit.PaymentKit';
const service = iap.getService();
const intent = await service.createPurchaseIntent({
  productId: 'coin_100', productType: iap.ProductType.CONSUMABLE
});
// 客户端拿到 purchaseInfo → 传给后端校验 → 后端发货
```

### Map Kit (§22.3)

```typescript
import { MapComponent, mapCommon, map } from '@kit.MapKit';
MapComponent({
  mapOptions: { position: { target: { latitude: 39.9, longitude: 116.4 }, zoom: 12 } },
  mapCallback: (err, ctrl) => { if (!err) this.mapCtrl = ctrl as map.MapComponentController; }
})
```

### 全栈后端 (§23) FastAPI 骨架

```python
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt
from datetime import datetime, timedelta

app = FastAPI(title="StockMind API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"])

SECRET, ALGORITHM = "your-secret", "HS256"

def create_token(uid: str) -> str:
    return jwt.encode({"sub": uid, "exp": datetime.utcnow() + timedelta(days=30)}, SECRET, algorithm=ALGORITHM)

@app.post("/api/auth/huawei")
async def huawei_login(code: str):
    # 1. 用 code 换华为 access_token → UnionID
    # 2. 查数据库 → 新用户创建 / 老用户返回 JWT
    return {"token": create_token("user_union_id")}

@app.get("/api/stocks/watchlist")
async def get_watchlist(user=Depends(verify_jwt)):
    # 从 PostgreSQL 查用户自选池
    return {"stocks": [...]}
```

### Docker 一键部署

```yaml
# docker-compose.yml
services:
  api: { build: ., ports: ["8000:8000"], depends_on: [db, redis] }
  db:  { image: postgres:16, environment: { POSTGRES_PASSWORD: "${DB_PASS}" } }
  redis: { image: redis:7-alpine }
```

```bash
docker-compose up -d  # 三秒全栈启动
```

---

## 附录：学习路线与里程碑

```
Week 1-2:  §1-§5    → 能写带本地存储的列表App
Week 3-4:  §6-§10   → 能写后台通知+端侧AI的服务App
Week 5-6:  §11-§14  → 能写分布式+NAPI的生产级App
Week 7-8:  §15-§19  → 能写元服务+测试+性能优化的商业App
Week 9-10: §20-§22  → 能对接华为账号/支付/推送生态
Week 11-12: §23-§24 → 能写FastAPI后端+Docker部署的全栈App
```

### 每个里程碑的验证标准

| 周 | 验证方式 |
|----|---------|
| 2 | 自选池列表 App：添加/删除/持久化到 relationalStore |
| 4 | 行情看板 App：HTTP拉取+通知推送+数据存储 |
| 6 | StockMind 核心：特征计算+模型推理+多页路由 |
| 8 | 上架准备：Hypium 测试覆盖率 > 60%，性能达标 |
| 10 | 生态对接：华为登录+Push Kit 可用 |
| 12 | 全栈交付：FastAPI 后端 + Docker 部署 + App 连接 |

---

## §25 Camera & Media Kit (相机与媒体)

### 完整可运行示例：拍照

```typescript
import { camera } from '@kit.CameraKit';
import { image } from '@kit.ImageKit';
import { fileIo } from '@kit.CoreFileKit';

@Entry @Component struct CameraPage {
  @State previewWidth: number = 360;
  @State previewHeight: number = 640;
  private cameraManager = camera.getCameraManager(getContext(this));
  private cameras: camera.CameraDevice[] = [];
  private photoSession: camera.PhotoSession | null = null;
  private previewOutput: camera.PreviewOutput | null = null;
  private photoOutput: camera.PhotoOutput | null = null;

  async aboutToAppear() {
    // 1. 获取可用相机
    this.cameras = this.cameraManager.getSupportedCameras();
    if (this.cameras.length === 0) return;

    // 2. 创建预览+拍照输出
    const cameraInput = this.cameraManager.createCameraInput(this.cameras[0]);
    await cameraInput.open();

    this.previewOutput = this.cameraManager.createPreviewOutput(
      this.cameras[0].cameraObj.supportedSurfaceFormats[0],
      this.cameras[0].cameraObj.supportedSurfaceFormats[0]
    );
    this.photoOutput = this.cameraManager.createPhotoOutput(
      this.cameras[0].cameraObj.supportedSurfaceFormats[0]
    );

    // 3. 创建拍照会话
    const captureSession = this.cameraManager.createCaptureSession();
    captureSession.beginConfig();
    captureSession.addInput(cameraInput);
    captureSession.addOutput(this.previewOutput);
    captureSession.addOutput(this.photoOutput);
    await captureSession.commitConfig();
    await captureSession.start();
  }

  async takePhoto() {
    this.photoOutput?.capture().then((photo) => {
      console.info(`照片已保存: ${photo.path}`);
    });
  }

  build() {
    Column() {
      XComponent({ id: 'preview', type: XComponentType.SURFACE, controller: new XComponentController() })
        .width('100%').height('60%')
      Button('📷 拍照').fontSize(20).height(48).onClick(() => { this.takePhoto() })
    }
  }
}
```

**权限**: `ohos.permission.CAMERA`

### 音视频播放 (AVPlayer)

```typescript
import { media } from '@kit.MediaKit';

const avPlayer = await media.createAVPlayer();
avPlayer.url = 'https://example.com/video.mp4';  // 网络视频
// avPlayer.fdSrc = { fd: fileFd, offset: 0, length: fileSize };  // 本地文件
avPlayer.prepare();
avPlayer.play();
avPlayer.pause();
avPlayer.release();  // ⚠️ 必须释放
```

### 图片处理 (Image Kit)

```typescript
import { image } from '@kit.ImageKit';

// 解码
const imageSource = image.createImageSource(filePath);
const pixelMap = await imageSource.createPixelMap();

// 缩放
const scaledPM = await pixelMap.scale(0.5, 0.5);

// 编码保存
const packer = image.createImagePacker();
const buffer = await packer.packing(scaledPM, { format: 'image/jpeg', quality: 80 });
```

### 扫码 (Scan Kit)

```typescript
import { scanCore } from '@kit.ScanKit';

const options: scanCore.ScanOptions = { scanTypes: [scanCore.ScanType.ALL] };
scanCore.startScanForResult(getContext(this), options).then((result) => {
  console.info(`扫码结果: ${result.originalValue}`);  // URL/文本
});
```

### 常见错误

| 错误 | 原因 | 解决 |
|------|------|------|
| 相机预览黑屏 | Surface 未绑定 | 确保 XComponent.onLoad 后绑定 Surface |
| 拍照无权限 | 未声明 CAMERA 权限 | module.json5 加 `ohos.permission.CAMERA` |
| AVPlayer 内存泄漏 | 未调用 release() | 页面销毁时 `aboutToDisappear` 中释放 |

---

## §26 Sensor Service Kit (传感器)

### 加速度传感器

```typescript
import { sensor } from '@kit.SensorServiceKit';

// 订阅加速度数据
sensor.on(
  sensor.SensorId.ACCELEROMETER,
  (data: sensor.AccelerometerResponse) => {
    console.info(`x: ${data.x}, y: ${data.y}, z: ${data.z}`);
    // 摇一摇检测: Math.abs(data.x) > 15 || Math.abs(data.y) > 15
  },
  { interval: 100000000 }  // 100ms 采样间隔 (纳秒)
);

// 取消订阅
sensor.off(sensor.SensorId.ACCELEROMETER);
```

### 常用传感器

| 传感器 | SensorId | 典型场景 |
|--------|----------|---------|
| 加速度 | ACCELEROMETER | 摇一摇、计步 |
| 陀螺仪 | GYROSCOPE | 游戏控制、AR |
| 光线 | AMBIENT_LIGHT | 自动亮度 |
| 接近光 | PROXIMITY | 通话息屏 |
| 磁力计 | MAGNETIC_FIELD | 指南针 |
| 心率 | HEART_RATE | 健康监测 (需 Health Kit) |

### NFC

```typescript
import { nfc } from '@kit.ConnectivityKit';

// 读取 NFC 标签
const nfcController = nfc.createNfcController();
nfcController.on('nfcTag', (tagInfo) => {
  console.info(`NFC 标签: ${tagInfo.tagId}`);
});
```

**权限**: `ohos.permission.NFC_TAG`

---

## §27 安全：用户认证 + 加密

### 指纹/人脸认证

```typescript
import { userAuth } from '@kit.UserAuthenticationKit';
import { BusinessError } from '@kit.BasicServicesKit';

// 1. 检查设备支持
const hasFace = userAuth.getAvailableStatus(
  userAuth.UserAuthType.FACE, userAuth.AuthTrustLevel.ATL3
);
const hasFinger = userAuth.getAvailableStatus(
  userAuth.UserAuthType.FINGERPRINT, userAuth.AuthTrustLevel.ATL3
);

// 2. 构建认证参数
const challenge = new Uint8Array(16);  // 随机挑战值
cryptoFramework.createRandom().generateRandomSync(16).data;

const authParam: userAuth.AuthParam = {
  challenge: challenge,
  authType: [userAuth.UserAuthType.FINGERPRINT, userAuth.UserAuthType.FACE],
  authTrustLevel: userAuth.AuthTrustLevel.ATL3,
};

const widgetParam: userAuth.WidgetParam = {
  title: '请验证身份',
  navigationButtonText: '取消'
};

// 3. 执行认证
const authInstance = userAuth.getUserAuthInstance(authParam, widgetParam);
authInstance.on('result', (result) => {
  if (result.result === userAuth.UserAuthResultCode.SUCCESS) {
    console.info('认证通过');
    // result.token → 用于后续加密操作
  } else {
    console.error(`认证失败: ${result.result}`);
  }
});
authInstance.start();
```

**权限**: `ohos.permission.ACCESS_BIOMETRIC`, `ohos.permission.ACCESS_FIDO2_ONLINEAUTH`

### 信任等级

| 等级 | 含义 | 使用场景 |
|------|------|---------|
| ATL1 | 最低 | 仅需要确认用户存在 |
| ATL2 | 中等 | 一般身份确认 |
| ATL3 | 高 | 支付、敏感操作 |
| ATL4 | 最高 | 极高安全要求 |

### AES 加密/解密

```typescript
import { cryptoFramework } from '@kit.CryptoArchitectureKit';

// 生成密钥
const symKeyGenerator = cryptoFramework.createSymKeyGenerator('AES256');
const key = await symKeyGenerator.generateSymKey();

// 加密
const cipher = cryptoFramework.createCipher('AES256|CBC|PKCS7');
await cipher.init(cryptoFramework.CryptoMode.ENCRYPT_MODE, key, { iv: ivData });
const encrypted = await cipher.doFinal(plainData);

// 解密
const decipher = cryptoFramework.createCipher('AES256|CBC|PKCS7');
await decipher.init(cryptoFramework.CryptoMode.DECRYPT_MODE, key, { iv: ivData });
const decrypted = await decipher.doFinal(encrypted.data);
```

### SHA256 哈希

```typescript
const md = cryptoFramework.createMd('SHA256');
await md.update({ data: new Uint8Array(buffer) });
const hash = await md.digest();
```

---

## §28 ArkUI 高级：Navigation 路由 (API 12+)

> API 12 起，官方推荐用 Navigation + NavPathStack 替代旧的 router API。

### 完整可运行示例

```typescript
// Index.ets — 根页面
@Entry @Component struct AppEntry {
  @Provide('navStack') navStack: NavPathStack = new NavPathStack();

  @Builder pageBuilder(name: string, param: ESObject) {
    if (name === 'Detail') { DetailBuilder() }
    if (name === 'Settings') { SettingsBuilder() }
  }

  build() {
    Navigation(this.navStack) {
      Column({ space: 20 }) {
        Text('首页').fontSize(24)
        Button('跳转详情').onClick(() => {
          this.navStack.pushPathByName('Detail', { id: 42 });
        })
      }
      .width('100%').height('100%').justifyContent(FlexAlign.Center)
    }
    .navDestination(this.pageBuilder)
    .hideTitleBar(true)
  }
}

// Detail.ets — 子页面
@Component struct Detail {
  @Consume('navStack') navStack: NavPathStack;
  @State itemId: number = 0;

  build() {
    NavDestination() {
      Column({ space: 20 }) {
        Text(`详情 ID: ${this.itemId}`).fontSize(20)
        Button('返回').onClick(() => {
          this.navStack.pop({ result: 'ok' });  // 带返回值返回
        })
      }
    }
    .title('详情页')
    .onReady((ctx: NavDestinationContext) => {
      this.itemId = (ctx.pathInfo.param as Record<string, number>)?.id ?? 0;
    })
  }
}

@Builder function DetailBuilder() { Detail() }
@Builder function SettingsBuilder() { Settings() }
```

### NavPathStack 核心 API

| 方法 | 作用 |
|------|------|
| `pushPathByName(name, param)` | 入栈跳转 |
| `pushPath(info, options)` | 精细控制跳转 |
| `pop(result?)` | 出栈，可携带返回值 |
| `popToName(name)` | 回到指定页面 |
| `popToIndex(index)` | 回到指定索引 |
| `replacePath(info)` | 替换栈顶 (如登录后替换) |
| `clear()` | 清空栈 (退出登录) |
| `size()` | 当前栈深度 |

### ArkUI 动画

```typescript
// 属性动画
@State x: number = 0;
Button('移动')
  .onClick(() => { this.x = 100 })
  .animation({ duration: 300, curve: Curve.EaseInOut });  // 自动动画

// 显式动画
animateTo({ duration: 300, curve: Curve.EaseOut }, () => {
  this.x = 200;
  this.opacity = 0.5;
});

// 页面转场
pageTransition() {
  PageTransitionEnter({ duration: 300, curve: Curve.EaseOut })
    .slide(SlideEffect.Right)
  PageTransitionExit({ duration: 200, curve: Curve.EaseIn })
    .slide(SlideEffect.Left)
}
```

### Canvas 绘制

```typescript
Canvas(this.context)
  .width('100%').height(300)
  .onReady(() => {
    this.context.fillStyle = '#89b4fa';
    this.context.fillRect(10, 10, 100, 50);
    this.context.strokeStyle = '#cdd6f4';
    this.context.lineWidth = 2;
    this.context.strokeRect(120, 10, 100, 50);
    this.context.font = '14px sans-serif';
    this.context.fillText('StockMind', 10, 80);
  })
```

### 手势

```typescript
// 点击
.gesture(TapGesture({ count: 1 }).onAction(() => { /* ... */ }))

// 长按
.gesture(LongPressGesture({ repeat: false, duration: 500 })
  .onAction(() => { /* ... */ }))

// 滑动
.gesture(PanGesture({ direction: PanDirection.Horizontal })
  .onActionUpdate((event) => { this.offsetX = event.offsetX; }))

// 双指缩放
.gesture(PinchGesture()
  .onActionUpdate((event) => { this.scale = event.scale; }))
```

---

## §29 手机 App 必备权限清单

| 权限 | 场景 |
|------|------|
| `ohos.permission.INTERNET` | 网络请求 |
| `ohos.permission.CAMERA` | 拍照/扫码 |
| `ohos.permission.MICROPHONE` | 录音 |
| `ohos.permission.LOCATION` | 定位 |
| `ohos.permission.APPROXIMATELY_LOCATION` | 大致位置 |
| ~~`ohos.permission.NOTIFICATION`~~ | ⚠ **鸿蒙无此权限**（2026-09-28 实测：声明它会编译失败）。通知走运行时申请，不需在 module.json5 声明 |
| `ohos.permission.ACCESS_BIOMETRIC` | 指纹/人脸 |
| `ohos.permission.NFC_TAG` | NFC 读取 |
| `ohos.permission.READ_MEDIA` | 读取相册 |
| `ohos.permission.WRITE_MEDIA` | 写入相册 |
| `ohos.permission.VIBRATE` | 振动 |

---

---

## §30 DevEco Studio 6.x 迁移与工程搭建实战（2026-09-28 增补）

> 本节基于实机排查补写（DevEco Studio 6.1 / API 20 环境）。原手册基线是 DevEco 5.0 / API 12，6.x 有若干破坏性变化。

### 30.1 版本基线
- **DevEco Studio 6.0.0 Release（2025-09-25）基于 API 20**；6.1 更高。
- 项目若写 `compatibleSdkVersion: "5.0.0(12)"`，6.x 会提示升级到 `targetSdkVersion: "6.0.0(20)"`。

### 30.2 必做迁移（5 → 6）
1. `build-profile.json5` 的 product 加 `"targetSdkVersion": "6.0.0(20)"`
2. `hvigor/hvigor-config.json5` 的 `modelVersion`：`5.0.0` → `6.0.0`
3. `oh-package.json5` 的 `modelVersion`：`5.0.0` → `6.0.0`
4. **ArkTS 语法更严格**：需显式判空、类型指定；旧代码大量报错属正常（实测某项目 1400+ 条）

### 30.3 命令行构建（无 IDE）
```powershell
# 1. 必设环境变量（否则报 Invalid DEVECO_SDK_HOME）
$env:DEVECO_SDK_HOME = "C:\Program Files\Huawei\DevEco Studio\sdk"
# 2. 用 DevEco 自带 hvigorw（路径含空格，cmd 下会被拆，用 PowerShell）
cd <项目根>
node "C:\Program Files\Huawei\DevEco Studio\tools\hvigor\bin\hvigorw.js" --mode module -p product=default assembleHap --no-daemon
```

### 30.4 一个完整鸿蒙项目的必备文件（缺一不可，实测）
- **根**：`build-profile.json5`、`hvigorfile.ts`、`oh-package.json5`、`hvigor/hvigor-config.json5`
- **entry**：`build-profile.json5`、`hvigorfile.ts`、`oh-package.json5`、`obfuscation-rules.txt`
- **AppScope**：`app.json5`、`resources/base/element/string.json`（含 app_name）、`resources/base/media/app_icon.png`
- **entry 资源**：`resources/base/element/{string,color,float}.json`、`resources/base/media/*`、`resources/base/profile/{main_pages,form_config}.json`、`resources/rawfile/`（**rawfile 在 resources 下，不在 base 下**）

### 30.5 实测踩坑（按报错顺序）
| 报错 | 真因 | 修法 |
|---|---|---|
| `hvigor-config.json5 does not exist` | 项目缺脚手架 | 补 `hvigor/hvigor-config.json5` |
| `Cannot find build config file build-profile.json5 at 'entry'` | entry 缺构建配置 | 补 `entry/build-profile.json5` |
| `Invalid value of 'DEVECO_SDK_HOME'` | 没设环境变量 | 设 `DEVECO_SDK_HOME` |
| `propertyNames: compatibleAPIVersion` 无效 | app.json5 旧格式 | 删 `compatibleAPIVersion` / `apiReleaseType` |
| `ohos.permission.NOTIFICATION must be predefined` | 鸿蒙无此权限 | 删该权限声明 |
| `Invalid resource directory name 'rawfile'` | rawfile 位置错 | 移到 `resources/rawfile` |
| `'app_name' conflict` | AppScope 与 entry 都声明 | 只留 AppScope 一处 |
| `$media:start_icon is not defined` | 资源命名不合规 | 文件名用小写 `start_icon.png` |
| 上千条 ArkTS 错误 | 6.x 语法更严 | 逐页整改（判空/类型） |

### 30.6 现成外部技能（并列使用）
- **`harmony-next`**（linhay/harmony-next.skills，MIT）：覆盖 API 12–26、ArkTS/ArkUI/NDK、DevEco 模拟器自动化（hdc/uitest/hilog/hidumper）、ArkWeb CDP 调试。检索路径 `SKILL.md → KITS.md/TASK_MAP.md → INDEX.md`。**本机已安装**。

### 30.7 权限清单订正
- **`ohos.permission.NOTIFICATION` 不存在**（见 §29 订正）；通知权限是运行时申请，不在 module.json5 声明。
- 后台常驻需 `ohos.permission.KEEP_BACKGROUND_RUNNING`，且要配套 BackgroundTasksKit。

---

*Skill 版本: v4.1 · 手机App开发完全手册 · 2026-09-28*
*基于 HarmonyOS NEXT API 12–20 基础 / DevEco Studio 5.0–6.x（**API 24 Release / API 26 HarmonyOS 7 新特性见 `harmonyos-development`**）*
*覆盖: 30章 · 50+错误排查 · 可运行示例 · 设计决策 · 6.x 迁移与实战踩坑*
