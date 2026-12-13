---
name: ess-report
description: "储能项目管道数据转标准化项目描述。触发：S{年度}MMDDXX 项目编号（如 S2026/S2027）/生成日报/储能报告。"
contract:
  inputs:
    - { name: pipeline-data, type: text, required: true, desc: "储能项目管道原始数据（管道分隔或纯文本）" }
  outputs:
    - { name: project-record, type: project-record, desc: "标准化项目描述（17 字段）" }
  provides: [project-normalization]
license: MIT
default-enabled: true
---

# ESS Report · 储能项目报告生成器
## 输入格式

支持两种格式：
| 格式 | 特征 | 适用场景 |
|------|------|---------|
| 管道分隔 | 字段间有 `|` | 钉钉/系统导出的标准数据 |
| 纯文本拼接 | 无分隔符，字段连续排列 | 手工粘贴/聊天记录 |

### 字段定义（16 标准字段 + 1 扩展字段）
```
项目编号 | 部门 | BD | 渠道 | 渠道AR | 类型 | 客户 | 项目名称 | 类别 | 任务 | 日期 | 负责人 | 功率MW | 容量MWh | 交付物 | 截止日 | 状态备注
```

| 序号 | 字段 | 说明 |
|------|------|------|
| 1 | 项目编号 | `S{年度}MMDDXX/XX` 格式，如 `S2026060502/00`（年度不绑定） |
| 2 | 部门 | 固定值 `分布式事业部` |
| 3 | BD | 商务负责人姓名 |
| 4 | 渠道 | 如 `分布式_渠道_浙江`，空值时用 `/` |
| 5 | 渠道AR | 渠道对接人姓名，空值时用 `/` |
| 6 | 类型 | 固定值 `工商业` |
| 7 | 客户 | 终端客户名称 |
| 8 | 项目名称 | 正式项目名称 |
| 9 | 类别 | `工商业储能项目` |
| 10 | 任务 | `抢技术评估` / `抢技术支持` |
| 11 | 日期 | `YYYY-MM-DD` |
| 12 | 负责人 | 技术负责人 |
| 13 | 功率MW | 数值 |
| 14 | 容量MWh | 数值 |
| 15 | 交付物 | 如 `抢技术评估，方案输出` |
| 16 | 截止日 | `YYYY-MM-DD` |
| 17 | 状态备注 | 可选，如 `跟进中`、`已立项XXXXX-XX` |

---

## 输出模板

### 完整模板（正式项目描述）

```
{项目名称}（{客户}），BD{BD}导入，{渠道}渠道AR{渠道AR}协同。已完成负荷分析、电价匹配、容量测算，配置方案{功率}MW/{容量}MWh；输出{交付物}。{状态}
```

### 精简模板（日报用 · 默认）
```
{项目名称}，BD{BD}，{渠道}渠道AR{渠道AR}。已完成负荷分析、电价匹配、容量测算，配置方案{功率}MW/{容量}MWh；输出{交付物}。{状态}
```

**模板选择规则：**
- 用户说"写日报" → 精简模板
- 用户说"写项目描述"/"正式格式" → 完整模板
- 默认 → 精简模板

**省略规则：**
- 渠道为空（`/`）→ 省略渠道信息，从 `BD{BD}` 直接接句号- 渠道AR为空（`/`）→ 省略 AR 信息
- 渠道和AR均为空 → 不输出渠道AR"相关文字
- 客户与项目名称重复或为空 → 省略括号
- 状态备注为空 → 不追加- 功率或容量为 `0.000` → 标注「规模待定」，非 `0MW/0MWh`

---

## 字段处理规则

### 功率/容量数值清洗
```python
def clean_number(val: str) -> str:
    """0.500→0.5, 1.0500→1.05, 2.000→2, 6.0000→6"""
    try:
        f = float(val)
        if f == 0.0:
            return "待定"
        return str(int(f)) if f == int(f) else str(round(f, 6)).rstrip('0').rstrip('.')
    except (ValueError, TypeError):
        return "待定"
```

