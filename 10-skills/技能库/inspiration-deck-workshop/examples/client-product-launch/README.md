# 客户产品发布示例

这是“灵感演示工坊”的正式示例 deck，用于展示从模板生成、主题应用到校验交付的基本流程。

## 示例信息

- 模板：`product-launch`
- 主题：`platinum-launch`
- 路径：`examples/client-product-launch/index.html`

## 查看方式

直接用浏览器打开：

```text
examples/client-product-launch/index.html
```

## 校验方式

从项目根目录运行：

```powershell
node tools/cli.mjs validate examples/client-product-launch --write-manifest
```

校验通过后会生成或更新：

```text
examples/client-product-launch/manifest.json
```

## 用途

这个示例用于说明 Skill 的真实产出形态：它不是纯文本大纲，而是一个可以浏览、可以检查、可以继续替换成真实业务内容的 HTML 演示文稿。
