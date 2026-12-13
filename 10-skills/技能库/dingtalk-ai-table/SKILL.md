---
name: dingtalk-ai-table
description: "钉钉 AI 表格（多维表）操作：通过 Notable API 直接读写 AI 表格数据，支持列工作表、创建字段、查询/新增/更新/删除记录。触发：钉钉AI表格、多维表格、AI表格。完整钉钉产品操作请用 dws。"
license: MIT
default-enabled: true
---

# 钉钉 AI 表格操作

## 接入步骤

### 1. 获取凭证
钉钉开放平台 (open.dingtalk.com) → 应用管理 → 创建企业内部应用 → 获取 AppKey + AppSecret

### 2. 开通权限
- 成员信息读权限
- AI表格应用读写权限
- 调用企业API基础权限

### 3. 获取表格 ID
钉钉客户端打开 AI 表格 → 文档信息 → 复制 baseId

### 4. 获取 Access Token
```bash
curl -s -X POST "https://api.dingtalk.com/v1.0/oauth2/accessToken" \
  -H "Content-Type: application/json" \
  -d '{"appKey":"<APP_KEY>","appSecret":"<APP_SECRET>"}'
```
返回: `{"accessToken": "...", "expireIn": 7200}`

Token 有效期 2 小时，过期需重新获取。

## API 操作

### 读取记录
```bash
curl -s -X POST "https://api.dingtalk.com/v1.0/notable/bases/<BASE_ID>/sheets/<SHEET_ID>/records/list?operatorId=<UNION_ID>" \
  -H "x-acs-dingtalk-access-token: <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"maxResults":100}'
```

分页:
```bash
# 第一页
curl ... -d '{"maxResults":100}'
# 后续页（用返回的 nextToken）
curl ... -d '{"maxResults":100,"nextToken":"<NEXT_TOKEN>"}'
```

### 新增记录
```bash
curl -s -X POST "https://api.dingtalk.com/v1.0/notable/bases/<BASE_ID>/sheets/<SHEET_ID>/records?operatorId=<UNION_ID>" \
  -H "x-acs-dingtalk-access-token: <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"records":[{"fields":{"项目名称":"xx","项目描述":"xx","状态":"进行中"}}]}'
```

### 更新记录
```bash
curl -s -X PUT "https://api.dingtalk.com/v1.0/notable/bases/<BASE_ID>/sheets/<SHEET_ID>/records?operatorId=<UNION_ID>" \
  -H "x-acs-dingtalk-access-token: <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"records":[{"id":"rec_xxx","fields":{"状态":"已完成"}}]}'
```
注意: 只传要更新的字段，未传字段保持原值。

### 删除记录
```bash
curl -s -X DELETE "https://api.dingtalk.com/v1.0/notable/bases/<BASE_ID>/sheets/<SHEET_ID>/records?operatorId=<UNION_ID>" \
  -H "x-acs-dingtalk-access-token: <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"recordIds":["rec_xxx","rec_yyy"]}'
```
⚠ 不可逆操作，需用户确认。

### 获取表结构
```bash
curl -s -X GET "https://api.dingtalk.com/v1.0/notable/bases/<BASE_ID>/sheets?operatorId=<UNION_ID>" \
  -H "x-acs-dingtalk-access-token: <TOKEN>"
```
返回所有 sheet 和字段定义。

## 完整工作流

以储能项目为例:

### Step 1: 读表格
获取所有待处理记录（状态=进行中 或 项目描述=空）

### Step 2: 用 ess-report 转换
每条记录调用 ess-report 模板，生成标准化项目描述

### Step 3: 批量写回
```bash
# 批处理（单次最多 30 条）
curl -s -X PUT "..." \
  -d '{"records":[{"id":"rec_001","fields":{"项目描述":"xxx"}},{"id":"rec_002","fields":{"项目描述":"yyy"}}]}'
```

## 错误处理

| 错误码 | 原因 | 解决 |
|--------|------|------|
| 401 | Token 过期 | 重新获取 Access Token |
| 403 | 权限不足 | 检查应用权限配置 |
| 404 | baseId/sheetId 错误 | 核对 ID 是否正确 |
| 429 | 频率限制 | 等待 1 秒重试 |

## 职责边界

本 skill 仅覆盖 AI 表格。完整的钉钉产品操作（日历、审批、消息、文档等）请使用 **dws** skill。
