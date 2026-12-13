---
default-enabled: true
name: test-driven-development
description: "TDD：先写失败测试（Red-Green-Refactor/垂直切片）。触发：TDD/测试先行/写测试/red-green-refactor/测试驱动开发。"
---

# Test-Driven Development

## 核心铁律

**测试验证行为，不验证实现**。好测试通过公共接口验证——重构内部结构后测试仍然通过，说明测对了。烂测试耦合实现细节，改个内部函数名测试就挂。

**垂直切片，不是水平切片**。绝对不要先写所有测试再写所有代码。一次一个测试 → 一次一个实现 → 重复。每个周期根据上一个周期学到的东西调整。

## TDD 循环

```
   RED               GREEN             REFACTOR
  写失败的测试  →  写最少的代码  →  清理实现  →  (重复)
    测试FAIL         测试PASS         测试仍PASS
```

### RED: 写一个失败的测试

```python
def test_create_task_sets_default_status():
    task = create_task(title="买菜")
    assert task["id"] is not None
    assert task["title"] == "买菜"
    assert task["status"] == "pending"  # 默认状态
```

### GREEN: 最少代码让它过

```python
def create_task(title):
    return {
        "id": generate_id(),
        "title": title,
        "status": "pending",
        "created_at": datetime.now()
    }
```

### REFACTOR: 绿了再清理

提取公共逻辑、改进命名、去重。每次改完跑测试确认没坏。

## Prove-It 模式（修 Bug）

收到 bug 报告 → 先写复现测试 → 确认 FAIL → 修复 → 确认 PASS。

```python
# Bug: 完成的任务没有 completed_at 时间戳
def test_complete_task_sets_timestamp():
    task = create_task("test")
    completed = complete_task(task["id"])
    assert completed["status"] == "completed"
    assert completed["completed_at"] is not None  # 这个会挂 → bug确认

# 修复：加上 completed_at = datetime.now()
```

## 测试金字塔

```
       E2E (~5%)     完整用户流程，真实环境
    Integration (~15%) API边界，组件交互
  Unit (~80%)         纯逻辑，毫秒级，隔离
```

## 写测试的优先级

1. **真实实现** → 最高置信度
2. **假实现 (Fake)** → 内存版依赖
3. **桩 (Stub)** → 返回固定数据
4. **Mock** → 仅在外界行为不确定时用（外部API、发邮件）

## DAMP > DRY

测试里不要过度抽象公共 setup。每个测试应该自包含、可独立阅读。

```python
# 好：DAMP 每个测试讲自己的故事
def test_rejects_empty_title():
    with pytest.raises(ValueError, match="标题不能为空"):
        create_task(title="")

def test_trims_whitespace():
    task = create_task(title=" 买菜 ")
    assert task["title"] == "买菜"
```

## 反模式

| 反模式 | 问题 | 修正 |
|--------|------|------|
| 先写全部测试再实现 | 测试想象的行为，不是实际行为 | 垂直切片，一个一个来 |
| 测实现细节 | 重构就挂 | 测输入输出 |
| 测框架代码 | 浪费时间 | 只测自己的代码 |
| Mock 一切 | 测试过了生产挂 | 优先用真实实现 |
| 跳测试 | 技术债 | 不跳过，不关闭 |

## 完成检查

- [ ] 每个新行为有对应测试
- [ ] 全部测试通过
- [ ] Bug 修复有复现测试
- [ ] 测试名描述行为
- [ ] 没有跳过或禁用的测试

## 测试接缝的选择

> 2026-09-26 合并自原 `tdd` 技能（该技能已退化为转引壳，不再单独维护）。

- **单元测试** 用于纯逻辑：计算、转换、校验
- **集成测试** 用于跨模块路径：API → 服务 → 数据库
- **E2E 测试** 只用于关键的用户可见流程——它们慢且脆弱

> 如果一个 bug 需要多个调用方才能触发，单调用方的单元测试会给出**虚假信心**。
> 此时应记下“不存在正确的测试接缝”——**这本身就是一条架构发现**。

### 每周期检查表

```
[ ] 测试描述行为，不是实现
[ ] 测试只用公共接口
[ ] 测试能扁住内部重构
[ ] 代码只为这一个测试而写（最少）
[ ] 没有加投机性功能
```

### 额外约束

- 绝不水平切片（先写完所有测试）
- 绝不测私有方法/内部
- 绝不直接查数据库验证（走公共接口）
- RED 状态绝不重构
- 不为未来需求写测试
- **只 mock 模块边界**，不 mock 内部分工者
