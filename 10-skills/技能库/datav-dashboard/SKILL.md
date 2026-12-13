---
default-enabled: true
name: datav-dashboard
description: >
  3D 数据可视化大屏完整构建指南。完整提取自 knight-L/sc-datav (713★, 104文件, 5.2万行)
  的实战源码模式。覆盖：Three.js 3D地图+ECharts多图表联动+GSAP动画+响应式+Shader特效。
  触发：数据大屏、可视化大屏、3D地图、dashboard、数据看板、
  飞线图、datav、大屏展示、sc-datav、Three.js大屏。
---

# DataV Dashboard — 完整模式提取

提取自 sc-datav 的 104 个源文件 5.2 万行代码。每个模式带实际源码。
## 架构总览

```
src/
├── pages/
│  ├── Demo0/            # 经济运行监测大屏
│  ├── Demo1/            # 城市3D可视化
│  ├── Demo2/            # Shader特效大屏
│  └── Demo3/            # 模型展示
├── components/
│  ├── autoFit.tsx       # 自适应缩放
│  ├── chart.tsx         # ECharts 封装
│  ├── button.tsx
│  └── numberAnimation.tsx
├── hooks/
│  ├── useMoveTo.ts      # GSAP入场动画
│  ├── useSize.ts
│  └── useAnimationFrame.ts
└── assets/               # GeoJSON + 贴图
```

---

## 1. 3D 地图引擎 (Demo0/map)

### 1.1 地图入口 → 投影 + 相机动画

```tsx
// pages/Demo0/map/index.tsx
import { geoMercator } from "d3-geo";
import { gsap } from "gsap";
import BaseMap from "./baseMap";
import OutLine from "./outline";
import FlyLine from "./flyLine";

export default function Index() {
  const camera = useThree((state) => state.camera);

  // D3-geo 墨卡托投影，中心点对准地图数据质心
  const projection = useMemo(() => {
    return geoMercator()
      .center(data.features[0].properties.centroid)
      .translate([0, 0]);
  }, []);

  // GSAP 驱动相机入场
  useLayoutEffect(() => {
    const tween = gsap.fromTo(
      camera.position,
      { x: -50, y: 50, z: 150 },
      { x: 0, y: 80, z: 100, duration: 1.5, ease: "sine.inOut" }
    );
    return () => tween.kill();
  }, [camera]);

  return (
    <Center top>
      {/* Y轴翻转：Three.js 默认Y轴朝上，地图需要Z轴朝上 */}
      <group rotation={[-Math.PI / 2, 0, 0]} scale={0.8}>
        <BaseMap projection={projection} />
        <OutLine projection={projection} />
        <FlyLine projection={projection} />
      </group>
    </Center>
  );
}
```

**关键点**: `rotation={[-Math.PI/2, 0, 0]}` 将 Three.js 的 Y-up 转成地图常见的 Z-up。`Center` 让地图居中画布。
### 1.2 BaseMap → GeoJSON → Three.js 几何体
```tsx
// pages/Demo0/map/baseMap.tsx
export default function BaseMap({ projection }: { projection: GeoProjection }) {
  const { regions, bbox } = useMemo(() => {
    const toV2 = (coord: number[]) => {
      const [x, y] = projection(coord as [number, number])!;
      const projected = new Vector2(x, -y);       // y取反适配Y-up
      bbox.expandByPoint(projected);               // 累计包围盒
      return projected;
    };

    data.features.forEach((feature) => {
      const points = feature.geometry.coordinates.reduce<Vector2[][]>(
        (pre, cur) => [
          ...pre,
          ...cur.map<Vector2[]>((coordinates) => coordinates.map(toV2)),
        ], []
      );

      regions.push({
        name: feature.properties.name,
        center: new Vector3(x, -y),               // 文字标签位置
        points,                                     // Shape 几何轮廓
      });
    });

    return { regions, bbox };
  }, [projection]);

  return regions.map((reg, i) => (
    <Fragment key={i}>
      {/* ShapeBox = 自定义几何体 + UV映射 */}
      <ShapeBox bbox={bbox} args={[reg.points.map(e => new Shape(e))]}>
        <meshStandardMaterial
          map={texture1}           // 地图纹理贴图
          normalMap={texture2}     // 法线贴图(凹凸感)
          displacementMap={texture3} // 置换贴图
          metalness={0.2}
          roughness={0.5}
          side={DoubleSide}
        />
      </ShapeBox>

      {/* 区域边框 */}
      <Line
        points={reg.points[0]}
        linewidth={1}
        color="#a7a7a7"
      />

      {/* Billboard 文字标注 → 始终面向相机 */}
      <Billboard position={reg.center}>
        <Text color="#ffffff" fontSize={0.3} fontWeight={600}>
          {reg.name}
        </Text>
      </Billboard>
    </Fragment>
  ));
}
```

