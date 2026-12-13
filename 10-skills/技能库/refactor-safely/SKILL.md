---
name: refactor-safely
description: "安全重构与代码结构优化：小步提交、测试先行、可独立回滚，每次修改独立 commit；不改变行为的前提下简化代码。触发：重构、拆分模块、改善结构、优化架构、拆分大文件、清理技术债、提取公共函数、模块化、改善代码结构、整理代码、代码太复杂、可读性差、简化实现、清理冗余、降低复杂度。"
license: MIT
default-enabled: true
---

# Refactor Safely · 安全重构

## 核心原则

1. **行为不变**: 重构前后功能完全一致。重构不是改功能。每次改动前先答四问——是否对每个输入都产出相同输出？错误行为是否保持一致？副作用与执行顺序是否保留？现有测试是否无需改动即可通过？答不齐，就不要做这一步「简化」。
2. **小步提交**: 每步只做一种操作（移动/重命名/提取/替换），独立 commit，独立回滚。
3. **测试先行**: 重构前基线绿色 → 每步后绿色。没有测试的先补 characterization tests。
4. **随时可停**: 任意时刻代码处于可运行状态。不存在"改了一半回不去"。
5. **避免过度简化**: 简化本身也有失败模式，警惕四种陷阱——① 内联过度：删掉一个替概念命名的 helper，调用点反而更难读；② 合并无关逻辑：两个简单函数并成一个复杂函数，不是简化；③ 删掉"多余"抽象：有些抽象是为扩展性或可测试性存在，不是为复杂度；④ 为行数优化：行数更少不是目标，理解更快才是。

---

## 执行流程

### Step 0: 安全检查

```bash
# 1. 确保工作区干净
git status  # 不应有未提交的修改

# 2. 创建重构分支
git checkout -b refactor/<描述>

# 3. 跑基线测试
<项目测试命令>  # 必须全绿
```

### Step 1: 范围分析

列出受影响的文件:
```bash
# 找所有引用目标函数/模块的地方
grep -rn "target_function" --include="*.py" .
grep -rn "from target_module import" --include="*.py" .
```

输出: 受影响文件清单 + 调用方数量

**动手前先过 Chesterton's Fence（改前六问）**——看到路上有堵墙、不明白它为什么立在那，就别急着拆；先弄懂原因，再判断原因是否还成立：
- 这段代码的职责是什么？
- 谁调用它？它调用谁？
- 边界情况与错误路径有哪些？
- 有没有测试定义它的预期行为？
- 它当初为什么这么写？（性能？平台限制？历史原因？）
- `git blame` 一下：原始上下文是什么？

答不上来，说明还没准备好重构，先去补上下文。

### Step 2: 步骤拆分

每步 = 一种操作，独立 commit，独立验证，独立回滚:

| 操作类型 | 安全方式 | 危险方式 |
|---------|---------|---------|
| 移动函数 | IDE refactor 或手动+验证所有引用 | 改一半才发现漏了 |
| 重命名 | 全局替换+测试+lint | 替换了不该换的 |
| 提取函数 | 复制→新函数→替换调用方→删旧代码→测试 | 一次性全改 |
| 拆分文件 | 创建新文件→逐函数迁移→更新 import→删旧文件 | 改了 import 忘了 export |
| 改数据结构 | 先加新字段→迁移读写→删旧字段 | 直接改字段名 |

### Step 3: 逐步执行

```bash
# 每步循环:
# 1. 做一种操作
vim <file>

# 2. 验证
<测试命令>        # 测试全绿
<lint命令>        # 无新增警告
<type check>      # 类型通过

# 3. 提交
git add -A
git commit -m "refactor: <具体操作>"

# 4. 确认无误 → 下一步。有问题 → git revert
```

**Rule of 500**: 如果一次重构会触及超过 500 行，停止手工编辑，改用自动化手段（codemod / sed 脚本 / AST 变换）。这个量级的手工改动既易错，评审成本也高得离谱。

### Step 4: 完成

```bash
# 1. 最终全量测试
<测试命令> --coverage  # 覆盖率不低于重构前

# 2. 合并回主干
git checkout main
git merge refactor/<描述>

# 3. 清理
git branch -d refactor/<描述>
```

---

## 常见重构场景

### 拆分大文件 (>500 行)

```bash
# 1. 分析职责
# 找出文件里做了几件不相关的事 → 每个职责一个新文件

# 2. 创建新文件，逐模块迁移
# 先迁最独立的模块 → 测试 → commit → 再迁下一个

# 3. 保留原文件做 re-export (兼容期)
# src/old_module.py:
from new_module.sub_a import func_a, ClassA
from new_module.sub_b import func_b

# 4. 更新所有消费方引用 → 测试 → 删 re-export
```

### 提取公共函数

```python
# Before: 两处重复逻辑
def process_a(data):
    cleaned = data.strip().lower()
    cleaned = cleaned.replace("-", "")
    return do_something(cleaned)

def process_b(data):
    cleaned = data.strip().lower()
    cleaned = cleaned.replace("-", "")
    return do_other_thing(cleaned)

# After:
def _normalize(data: str) -> str:
    return data.strip().lower().replace("-", "")

def process_a(data): return do_something(_normalize(data))
def process_b(data): return do_other_thing(_normalize(data))
```

