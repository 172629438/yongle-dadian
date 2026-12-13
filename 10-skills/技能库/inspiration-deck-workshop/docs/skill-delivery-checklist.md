# Skill 正式交付清单

本文用于确认“灵感演示工坊”是否可以作为 Skill 或本地工具包交付给他人试用。

## 1. 必须包含

- `SKILL.md`
- `package.json`
- `README.md`
- `README.zh-CN.md`
- `assets/`
- `templates/`
- `tools/`
- `scripts/`
- `examples/demo/`
- `examples/client-product-launch/`
- `docs/skill-install-and-usage.md`
- `docs/customer-theme-motion-showroom-note.md`
- `docs/skill-delivery-checklist.md`

## 2. 不建议包含

- `.git/`
- `.openai/`
- `dist/`
- `output/`
- 临时截图
- 本机浏览器缓存
- 个人令牌或发布凭据

## 3. 交付前验证命令

从项目根目录运行：

```powershell
node tools/cli.mjs doctor
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
npm run test:animations
npm run test:theme-gallery
node tools/cli.mjs validate examples/client-product-launch --write-manifest
```

如果时间有限，最低验证集为：

```powershell
node tools/cli.mjs doctor
npm test
npm run test:theme-gallery
node tools/cli.mjs validate examples/client-product-launch --write-manifest
```

## 4. 人工检查

交付前打开以下页面检查：

- `examples/client-product-launch/index.html`
- `templates/theme-animation-gallery/index.html`

检查重点：

- 第一屏是否正常显示
- 主题样式是否加载
- 文字是否溢出
- 手机宽度下是否仍可读
- 主题动效展示厅是否可以切换主题和动画

## 5. 客户展示材料

可发送给客户的材料：

- 项目简介：`docs/customer-theme-motion-showroom-note.md`
- 主题动效展示厅：`https://zjsthmjialin.github.io/theme-motion-showroom-preview/`
- 示例 deck：`examples/client-product-launch/index.html`

## 6. 交付状态判断

可以交付试用版的条件：

- 核心测试通过
- 示例 deck 校验通过
- 主题动效展示厅可打开
- 安装与使用说明完整
- 交付包不包含本机临时产物或凭据

不建议宣称为正式稳定版的情况：

- 未跑导出命令
- 未做多浏览器检查
- 未形成独立版本号和变更记录
- 未明确许可证策略

## 7. 当前建议

当前项目适合作为“可试用交付版”发给客户或协作者。它已经能展示真实视觉效果，并能通过 CLI 生成和校验演示样片。

如果要进入公开发布或长期维护版本，建议补充：

- 版本号和 changelog
- 正式许可证策略
- 一键打包脚本
- 更多真实业务案例
- 导出链路的跨平台验证记录