### 渠道映射

```python
CHANNEL_MAP = {
    # 分布式
    "分布式_渠道_苏沪": "苏沪",
    "分布式_渠道_浙江": "浙江",
    "分布式_渠道_苏沪": "苏沪",
    "分布式_渠道_华北": "华北",
    "分布式_渠道_华南": "华南",
    "分布式_渠道_华西": "华西",
    # 集中式    "集中式_华东": "华东",
    "集中式_华南": "华南",
    "集中式_华北": "华北",
}

def map_channel(raw: str) -> str:
    """提取渠道简称，未知格式尝试提取最后一个 _ 后的部分"""
    if raw in CHANNEL_MAP:
        return CHANNEL_MAP[raw]
    # fallback: 分布式_渠道_XXX → XXX
    import re
    m = re.search(r'_(?:渠道_)?(\S+)$', raw)
    if m:
        return m.group(1)
    return raw  # 保留原名
```

### 交付物映射
```python
DELIVERABLE_MAP = {
    "抢技术评估，方案输出": "抢技术评估报告及配置方案",
    "技术评估": "技术评估报告",
    "项目立项": "项目立项书",
    "邮件立项": "立项邮件及配置表",
    "储能系统配置表": "储能系统配置表",
    "抢技术对接": "抢技术对接纪要",
}

def map_deliverable(raw: str) -> str:
    return DELIVERABLE_MAP.get(raw, raw)  # 未知保留原名
```

### 状态|备注格式化
```python
def format_status(raw: str) -> str:
    """格式化状态|备注字段"""
    if not raw or raw == "/":
        return ""
    # 已立项 + 编号
    m = re.match(r'已立项\s*(\d{5}-\d{2})', raw)
    if m:
        return f"已立项（{m.group(1)}）"
    # 跟进中
    if "跟进" in raw:
        return "跟进中"
    # 其他直接追加
    return raw
```

### 功率容量输出逻辑

```python
def format_capacity(power: str, capacity: str) -> str:
    """格式化配置方案文本"""
    p = clean_number(power)
    c = clean_number(capacity)
    if p == "待定" or c == "待定":
        return "规模待定"
    return f"{p}MW/{c}MWh"
```

---

