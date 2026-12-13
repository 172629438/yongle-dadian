---
name: sc-datav
description: "3D 数据可视化大屏（Three.js/React/GSAP/ECharts 地图）。触发：储能项目数据大屏/地理可视化/3D地图大屏。"
default-enabled: false
---

# SC-Datav — 3D 数据可视化大屏设计系统

## 定位

提炼自 knight-L/sc-datav（1,126 star），将 3D 地图可视化大屏的架构方案转化为可复用技能。用于储能项目数据大屏、地理信息展示、3D 数字孪生等场景。

---

## 核心架构

```
React 19 (Vite) 路由
  ├─ /       Index   — 首页背景 + 导航
  ├─ /demo0  Demo0   — 基础3D地图 + 图表面板
  ├─ /demo1  Demo1   — 完整大屏：地图+飞线+热力+多配置
  ├─ /demo2  Demo2   — 变体演示
  └─ /demo3  Demo3   — 3D模型演示（glTF）
```

### 技术栈层级
```
3D渲染层    Three.js + @react-three/fiber + @react-three/drei
后处理      @react-three/postprocessing (Bloom/Glitch)
2D图表      ECharts 6.0 (柱状/折线/热力)
动画        GSAP 3.13 (相机/材质/缩放)
状态管理    Zustand 5.0 (页面级store)
地理数据    D3-geo (墨卡托投影) + TopoJSON
自适应      autofit.js (等比缩放)
样式        Styled-components
调试面板    Leva (参数实时调整)
```

---

## 关键设计模式

### 1. 3D 地图分层渲染

```
Scene (场景容器)
 ├─ Lights (环境光+定向光)
 ├─ Base (地图底座)
 │   ├─ Shape (城市轮廓 ShapeGeometry)
 │   ├─ City (城市3D体 - ExtrudeGeometry + 贴图)
 │   └─ Heatmap (keli-heatmap.js 热力层)
 ├─ Bar (3D柱状图 - 城市级高度映射)
 ├─ Cloud (云层 - 球体粒子系统)
 ├─ Bottom (底部扩散波纹)
 ├─ Label (城市标签)
 ├─ Tooltip (悬浮提示)
 └─ 扫光 (LineBasicMaterial 扫光线)
```

### 2. 地图渲染流水线

```
GeoJSON → D3-geo Mercator投影 → 二维坐标 → Three.js Vector2
  → ExtrudeGeometry(深度=depth) → Mesh + 贴图
  → GSAP动画入场(camera飞行 + scale归一)
```

### 3. 飞线系统（轮廓之间连线）
- 贝塞尔曲线连接城市中心点
- GSAP Timeline 控制多条飞线顺序出现
- bloom 后处理增强光晕

### 4. 自适应方案
- autofit.js：等比缩放 + 保持16:9纵横比
- 设计基准 1920×1080

---

## 储能项目应用映射

| SC-Datav 组件 | 储能大屏用法 |
|---|---|
| 3D地图 + 城市轮廓 | 项目位置标注 + 区域分布 |
| Bar (3D柱状图) | 各站点装机容量/充放电量 |
| Heatmap (热力层) | 区域负荷密度 |
| 飞线 | 电力交易流向/调度路径 |
| Cloud (粒子) | 储能电站实时状态/碳排放 |
| ECharts Panel | 收益曲线/充放电策略/IRR对比 |
| Tooltip | 悬浮查看站点详情 |

---

## Gotchas

1. **GeoJSON 数据是关键瓶颈。** 高质量的省级/市级 GeoJSON 是 3D 地图的基础。使用 D3-geo 的 Mercator 投影，center 坐标必须精确。
2. **ExtrudeGeometry 深度不要过度。** 深度超过 6 个单位会导致城市轮廓视觉重叠，DT 2919 没有规定这个（这是视觉设计的领域）。
3. **GSAP Timeline 顺序控制飞线。** 不要同时启动所有动画——用 Timeline position 参数错开，避免 60fps 掉帧。
4. **postprocessing Bloom 开销大。** 如果 Frame Rate < 30fps，先关 Bloom 后处理再排查几何体。
5. **autofit.js 只做等比缩放。** 不解决不同分辨率下的 UI 布局问题——需要额外 CSS Grid 适配。
6. **sc-datav 源码在 D:\DSwork\sc-datav\。** 需要参考具体实现时直接读源码。