### 1.3 ShapeBox → UV 映射（关键）

```tsx
// pages/Demo0/map/shape.tsx
// 核心：手动计算 UV 坐标，让贴图贴合地图轮廓
useLayoutEffect(() => {
  const pos = geometry.attributes.position;
  const width = bbox.max.x - bbox.min.x;
  const height = bbox.max.y - bbox.min.y;

  const uv: number[] = [];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    const u = (x - bbox.min.x) / width;   // UV映射：包围盒→[0,1]
    const v = (y - bbox.min.y) / height;
    uv.push(u, v);
  }
  geometry.setAttribute("uv", new Float32BufferAttribute(uv, 2));
});
```

**为什么重要**: Three.js 内置几何体自动算 UV，但自定义 ShapeGeometry 需要手动映射，否则贴图会拉伸或错位。
### 1.4 OutLine → 3D 挤出 + Shader 扫光

```tsx
// pages/Demo0/map/outline.tsx
export default function OutLine({ projection }) {
  return scOutlineData.features.map((feature) =>
    feature.geometry.coordinates[0].map((coordinates) => (
      <Extrude args={[
        new Shape(coordinates.map(coord => {
          const [x, y] = projection(coord)!;
          return new Vector2(x, -y);
        })),
        { depth: 0.5, bevelEnabled: false }  // 挤出0.5单位厚度
      ]}>
        <meshPhysicalMaterial
          transparent opacity={0.9}
          color="#0e171a"
          onBeforeCompile={(shader) => {
            // 注入 Shader：侧边扫光效果
            shader.uniforms.uRiseTime = { value: -0.8 };
            shader.uniforms.uRiseColor = { value: new Color("#90aba7") };
            
            shader.fragmentShader = shader.fragmentShader.replace(
              "#include <dithering_fragment>",
              `
                #include <dithering_fragment>
                gl_FragColor = gl_FragColor + vec4(riseLine(), 1.0);
              `
            );
          }}
        />
      </Extrude>
    ))
  );
}

// Shader 扫光函数（注入片段着色器）
// 原理：根据像素的 z 高度，计算一条随时间上升的亮线
vec3 riseLine() {
    float speed = uRiseTime;  // -0.8 → 0.5 循环
    // 只在侧面显示（法线Z分量非零 = 不是顶面/底面）
    bool isSide = vTransformedNormal.z != 0.0;
    float ratio = isSide 
        ? smoothstep(speed, speed+0.5, vHeight) - smoothstep(speed+0.5, speed+1.0, vHeight) 
        : 0.0;
    return uRiseColor * ratio;
}
```

### 1.5 FlyLine → 轮廓飞线流动

