# 怎么测一张状态表

> 提炼自 dsh-superagent 的 `tests/stage.spec.ts`（MIT）。这是一份 150 行的测试文件，测的是 8 行阶段表，写法值得整套搬走。

## 一、核心手法：把表机械展开

阶段表有 8 行，测试就写 8 个以上用例，**每个用例一个"表行 + 一个具体状态组合"**：

```
['an undelivered Input', 票有投递失败, { stage: 'person', action: 'delivery' }]
['an Attention', 票有未回答问题, { stage: 'person', action: 'answer' }]
['a ready Report', 票最新报告 ready, { stage: 'person', action: 'review' }]
['a blocked Report', 票最新报告 blocked, { stage: 'person', action: 'blocked' }]
['a waiting Report', 票最新报告 waiting, { stage: 'idle' }]
...
```

三列：**人类可读的名字 / 构造出来的状态 / 期望的阶段**。一眼能对上文档表格，改表就必须改测试。

## 二、真正值钱的是"优先级用例"

表是"首行匹配优先"，所以**光测每行是否成立是不够的，必须专门测行与行之间的优先级**。原测试里有四条专门干这个：

| 用例名 | 测什么 |
| --- | --- |
| `delivery before answer and review` | 同时有投递失败 + 未回答问题 + ready 报告 → 必须落在第一行的 `delivery` |
| `answer before review` | 同时有未回答问题 + ready 报告 → 必须落在 `answer` |
| `answer before a failure` | 同时有未回答问题 + failed 报告 → 必须落在 `answer` 而不是 `failed` |
| `an ended Ticket`（带 attention 与 failed 报告） | 已结束的票优先于一切内部状态 → `ended` |

**没有这四条，"首行匹配"就只是文档上的一句话，没有任何证据。**

可迁移判据：**有序逻辑的测试必须包含"多个条件同时成立"的用例，且期望值就是排序靠前的那个。**

## 三、独立判据要单独测

`canRetry` 是另一个函数，与阶段表**不完全重合**。它单独有 14 个用例，其中最有价值的全是反例：

- `a failed Ticket that ended` → 不可重试（结束了就不重试）
- `a Ticket retried already, whose new Assignment is pending` → 不可重试（防重复重试）
- `a failed Ticket a person answered since` → **不可重试**，注释写明理由：*"worker 已经有这条消息了，重试只会打断它"*
- `a failed Ticket whose delivery of a person's answer failed` → **可重试**（因为消息其实没送到）
- `a working Ticket whose Input could not be delivered` → 可重试（阶段不是"等人"也能重试）
- `an ended Ticket whose Input could not be delivered` → 不可重试

**这组反例的形状很值得记**：它们在区分"看起来一样但因果不同"的状态——

- 「人在报告之后说过话」 vs 「人说过话但没送到」：前者不可重试，后者可重试
- 「失败」 vs 「失败且已结束」 vs 「失败且已重试过」

真实缺陷几乎都长在这类缝隙里。

## 四、构造器只覆盖差异

测试顶部三个小工厂函数：

```
assignment(overrides)   // 一个跑着的 Assignment
reported(state, extra)  // 带某状态报告的 Assignment
ticket(overrides)       // 一张最小的在世票（带完整 Mandate）
```

用例只写"这次和默认有什么不同"，其余走默认。好处是**用例短到能在一行里读完**，坏处是默认值成了隐式契约——所以默认值必须是最"中性"的那一组（跑着的、无报告的、在世的）。

## 五、用例名就是文档

名字全部写成一句英文短语，主语是票的状态：`a blocked Report a person answered since`、`a failed Ticket whose delivery of a person's answer failed`。

跑测试时输出直接可读，**不需要打开代码就知道哪条规则坏了**。这比 `test('stage 7')` 强得多。

## 六、这套写法怎么用到别处

任何"有优先级的状态判定"都适用：

1. 把判定逻辑抽成一个纯函数（输入状态对象，输出判定结果），不碰 IO
2. 判定表几行，用例至少几条，一条对一行
3. **额外加 3–4 条"两行同时匹配"的优先级用例**
4. 给独立的辅助判据（能不能重试、能不能恢复、够不够条件）单独列反例
5. 反例从"看起来一样但因果不同"的缝隙里找
6. 构造函数 + 默认值，让每条用例只表达差异
7. 用例名写成一句可读的话

**最容易被跳过的是第 3 条与第 5 条，而恰恰是它们能抓到真问题。**