## 纯文本解析策略
无 `|` 分隔符时，按以下规则自动解析：
```python
import re

def parse_text_block(data: str) -> list[dict]:
    """将纯文本拼接数据解析为字段列表"""
    records = []
    # 按项目编号分割（S + 年度 + MMDDXX + / + 序号；年度不绑定，S2026/S2027 均适用）
    # 2026-12-03：原实现写死 S2026，跨年后新编号会被直接跳过。改为年份通配。
    parts = re.split(r'(?=S\d{8,}/\d+)', data.strip())
    
    for part in parts:
        if not re.match(r'S\d{8,}/', part.lstrip()):
            continue
        
        record = {}
        cursor = 0
        text = part.lstrip()   # 与下方 re.match 的基准保持一致，否则 cursor 会错位
        
        # 1. 项目编号: S{年度}MMDDXX/XX
        m = re.match(r'(S\d+/\d+)', text)
        if not m:
            continue
        record["项目编号"] = m.group(1)
        cursor = m.end()
        
        # 2. 部门: 固定 "分布式事业部"
        if text[cursor:cursor+6] == "分布式事业部":
            record["部门"] = "分布式事业部"
            cursor += 6
        
        # 3. BD: 2-3字中文名
        m = re.match(r'[\u4e00-\u9fa5]{2,3}', text[cursor:])
        if m:
            record["BD"] = m.group(0)
            cursor += m.end()
        
        # 4. 渠道: 分布式_渠道_XXX 或 集中式_XXX 或 //
        m = re.match(r'(分布式_渠道_\S+?|集中式_\S+?|/)(?=[\u4e00-\u9fa5]|$)', text[cursor:])
        if m:
            record["渠道"] = m.group(1).rstrip('/') if m.group(1) != '/' else '/'
            cursor += m.end()
        
        # 5. 渠道AR: 2-3字中文名 或 /
        m = re.match(r'([\u4e00-\u9fa5]{2,3}|/)', text[cursor:])
        if m:
            record["渠道AR"] = m.group(1)
            cursor += m.end()
        
        # 6. 类型: "工商业"
        if text[cursor:cursor+3] == "工商业":
            record["类型"] = "工商业"
            cursor += 3
        
        # 7-8. 客户 + 项目名称（需要智能分割）
        # 策略：从当前位置提取到"工商业储能项目" 之前的内容
        end_marker = text.find("工商业储能项目", cursor)
        if end_marker > cursor:
            segment = text[cursor:end_marker]
            # 尝试按常见模式分组            record["客户"] = segment  # fallback
            record["项目名称"] = segment + "工商业储能项目"
            cursor = end_marker + 7  # skip "工商业储能项目"
        
        # 9. 类别
        record["类别"] = "工商业储能项目"
        
        # 10. 任务: "抢技术评估" 或 "抢技术支撑"?
        m = re.match(r'(抢技术评估|抢技术支持)', text[cursor:])
        if m:
            record["任务"] = m.group(1)
            cursor += m.end()
        
        # 11. 日期: YYYY-MM-DD
        m = re.match(r'(\d{4}-\d{2}-\d{2})', text[cursor:])
        if m:
            record["日期"] = m.group(1)
            cursor += m.end()
        
        # 12. 负责人: 2-3字中文名
        m = re.match(r'([\u4e00-\u9fa5]{2,3})', text[cursor:])
        if m:
            record["负责人"] = m.group(1)
            cursor += m.end()
        
        # 13-14. 功率 容量: 连续两组数字
        m = re.match(r'(\d+\.?\d*)\s*(\d+\.?\d*)', text[cursor:])
        if m:
            record["功率MW"] = m.group(1)
            record["容量MWh"] = m.group(2)
            cursor += m.end()
        
        # 15. 交付物: 到下一个日期或状态前
        m = re.match(r'(抢技术评估，方案输出|抢技术评估|项目立项|邮件立项|储能系统配置表|抢技术对接', text[cursor:])
        if m:
            record["交付物"] = m.group(1)
            cursor += m.end()
        
        # 16. 截止日
        m = re.match(r'(\d{4}-\d{2}-\d{2})', text[cursor:])
        if m:
            record["截止日"] = m.group(1)
            cursor += m.end()
        
        # 17. 状态备注: 剩余文本
        remaining = text[cursor:].strip()
        if remaining:
            record["状态|备注"] = remaining
        
        records.append(record)
    
    return records
```

---

## 完整处理流程

### 1. 解析输入
```python
def parse_input(data: str) -> list[dict]:
    """主解析入口：自动检测格式"""
    if "|" in data:
        return parse_pipe_delimited(data)
    else:
        return parse_text_block(data)
```

### 2. 生成输出
```python
def generate_report(record: dict, template: str = "compact") -> str:
    """根据模板生成项目描述"""
    # 提取字段
    name = record.get("项目名称", "")
    client = record.get("客户", "")
    bd = record.get("BD", "")
    channel = map_channel(record.get("渠道", ""))
    ar = record.get("渠道AR", "")
    power = clean_number(record.get("功率MW", "0"))
    capacity = clean_number(record.get("容量MWh", "0"))
    deliverable = map_deliverable(record.get("交付物", ""))
    status = format_status(record.get("状态|备注", ""))
    
    # 省略规则
    client_str = f"（{client}）" if client and client not in name and client != "/" else ""
    channel_str = f"，{channel}渠道AR{ar}" if channel and channel != "/" and ar and ar != "/" else ""
    cap_str = format_capacity_str(power, capacity)
    status_str = f"（{status}）" if status else ""
    
    if template == "full":
        return f"{name}{client_str}，BD{bd}导入{channel_str}协同。已完成负荷分析、电价匹配、容量测算，配置方案{cap_str}；输出{deliverable}{status_str}。"
    else:
        # 精简模板
        ar_part = f"渠道AR{ar}" if ar and ar != "/" else ""
        if channel and channel != "/":
            if ar_part:
                lead = f"{name}，BD{bd}，{channel}{ar_part}"
            else:
                lead = f"{name}，BD{bd}，{channel}"
        else:
            lead = f"{name}，孊D{bd}"
        
        return f"{lead}。已完成负荷分析、电价匹配、容量测算，配置方案{cap_str}；输出{deliverable}{status_str}。"

def format_capacity_str(power: str, capacity: str) -> str:
    """格式化容量字符串"""
    if power == "待定" or capacity == "待定":
        return "规模待定"
    return f"{power}MW/{capacity}MWh"
```