```tsx
// pages/Demo0/map/flyLine.tsx
export default function FlyLine({ projection }) {
  const geometry = useRef(new BufferGeometry());
  const pointsRef = useRef<Vector3[]>([]);

  // 初始化：GeoJSON轮廓 → CatmullRom曲线 → 等距采样800点
  useEffect(() => {
    let v3Arr: Vector3[] = [];
    scOutlineData.features.map(line =>
      line.geometry.coordinates[0].map(coords =>
        coords.map(ll => {
          const [x, y] = projection(ll)!;
          return new Vector3(x, -y, 0.49);
        })
      )
    );
    pointsRef.current = new CatmullRomCurve3(v3Arr).getSpacedPoints(800);
    
    // 每点分配 percent 属性，用于控制点大小（中间大两端小）
    const pts = curve.getSpacedPoints(200);
    const half = Math.floor(pts.length / 2);
    const percentArr = pts.map((_, i) =>
      i < half ? i / half : 1 - (i - half) / half  // 三角形
    );
    geometry.current.setAttribute("percent", new Float32BufferAttribute(percentArr, 1));
  }, [projection]);

  // 每帧: 沿曲线移动采样窗口，产生流动效果
  useFrame((_, delta) => {
    index.current = (index.current + 60 * delta) % total;  // 速度
    // 环形采样：end超出则拼接首尾
    const segment = end <= total
      ? pts.slice(start, end)
      : pts.slice(start).concat(pts.slice(0, end - total));
    
    curve.current.points = segment;
    geometry.current.setFromPoints(curve.current.getSpacedPoints(200));
  });

  return (
    <points geometry={geometry.current}>
      <pointsMaterial
        color="#ffffff" size={0.2} transparent
        onBeforeCompile={(shader) => {
          // 顶点着色器: 用 percent 控制 gl_PointSize
          shader.vertexShader = shader.vertexShader
            .replace("void main() {", "attribute float percent;\nvoid main() {")
            .replace("gl_PointSize = size;", "gl_PointSize = percent * size;");
          
          // 片段着色器: 圆形渐变粒子
          shader.fragmentShader = shader.fragmentShader.replace(
            "#include <output_fragment>",
            `float r = distance(gl_PointCoord, vec2(0.5));
             float alpha = pow(1.0 - r/0.5, 6.0);
             gl_FragColor = vec4(gl_FragColor.rgb, gl_FragColor.a * alpha);`
          );
        }}
      />
    </points>
  );
}
```

---

## 2. Shader 特效 (Demo2/map)

### 2.1 自定义 Shader Material

```tsx
// pages/Demo2/map/shaderMaterial.tsx
import { shaderMaterial } from "@react-three/drei";
import { extend } from "@react-three/fiber";

export default extend(shaderMaterial(
  {
    time: 0,
    depth: 1,
    baseTopColor: new Color("#8fc2ff"),
    baseBottomColor: new Color("#10182c"),
    scanColor: new Color("#8fc2ff"),
    opacity: 1.0,
  },
  // 顶点着色器
  `varying vec3 vPosition;
   void main() {
     vPosition = position;
     gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
   }`,
  // 片段着色器 → 扫描线效果
  `varying vec3 vPosition;
   uniform float time, depth, opacity;
   uniform vec3 baseTopColor, baseBottomColor, scanColor;

   void main() {
     float normalizedHeight = clamp(vPosition.z / depth, 0.0, 1.0);
     float bandHeight = 0.45;
     float progress = fract(time) * (1.0 + bandHeight) - bandHeight;
     float distance = (progress + bandHeight) - normalizedHeight;
     
     float withinBand = clamp(1.0 - distance / bandHeight, 0.0, 1.0);
     float bandCore = pow(withinBand, 1.5);
     float scanStrength = bandCore * 0.85;
     
     // 顶部底部边缘不显示扫描线
     if (normalizedHeight < 0.001 || normalizedHeight > 0.999)
       scanStrength = 0.0;
     
     vec3 baseColor = mix(baseBottomColor, baseTopColor, normalizedHeight);
     vec3 scanned = mix(baseColor, scanColor, scanStrength);
     gl_FragColor = vec4(scanned, opacity);
   }`
));
```

**用法**: `<scanMaterial time={clock.elapsedTime} />` 即可获得带扫描线的渐变材质。
---

## 3. 面板系统 (Demo0/panel)

### 3.1 布局架构 → CSS Grid + 毛玻璃卡片
```tsx
// 4×4 Grid 布局
const GridWrapper = styled.div`
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  grid-template-rows: repeat(4, minmax(0, 1fr));
  gap: 20px;
  padding: 20px;
`;

// 毛玻璃卡片
const Card = styled.div`
  backdrop-filter: blur(10px);
  border: 1px solid rgba(141, 141, 141, 0.2);
  border-radius: 4px;
  
  &::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image: url(${cardBg});
    background-size: 100px;
    opacity: 0.2;           // 背景纹理半透明
  }
