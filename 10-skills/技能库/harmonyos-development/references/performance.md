# Cold start optimization

> 从 harmonyos-development 的 SKILL.md 移出（原第 2712–2814 行），内容完整保留。


HarmonyOS measures cold start as: **app launch → first frame rendered**. Target: < 1000ms on mid-range device.

### Lazy-import (`import()`)

```ts
// ❌ Eager — all modules parsed at startup even if unused
import { HeavyModule } from '../utils/HeavyModule';

// ✓ Lazy — parsed only when first used
let heavyModule: typeof import('../utils/HeavyModule') | null = null;

async function useHeavy() {
  if (!heavyModule) {
    heavyModule = await import('../utils/HeavyModule');
  }
  heavyModule.HeavyModule.doWork();
}
```

### Network requests — defer until after first frame

```ts
// EntryAbility.ets
onWindowStageCreate(windowStage: window.WindowStage) {
  windowStage.loadContent('pages/Index', (err) => {
    if (!err) {
      // First frame committed — now safe to start network
      AppStartupData.prefetch();
    }
  });
}
```

### Other cold start rules

- Avoid heavy synchronous work in `onCreate()` / `onWindowStageCreate()` — use TaskPool for >10ms tasks
- Minimize global singleton construction at module load time
- Use `@Reusable` on list item components to avoid remeasure/relayout on first display
- Avoid `hilog` calls inside tight rendering loops (I/O cost)
- Profile with DevEco Profiler → **Launch** task to see exact frame timeline

## Memory optimization

### `onMemoryLevel` callback

```ts
// AbilityStage.ets or UIAbility.ets
onMemoryLevel(level: AbilityConstant.MemoryLevel): void {
  if (level === AbilityConstant.MemoryLevel.MEMORY_LEVEL_CRITICAL) {
    // Release non-essential caches immediately
    ImageCache.instance.clear();
    DataCache.instance.trimToSize(10);
  } else if (level === AbilityConstant.MemoryLevel.MEMORY_LEVEL_LOW) {
    DataCache.instance.trimToSize(50);
  }
}
```

### LRUCache — bounded image / data cache

```ts
import { util } from '@kit.ArkTS';

class ImageCache {
  static instance = new ImageCache();
  private lru = new util.LRUCache<string, PixelMap>(50);  // max 50 entries

  put(key: string, pm: PixelMap) { this.lru.put(key, pm); }
  get(key: string): PixelMap | undefined { return this.lru.get(key); }
  clear() { this.lru.clear(); }
  trimToSize(n: number) {
    while (this.lru.length > n) {
      this.lru.afterRemoval(false, this.lru.keys()[0], undefined, undefined);
    }
  }
}
```

### Purgeable memory (large bitmaps)

```ts
import { image } from '@kit.ImageKit';

// Create PixelMap as purgeable — OS can reclaim when memory is tight,
// and will regenerate it from the source on next access
const pixelMap = await image.createPixelMap(buffer, {
  size: { width: 1920, height: 1080 },
  editable: false
});
// No extra API needed — PixelMap is automatically purgeable when editable=false
// and created from a decodable source (file path or buffer)
```

### General memory rules

- **Unregister listeners** in `aboutToDisappear()` / `onBackground()` to prevent leaks
- **Avoid capturing `this`** in long-lived closures (keeps component alive)
- **Reuse PixelMap objects** instead of recreating them for repeated renders
- Use `image.ImageSource` + lazy decode for thumbnails — don't decode full resolution
- TaskPool threads share no heap — `@Sendable` objects avoid copy but transfer ownership