### 消除深层嵌套

```python
# Before (4层嵌套)
def validate(data):
    if data:
        for item in data:
            if item.active:
                if item.score > 0:
                    process(item)

# After (early return, 1层嵌套)
def validate(data):
    if not data:
        return
    for item in data:
        if not item.active or item.score <= 0:
            continue
        process(item)
```

---

## 语言专项简化示例

### TypeScript / JavaScript

```typescript
// 去掉多余的 async 包装
// Before
async function getUser(id: string): Promise<User> {
  return await userService.findById(id);
}
// After
function getUser(id: string): Promise<User> {
  return userService.findById(id);
}

// 冗长的条件赋值 → 一行
const displayName = user.nickname || user.fullName;

// 手写循环收集 → filter
const activeUsers = users.filter((user) => user.isActive);

// 冗余 boolean 返回 → 直接返回表达式
function isValid(input: string): boolean {
  return input.length > 0 && input.length < 100;
}
```

### Python

```python
# 手写字典填充 → 字典推导
result = {item.id: item.name for item in items}

# 深层条件 → 早抛异常（guard clause）
def process(data):
    if data is None:
        raise TypeError("Data is None")
    if not data.is_valid():
        raise ValueError("Invalid data")
    if not data.has_permission():
        raise PermissionError("No permission")
    return do_work(data)
```

### React / JSX

```tsx
// 冗长的条件渲染 → 提到变量
function UserBadge({ user }: Props) {
  const variant = user.isAdmin ? 'admin' : 'default';
  const label = user.isAdmin ? 'Admin' : 'User';
  return <Badge variant={variant}>{label}</Badge>;
}

// 逐层透传的 prop（prop drilling）：先判断 context / 组合是否更合适。
// 这是判断题——标记出来，不要自动改。
```

---

## 回滚

```bash
# 回滚单步
git revert <commit>

# 回滚整个重构分支
git checkout main
git branch -D refactor/<描述>  # 丢弃所有重构 commits
```

不存在"改了一半回不去"的状态。

---

## 反模式

- 重构+改功能一起做 → 出问题分不清是重构还是改功能引起的
- 不跑测试就提交 → "我觉得没问题"
- 一次性大改 → 20 个文件一起改，出问题无法定位
- 重构不验证性能 → 代码变干净了但慢了 3 倍
- 为了重构而重构 → 代码已经够好了，重构没有净收益

---

## 常见合理化对照表

| 合理化说辞 | 实情 |
|---|---|
| "能跑就行，别动它" | 能跑但难读的代码，坏起来也难修。现在简化，以后每次改动都省力。 |
| "行数越少越简单" | 一行嵌套三元不比五行 if/else 简单。简单度看理解速度，不看行数。 |
| "顺手把不相干的代码也简化了" | 无范围的简化制造嘈杂 diff，还可能在没打算改的地方引入回归。保持聚焦。 |
| "类型本身就是自文档" | 类型描述结构，不描述意图。一个命名良好的函数比类型签名更能说明*为什么*。 |
| "这个抽象以后可能有用" | 不要保留投机性抽象。现在没用到，就是没有价值的复杂度。删掉，真需要时再加。 |
| "原作者一定有他的道理" | 也许。查 git blame——过 Chesterton's Fence。但堆积的复杂度往往没有道理，只是赶工迭代的残留。 |
| "加功能的时候顺便重构" | 重构与功能开发分开。混合变更更难评审、回滚与追溯。 |

## 红旗清单

- 为了让测试通过而修改测试（大概率你改变了行为）
- "简化"后的代码比原来更长、更难跟
- 按个人喜好重命名，而不是遵循项目约定
- 以"让代码更干净"为由删掉错误处理
- 简化自己没完全弄懂的代码
- 把一堆简化打包成一个巨大、难评审的 commit
- 未经要求就重构当前任务范围之外的代码

## 强制约束

- **MUST** 重构前建 git stash checkpoint——任何时候可一键回退
- **MUST** 每步可独立 revert——一个 commit 只做一件事
- **MUST** 不改变外部行为——重构前后测试结果一致
- **NEVER** 混合重构+新功能——一个 PR 两种变更直接打回
- **NEVER** 不跑现有测试就提交重构

---

## 交付验证

一轮重构结束前逐项核对：

- [ ] 全部现有测试无需改动即通过
- [ ] 构建成功，无新增警告
- [ ] linter / formatter 通过（无风格回归）
- [ ] 每一次简化都是可评审的增量改动
- [ ] diff 干净——没有混入不相干的变更
- [ ] 简化后的代码遵循项目约定（对照 CLAUDE.md 或等价物）
- [ ] 没有删除或削弱任何错误处理
- [ ] 没有留下死代码（未用 import、不可达分支）
- [ ] 一个同事或评审 agent 会认可这是净改进