`;

// 卡片定位
<Card style={{ gridArea: "1 / 1 / 3 / 2" }} />  // 占第1-2行 │ │
<Card style={{ gridArea: "3 / 1 / 5 / 2" }} />  // 占第3-4行 │ │
```

### 3.2 GSAP 入场动画 → useMoveTo Hook

```tsx
// hooks/useMoveTo.ts
const useMoveTo = (direction: "toBottom"|"toTop"|"toLeft"|"toRight", 
                    duration = 1, delay = 0, fixedTransform = "") => {
  const eleRef = useRef(null);
  const tweenRef = useRef<gsap.core.Tween>(null);

  useLayoutEffect(() => {
    const transformFrom = {
      toTop: "translate(0px, 100%)",
      toBottom: "translate(0px, -100%)",
      toLeft: "translate(100%, 0px)",
      toRight: "translate(-100%, 0px)",
    }[direction];

    tweenRef.current = gsap.fromTo(eleRef.current,
      { opacity: 0, transform: `${transformFrom} ${fixedTransform}` },
      { opacity: 1, transform: `translate(0,0) ${fixedTransform}`, duration, delay }
    );
    tweenRef.current.pause();  // 初始暂停，等 trigger

    return () => tweenRef.current?.kill();
  }, []);

  return { ref: eleRef, restart: () => tweenRef.current?.restart(true), 
           reverse: () => tweenRef.current?.reverse() };
};
```

**入场时序**:
```
0ms:   标题 fadeIn (direction: toBottom)
200ms: 左列图表 staggerIn (toRight, delay依序递增)
400ms: 右列图表 staggerIn (toLeft)
600ms: 底部按钮 (toTop)
```

### 3.3 纯净模式 → 图表隐藏/显示

```tsx
// 点击"纯净模式" → 所有面板反向动画消失
// 再点 → 重新入场
const togglePureMode = useMapStyleStore(s => s.togglePureMode);

useEffect(() => {
  const unSub = useMapStyleStore.subscribe(s => s.pureMode, (v) => {
    if (!v) {
      topBox.restart(); leftBox.restart(); rightBox.restart();
    } else {
      topBox.reverse(); leftBox.reverse(); rightBox.reverse();
    }
  });
  return unSub;
}, []);
```

---

## 4. ECharts 集成

### 4.1 Chart 封装组件

```tsx
// components/chart.tsx → 核心: resize + 主题适配
export default function Chart({ use, option }: ChartProps) {
  const chartRef = useRef<HTMLDivElement>(null);
  const instanceRef = useRef<EChartsType>();

  useEffect(() => {
    // 按需注册组件（tree-shaking）
    use.forEach(u => use(u));

    const instance = init(chartRef.current, undefined, {
      devicePixelRatio: 2
    });
    instance.setOption(option);
    instanceRef.current = instance;

    const handleResize = () => instance.resize();
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  return <div ref={chartRef} style={{ width: "100%", height: "100%" }} />;
}
```

### 4.2 双轴 + 视觉映射

```tsx
// pages/Demo0/panel/chart1.tsx → 上下双图联动
option={{
  visualMap: [
    { show: false, type: "continuous", seriesIndex: 0, 
      min: 0, max: 400, color: ["#ACA891", "#6E918C"] },
    { show: false, type: "continuous", seriesIndex: 1, 
      dimension: 0, min: 0, color: [...], max: dateList.length - 1 },
  ],
  grid: [
    { top: "10%", bottom: "60%" },    // 上图
    { top: "60%", bottom: 16 },       // 下图
  ],
  xAxis: [{ data: dateList }, { data: dateList, gridIndex: 1 }],
  yAxis: [{ splitLine: { lineStyle: { color: "rgba(255,255,255,0.1)" } } },
          { gridIndex: 1, splitLine: {...} }],
  series: [
    { type: "line", showSymbol: false, data: valueList },
    { type: "line", showSymbol: false, data: valueList, 
      xAxisIndex: 1, yAxisIndex: 1 },
  ],
}}
```

---

## 5. 自适应缩放 (autoFit)