---

## 示例

**输入（管道分隔）：**
```
S2026060502/00 | 分布式事业部 | 徐君兰 | 分布式_渠道_苏沪 | 田得霖 | 工商业 | 南通捷丰新能源 | 龙南市金豪金属表面处理 | 工商业储能项目 | 抢技术评估 | 2026-06-05 | 蔡政 | 0.500 | 1.0500 | 抢技术评估，方案输出 | 2026-06-06
```

**输出（精简模板）：**
```
龙南市金豪金属表面处理工商业储能项目（南通捷丰新能源），BD徐君兰，苏沪渠道AR田得霖。已完成负荷分析、电价匹配、容量测算，配置方案0.5MW/1.05MWh；输出技术评估报告及配置方案。```

**输入（纯文本拼接 + 状态）：**
```
S2026052201/00分布式事业部徐君兰分布式_渠道_浙江焦文辉工商业义乌烁美化妆品工商业储能项目抢技术评估 2026-05-21蔡政0.2500.5200抢技术评估，方案输出2026-05-25跟进中```

**输出（精简模板）：**
```
义乌烁美化妆品工商业储能项目，BD徐君兰，浙江渠道AR焦文辉。已完成负荷分析、电价匹配、容量测算，配置方案0.25MW/0.52MWh；输出技术评估报告及配置方案。跟进中。```

**输入（功率容量为零）：**
```
S2026050607/02 | 分布式事业部 | 黄文豪 | 分布式_渠道_华南 | 刘璐 | 工商业 | 汕头国源光电 | 汕头国源光电工商业储能项目 | 工商业储能项目 | 抢技术评估 | 2026-06-18 | 蔡政 | 0.000 | 0.0000 | 抢技术评估，方案输出 | 2026-06-18
```

**输出：**
```
汕头国源光电工商业储能项目，BD黄文豪，华南渠道AR刘璐。已完成负荷分析、电价匹配、容量测算，规模待定；输出技术评估报告及配置方案。```

---

## 错误处理

| 问题 | 处理 |
|------|------|
| 字段数不足 | 报告警告，尽量提取，缺失字段用空值 |
| 不含 S 编号 | 跳过，不是储能项目数据 |
| 功率/容量无法解析 | 标注「待定」 |
| 功率/容量为 0.000 | 标注「规模待定」 |
| 未知渠道名 | 尝试按规则提取简称，失败则保留原名 |
| 未知交付物 | 保留原名 |
| 渠道为 `/` 或空 | 省略渠道信息 |
| 客户与项目名称重复 | 省略括号部分 |

---

## 强制约束

- **MUST** 功率/容量格式为数字+单位，不能裸数字
- **MUST** 零值标注「规模待定」而非 `0MW/0MWh`
- **MUST** 渠道未知时按规则提取简称，提取失败保留原名
- **MUST** 交付物未知时保留原名
- **NEVER** 输出中硬编码品牌名（精控/隆基等）
- **NEVER** 对不含项目编号（`S{年度}MMDDXX/XX`）的数据输出 ess-report 格式
- **NEVER** 渠道/AR为空时输出 `渠道AR/` 或类似残缺文本。