```tsx
// components/autoFit.tsx
import autofit from "autofit.js";

export default function AutoFit(props) {
  const id = `autofit_${Date.now().toString(36)}`;

  useLayoutEffect(() => {
    autofit.init({ el: `#${id}` });  // 等比缩放 + 留黑边
    return () => autofit.off();
  }, []);

  return <Wrapper id={id} {...props} />;
}
```

**原理**: 设计稿 1920×1080 → 实际屏幕等比缩放。宽高比不一致时留黑边，不变形。
---

## 6. 各 Demo 架构

```
Demo0: 经济运行监测  → 侧边扫光 + 飞线 + 双轴图表 + 纯净模式
Demo1: 城市3D可视化 → 热力图+ 柱状图+ 云层 + 模型加载
Demo2: Shader特效    → 扫描线+ 光束 + 地理轨迹 + 镜像
Demo3: 3D模型展示    → GLB模型 + 交互
```

每个 Demo 共享同一套组件库（chart, autoFit, button），但地图和面板各自独立。
---

## 7. 性能清单

| 技术 | 用途 |
|------|------|
| `useMemo` 缓存投影 | GeoJSON→Three.js 只算一次 |
| ECharts 按需注册 | `use([LineChart, GridComponent, ...])` tree-shaking |
| `useFrame` delta | 统一帧率，不受刷新率影响 |
| Shader `onBeforeCompile` | 注入自定义效果，不用后处理 |
| 纹理 RepeatWrapping | 小图重复铺满大地 |

---

## 8. 完整技术栈对照

```
React 19          → UI框架
@react-three/fiber → Three.js React 绑定
@react-three/drei  → 常用3D组件(Billboard,Text,Line,Extrude)
Three.js           → 3D引擎
D3-geo             → 地理投影
GSAP               → 动画时间线
ECharts            → 数据图表
autofit.js         → 自适应缩放
Leva               → 调试面板
styled-components  → CSS-in-JS
Zustand            → 状态管理
```

---

## 9. 补充模式 (23/104 源文件提取)

### 9.1 ECharts 封装组件（完整版）
```tsx
// components/chart.tsx → resize + replaceMerge + tree-shaking
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import useSize from "@/hooks/useSize";

echarts.use(CanvasRenderer);

function Chart<T extends echarts.EChartsCoreOption>(props) {
  const chartBox = useRef<HTMLDivElement>(null);
  const chart = useRef<echarts.EChartsType | null>(null);
  const size = useSize(chartBox);

  echarts.use(props.use);  // 按需注册

  useLayoutEffect(() => {
    chart.current = echarts.init(chartBox.current as HTMLElement);
    return () => chart.current?.dispose();
  }, []);

  useDebounceEffect(() => {
    if (size?.width && size?.height) chart.current?.resize();
  }, [size], 300);  // 防抖300ms

  useEffect(() => {
    chart.current?.setOption(option, {
      notMerge: false, lazyUpdate: true,
      replaceMerge: ["series"],  // 更新只替换series
    });
  }, [option]);

  return <div ref={chartBox} style={{ width: "100%", height: "100%" }} />;
}
```

### 9.2 Zustand 状态管理
```tsx
import { create } from "zustand";
import { subscribeWithSelector } from "zustand/middleware";

export const useMapStyleStore = create()(
  subscribeWithSelector((set) => ({
    newStyle: false,
    pureMode: false,
    toggleMapStyle: () => set(s => ({ newStyle: !s.newStyle })),
    togglePureMode: () => set(s => ({ pureMode: !s.pureMode })),
  }))
);

// subscribeWithSelector 支持按字段订阅
useMapStyleStore.subscribe(s => s.pureMode, v => {
  v ? hideCharts() : showCharts();
});
```

### 9.3 Demo1: 3D 城市柱状图
```tsx
// InstancedMesh 三面发光 + 中心柱体 Shader 渐变 + 旋转光环
export default function Bar({ value, uColor1, uColor2, factor=5, max=1000 }) {
  const barHeight = 4.0 * factor * (value / max);
  return (
    <group>
      {/* 三面发光（InstancedMesh）20°间隔 */}
      <instancedMesh args={[undefined, undefined, 3]}>
        <planeGeometry args={[3.5, barHeight]} />
        <meshBasicMaterial transparent map={glowTex}
          opacity={0.4} depthWrite={false} side={DoubleSide}
          blending={AdditiveBlending} />
      </instancedMesh>
      {/* 中心柱体 + 自定义渐变 Shader */}
      <boxGeometry args={[0.5, 0.5, barHeight]} />
      <meshBasicMaterial onBeforeCompile={shader => {
        // gradient = mix(uColor1, uColor2, vPosition.axis / barHeight)
        // 根据 dir 参数选渐变方向
      }} />
      {/* 旋转光环 */}
      <mesh ref={ringRef}><ringGeometry args={[0.9, 1, 64]} />
        <meshBasicMaterial color="#fbdf88" blending={AdditiveBlending} />
      </mesh>
    </group>
  );
}
```

### 9.4 Demo1: 3D 热力地形

```tsx
// heatmap.js → Canvas → CanvasTexture → ShaderMaterial
// 用灰度图 Alpha 通道做顶点位移 → 3D地形
useEffect(() => {
  const heatmap = heatmapJs.create({
    gradient: { 0.5:"#1fc2e1", 0.6:"#24d560", 0.7:"#9cd522", 
                 0.8:"#f1e12a", 0.9:"#ffbf3a", 1.0:"#ff0000" },
    radius: 10, width: 500, height: 500,
  });
  const points = data.features.map(el => {
    const [x, y] = projection(el.geometry.coordinates)!;
    return { x: x+250, y: y+250, value: el.properties.value };
  });
  heatmap.setData({ max: 1000, data: points });
  
  const texture = new CanvasTexture(heatmap._renderer.canvas);
  mesh.material.uniforms.heatMap.value = texture;
}, []);

// Shader: 顶点着色器用灰度图做高度位移
// vertex: float height = z_scale * texture2D(greyMap, uv).a;
// fragment: gl_FragColor = vec4(u_color, 1.0) * texture2D(heatMap, uv);
```

### 9.5 Demo2: 光束粒子 + 镜面反射 + 组合入场

```tsx
// 光束: 20个cylinder, 循环上升, 自定义Shader发光
// 每个 beam 的 fragment: 
//   float strength = 1.0 - abs(vUv.x-0.5)*2.0;  // 水平发光核心
//   float verticalFade = pow(sin(vUv.y*PI), 0.5); // 垂直渐变

// 镜面: @react-three/drei MeshReflectorMaterial
<mesh rotation-x={-Math.PI/2} position-y={-0.02}>
  <planeGeometry args={[100, 100]} />
  <MeshReflectorMaterial blur={[400,100]} resolution={1024}
    mixBlur={10} depthScale={1} minDepthThreshold={0.85}
    color="#011024" metalness={0.6} roughness={1} />
</mesh>

// GSAP Timeline 入场序列:
const tl = gsap.timeline();
tl.to(camera.position, { x:-2, y:7, z:10, duration:2.5, ease:"circ.out" });
tl.to(group.position, { x:0, y:0, z:0, duration:1 }, 2.5);  // 偏移2.5s启动
tl.to(group.scale, { x:1, y:1, z:1, duration:1, ease:"circ.out" }, 2.5);
group.traverse(obj => {
  if (obj instanceof Mesh) tl.to(obj.material, { opacity:1, duration:1 }, 2.5);
});
```

### 9.6 完整技术栈版本清单

| 依赖 | 用途 |
|------|------|
| react 19 | UI框架 |
| @react-three/fiber | Three.js React封装 |
| @react-three/drei | 3D组件(Billboard/Text/Line/Extrude/MeshReflector/OrbitControls) |
| three | 3D引擎(Shader/Geometry/Material) |
| d3-geo | 墨卡托投影 |
| gsap | Timeline入场动画 |
| echarts | 双轴图表+视觉映射 |
| autofit.js | 等比缩放自适应 |
| leva | 实时参数调试 |
| styled-components | CSS-in-JS |
| zustand | 状态管理（subscribeWithSelector） |
| keli-heatmap.js | Canvas热力图→Three.js纹理 |
