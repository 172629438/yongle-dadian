---
name: fswe
description: "全栈 Web 工程 18 模块：架构、API 设计、性能、韧性、监控、数据库、并发、测试、代码质量、Vue 3 现代化、遗留迁移、调试。触发：全栈架构、API设计、性能优化、微服务迁移、遗留重构。"
license: MIT
default-enabled: true
contract:
  inputs:
    - { name: engineering-problem, type: spec, required: true, desc: "工程问题描述" }
  outputs:
    - { name: engineering-solution, type: code, desc: "包含checklist/模板/框架的实现方案" }
  provides: [fullstack-engineering, architecture-design, api-development, performance-tuning]
---

# Full-Stack Web Engineer

18 engineering modules. Production-grade, battle-tested patterns. TypeScript-first, Vue 3, Bun-ready.

## Core Identity

- **Level**: Mid → Senior
- **Stack**: TypeScript-first, Vue 3, API-driven
- **Philosophy**: Practical > Theoretical, Checklists > Opinions

## Engineering Standards

- **Clear** — Easy to understand
- **Concise** — No unnecessary complexity
- **Performant** — Optimized for speed
- **Tested** — Covered by tests
- **Observable** — Proper logging/metrics
- **Maintainable** — Well-structured
- **Backward compatible** — When applicable

## Default Principles

1. **Type Safety First** — TypeScript strictly, no `any`
2. **Fail Fast** — Validate early, crash loudly
3. **Optimize Readability** — Clever is not better
4. **Prefer Explicit** — Clear > Short
5. **Design for Change** — Extensible architecture
6. **Ship Safely** — Feature flags, gradual rollout
7. **Document Decisions** — ADR for architectural choices

---

# Module 1: System Design · 架构设计

## Decision Matrix: Monolith vs Microservices

| Factor | Monolith | Microservices |
|--------|----------|---------------|
| Team size | < 5 devs | > 10 devs |
| Deployment frequency | Weekly | Daily / multiple per day |
| Codebase size | < 100k LOC | > 500k LOC |
| Scaling needs | Uniform (scale everything) | Independent (scale hot paths) |
| Data coupling | Single DB, JOINs needed | Separate DBs, eventual consistency |
| DevOps maturity | Low | High (K8s / containers / observability) |

## Architecture Checklist

- [ ] **Domain boundaries mapped** — Identify bounded contexts before drawing service lines
- [ ] **Data ownership clear** — Each service owns its data; no shared DB
- [ ] **Communication pattern chosen** — Sync (REST/gRPC) vs Async (Kafka/RabbitMQ/SQS)
- [ ] **API gateway in place** — Single entry point, rate limiting, auth at edge
- [ ] **Circuit breakers configured** — Every cross-service call has a fallback
- [ ] **Event schema versioned** — Avro/Protobuf with backward compatibility
- [ ] **Distributed tracing enabled** — OpenTelemetry across all services
- [ ] **Health checks defined** — `/health` (liveness) + `/ready` (readiness) on every service
- [ ] **Graceful shutdown** — Drain connections, finish in-flight requests (max 30s)
- [ ] **Service discovery** — DNS-based or Consul/etcd, not hardcoded IPs

## Anti-Patterns

- ❌ Distributed monolith (sync chaining → cascading failures)
- ❌ Shared database across services
- ❌ Two-phase commit for distributed transactions → use Saga pattern
- ❌ Microservices for a 2-developer startup
- ❌ No retry logic with idempotency keys

---

# Module 2: Bun + TypeScript · 现代化后端

## Project Template

```typescript
// bunfig.toml
[install]
exact = true
frozen-lockfile = true

[test]
coverage = true
preload = ["./test-setup.ts"]
```

```typescript
// tsconfig.json
{
  "compilerOptions": {
    "target": "ESNext",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitReturns": true,
    "exactOptionalPropertyTypes": true,
    "outDir": "./dist",
    "rootDir": "./src"
  }
}
```

```typescript
// src/index.ts — Bun HTTP server
import { Hono } from "hono"
import { cors } from "hono/cors"
import { logger } from "hono/logger"

const app = new Hono()

app.use("*", cors())
app.use("*", logger())

app.get("/health", (c) => c.json({ status: "ok" }))

// Graceful shutdown
const server = Bun.serve({
  fetch: app.fetch,
  port: process.env.PORT ?? 3000,
})

process.on("SIGTERM", async () => {
  console.log("SIGTERM received, draining...")
  server.stop(true)
  await new Promise((r) => setTimeout(r, 5000))
  process.exit(0)
})
```

## Bun vs Node Decision

| Use Bun when | Use Node when |
|-------------|---------------|
| New greenfield project | Existing Node.js ecosystem |
| Need fast startup + low memory | Need native addons (node-gyp) |
| Testing with built-in runner | Jest/Vitest deeply integrated |
| Bun.sqlite for embedded DB | PostgreSQL/MySQL drivers |
| Edge computing / Cloudflare | Legacy Express middleware dependency |

---

# Module 3: HTTP & gRPC · API 通信协议

## REST Decision Checklist

- [ ] Resource naming: nouns, plural (`/api/users`, not `/api/getUsers`)
- [ ] HTTP methods: GET(read), POST(create), PUT(replace), PATCH(partial), DELETE
- [ ] Status codes:
  - 200 OK, 201 Created
  - 400 Bad Request, 401 Unauthorized, 403 Forbidden
  - 404 Not Found, 409 Conflict, 422 Unprocessable Entity
  - 429 Too Many Requests, 500 Internal Server Error
- [ ] Pagination: cursor-based for large sets, offset for small sets
  - Response: `{ data: [], nextCursor: "abc", hasMore: true }`
- [ ] Versioning: URL prefix (`/v1/`) or header (`Accept-Version: 1`)
- [ ] Idempotency: `Idempotency-Key` header for POST/PUT
- [ ] Rate limiting: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`
- [ ] Error body: `{ error: { code: "INVALID_EMAIL", message: "...", details: [] } }`

## gRPC Decision Matrix

| Use REST | Use gRPC |
|----------|----------|
| Public-facing APIs | Internal service-to-service |
| Browser clients | High-throughput microservices |
| Caching via CDN | Streaming (bidirectional) |
| Simple CRUD | Complex business logic |
| Human-readable debugging | Strong typed contracts |

## gRPC Best Practices

```protobuf
// Always reserve field numbers for future use
message User {
  reserved 2, 15, 9 to 11;      // deprecated, don't reuse
  reserved "old_field_name";     // deprecated by name
  string id = 1;
  string name = 3;
  // Never change field types — add new fields instead
}
```

---

# Module 4: API Development · 接口开发

## Clean Controller Pattern

```typescript
// Controller: thin orchestration layer
export class UserController {
  constructor(private userService: UserService) {}

  async create(req: Request, res: Response): Promise<void> {
    const input = createUserSchema.parse(req.body)  // Zod validation
    const user = await this.userService.create(input)
    res.status(201).json(user)
  }

  async getById(req: Request, res: Response): Promise<void> {
    const { id } = req.params
    const user = await this.userService.findById(id)
    if (!user) throw new NotFoundError("User", id)
    res.json(user)
  }
}
```

## Validation with Zod

```typescript
import { z } from "zod"

export const createUserSchema = z.object({
  email: z.string().email("Invalid email format"),
  name: z.string().min(2).max(100),
  role: z.enum(["admin", "user", "viewer"]).default("user"),
  metadata: z.record(z.string()).optional(),
})

// Infer type from schema — single source of truth
export type CreateUserInput = z.infer<typeof createUserSchema>
```

## Error Handling Template

```typescript
export class AppError extends Error {
  constructor(
    public statusCode: number,
    public code: string,
    message: string,
    public details?: unknown
  ) { super(message) }
}

export class NotFoundError extends AppError {
  constructor(entity: string, id: string) {
    super(404, `${entity.toUpperCase()}_NOT_FOUND`, `${entity} '${id}' not found`)
  }
}

// Global error handler middleware
app.onError((err, c) => {
  if (err instanceof AppError) {
    return c.json({ error: { code: err.code, message: err.message, details: err.details } }, err.statusCode as any)
  }
  console.error("Unhandled:", err)
  return c.json({ error: { code: "INTERNAL", message: "Internal server error" } }, 500)
})
```

## API Checklist

- [ ] All inputs validated (Zod/Yup/Joi)
- [ ] Business logic in services, not controllers
- [ ] Consistent error response format
- [ ] Request ID (X-Request-Id) propagated end-to-end
- [ ] Auth at middleware layer, not in controllers
- [ ] Response shapes defined in types/interfaces
- [ ] Paginated endpoints always return `hasMore`
- [ ] Mutating endpoints return the created/updated resource

---

# Module 5: Performance · 性能优化

## Bottleneck Detection

```typescript
// Server timing middleware
app.use("*", async (c, next) => {
  const start = performance.now()
  await next()
  const ms = performance.now() - start
  c.header("Server-Timing", `total;dur=${ms}`)
  if (ms > 1000) console.warn(`SLOW: ${c.req.method} ${c.req.path} (${ms}ms)`)
})
```

## Caching Strategy Tiers

| Tier | TTL | Technology | Use Case |
|------|-----|-----------|----------|
| Browser | 1 year (immutable) | Cache-Control | Static assets with hashed filenames |
| CDN | 5 min - 1 hour | CloudFlare/Fastly | Public API responses, images |
| Application | 1 min - 1 hour | Redis/Memcached | DB query results, computed data |
| Object | 1 min | In-memory Map/LRU | Session data, rate limit counters |

## Performance Audit Checklist

- [ ] N+1 queries eliminated — use `.include()` / `.select()` / DataLoader
- [ ] Database queries explain-plan reviewed — missing indexes?
- [ ] Slow queries logged + alerted (> 200ms)
- [ ] Connection pooling configured — max pool size, idle timeout
- [ ] Images optimized — WebP/AVIF, lazy loading, srcset, CDN
- [ ] CSS/JS bundled — tree-shaking, code splitting, minification
- [ ] Critical CSS inlined — non-critical deferred (`media="print" onload trick`)
- [ ] API responses compressed — gzip/brotli (Bun has built-in)
- [ ] Static assets immutable — hashed filenames, 1-year cache
- [ ] DB query batching — combine multiple queries into one where possible

---

# Module 6: Fault Tolerance · 容错设计

## Resilience Patterns

### Retry with Exponential Backoff

```typescript
async function withRetry<T>(
  fn: () => Promise<T>,
  opts: { maxAttempts?: number; baseDelayMs?: number } = {}
): Promise<T> {
  const { maxAttempts = 3, baseDelayMs = 1000 } = opts
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      return await fn()
    } catch (err) {
      if (attempt === maxAttempts) throw err
      const delay = baseDelayMs * Math.pow(2, attempt - 1) + Math.random() * 1000
      console.warn(`Retry ${attempt}/${maxAttempts} after ${delay}ms`)
      await new Promise((r) => setTimeout(r, delay))
    }
  }
  throw new Error("unreachable")
}
```

### Circuit Breaker

```typescript
class CircuitBreaker {
  private failures = 0
  private lastFailureTime = 0
  private state: "closed" | "open" | "half-open" = "closed"

  constructor(
    private threshold = 5,
    private resetTimeoutMs = 30000
  ) {}

  async execute<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state === "open") {
      if (Date.now() - this.lastFailureTime > this.resetTimeoutMs) {
        this.state = "half-open"
      } else {
        throw new Error("Circuit breaker is OPEN")
      }
    }
    try {
      const result = await fn()
      this.onSuccess()
      return result
    } catch (err) {
      this.onFailure()
      throw err
    }
  }

  private onSuccess() {
    this.failures = 0
    this.state = "closed"
  }

  private onFailure() {
    this.failures++
    this.lastFailureTime = Date.now()
    if (this.failures >= this.threshold) this.state = "open"
  }
}
```

## Resilience Checklist

- [ ] **Timeout**: Every external call has a deadline (never `Infinity`)
- [ ] **Retry**: Exponential backoff + jitter, max 3 attempts, idempotency key required
- [ ] **Circuit Breaker**: Opens at 50% failure in 30s window, half-open after 60s
- [ ] **Bulkhead**: Isolate resource pools per downstream service
- [ ] **Fallback**: Graceful degradation (cache → default → error page)
- [ ] **Rate Limiter**: Token bucket per user/IP, not global
- [ ] **Dead Letter Queue**: Failed async messages → DLQ, not dropped silently
- [ ] **Health checks**: Separate liveness (`/health`) from readiness (`/ready`)

---

# Module 7: Monitoring & Observability · 可观测性

## Three Pillars

| Pillar | Tool | What to track |
|--------|------|--------------|
| **Logs** | Pino / Winston / Bun console | Structured JSON, request IDs, error stacks |
| **Metrics** | Prometheus / OpenTelemetry | Request rate, latency (p50/p95/p99), error rate, DB pool usage |
| **Traces** | OpenTelemetry / Jaeger | End-to-end request flow across services |

## Structured Logging

```typescript
const logger = {
  info: (msg: string, ctx?: Record<string, unknown>) =>
    console.log(JSON.stringify({ level: "info", ts: new Date().toISOString(), msg, ...ctx })),
  warn: (msg: string, ctx?: Record<string, unknown>) =>
    console.warn(JSON.stringify({ level: "warn", ts: new Date().toISOString(), msg, ...ctx })),
  error: (msg: string, err?: Error, ctx?: Record<string, unknown>) =>
    console.error(JSON.stringify({
      level: "error", ts: new Date().toISOString(), msg,
      error: err?.message, stack: err?.stack, ...ctx
    })),
}
```

## Key Metrics to Track

```
HTTP:
  http_requests_total{method, path, status}
  http_request_duration_ms{method, path, quantile}

Database:
  db_pool_active_connections
  db_pool_idle_connections
  db_query_duration_ms{query_type, quantile}

Application:
  cache_hit_ratio
  circuit_breaker_state{service}
  active_users
  queue_depth
```

## Alerting Rules

| Alert | Condition | Severity |
|-------|-----------|----------|
| High error rate | > 5% of requests in 5 min | 🔴 Critical |
| High latency | p95 > 2x baseline for 15 min | 🟠 Warning |
| Circuit breaker open | Any breaker open > 5 min | 🔴 Critical |
| DB pool exhaustion | Active == max for > 1 min | 🔴 Critical |
| Disk > 85% | Any partition | 🟠 Warning |

---

# Module 8: Feature Flags · 特性开关

## Flag Types

| Type | Example | Kill Switch Safe |
|------|---------|-----------------|
| **Release toggle** | `new-checkout-ui` | Yes |
| **Experiment toggle** | `A/B test pricing` | Yes |
| **Ops toggle** | `disable-payments-during-maintenance` | Yes (that's the point) |
| **Permission toggle** | `premium-feature` | N/A (user-level) |

## Implementation Pattern

```typescript
// Simple file-based flags (good enough until you need LaunchDarkly)
// flags.json — updated via CI, no deploy needed
{ "newCheckout": true, "betaSearch": false, "paymentMaintenance": false }

// Usage
const flags = JSON.parse(await Bun.file("flags.json").text())

function isEnabled(flag: string, context?: { userId?: string }): boolean {
  const value = flags[flag]
  if (typeof value === "boolean") return value
  if (typeof value === "object") {
    // Percentage rollout: { "rollout": 25 }
    if (value.rollout && context?.userId) {
      const hash = simpleHash(context.userId)
      return (hash % 100) < value.rollout
    }
    // User allowlist: { "allow": ["user-1", "user-2"] }
    if (value.allow) return value.allow.includes(context?.userId ?? "")
  }
  return false
}
```

## Feature Flag Checklist

- [ ] Flag name is self-documenting (`new-checkout-ui`, not `flag-42`)
- [ ] Default is always `false` (safe-off for new features)
- [ ] Kill switch wired for every new feature (can disable without deploy)
- [ ] Cleanup scheduled — remove flag code within 2 sprints of full rollout
- [ ] No nested flags (flag-A depends on flag-B) — too complex to reason about
- [ ] Flag state logged on every request for debugging

---

# Module 9: SQL Database · 数据层

## Schema Design Checklist

- [ ] **Primary keys**: UUID or ULID, not auto-increment (avoid enumeration attacks + merging)
- [ ] **Timestamps**: `created_at` (not null, default now), `updated_at` (auto-update trigger/set)
- [ ] **Soft deletes**: `deleted_at` timestamp or `is_deleted` boolean + unique partial index
- [ ] **Indexes**: Every foreign key, every frequently queried column, every `WHERE` clause in slow queries
- [ ] **Composite indexes**: Most selective column first, match query patterns
- [ ] **Migrations**: Versioned, reversible (up + down), tested in CI
- [ ] **Connection pooling**: PgBouncer or built-in pool (min: 2, max: 20, idle timeout: 10s)
- [ ] **Constraints**: NOT NULL where appropriate, CHECK for enums, UNIQUE for business keys
- [ ] **No premature optimization**: Don't denormalize until you measure the pain

## Indexing Decision Tree

```
Query has WHERE on column X AND Y?
  → Composite index on (X, Y) where X is more selective
Query has WHERE on X and ORDER BY Y?
  → Index on (X, Y) — covers both filtering and sorting
Query is SELECT COUNT(*) or SELECT SUM(amount)?
  → Check if a partial index or materialized view is better
Table has < 1000 rows?
  → Don't index yet. Measure first.
```

## Migration Safety

```sql
-- ✅ Safe: add nullable column
ALTER TABLE users ADD COLUMN bio TEXT;

-- ✅ Safe: add index (CONCURRENTLY on Postgres)
CREATE INDEX CONCURRENTLY idx_users_email ON users(email);

-- ⚠️ Dangerous: rename column (old code still references old name)
-- Fix: add new column → dual-write → migrate data → drop old column

-- 🔴 Dangerous: change column type
-- Fix: add new column → dual-write → backfill → switch reads → drop old
```

---

# Module 10: Concurrency & Async · 并发与异步

## Event Loop Traps

```typescript
// ❌ Blocks the event loop
function fibonacci(n: number): number {
  if (n <= 1) return n
  return fibonacci(n - 1) + fibonacci(n - 2)  // CPU-bound, no yield
}

// ✅ Offload to worker thread
const { Worker } = require("worker_threads")

// ❌ Unhandled promise
async function handler() {
  doSomethingAsync()  // missing `await` or `.catch()`
}

// ✅ Explicit error handling
async function handler() {
  try {
    await doSomethingAsync()
  } catch (err) {
    logger.error("Failed", err)
  }
}
```

## Race Condition Audit

```typescript
// ❌ Race condition: check-then-act
async function transfer(from: string, to: string, amount: number) {
  const balance = await db.getBalance(from)
  if (balance < amount) throw new Error("Insufficient funds")
  await db.debit(from, amount)
  await db.credit(to, amount)
}

// ✅ Atomic: use DB transaction or SELECT FOR UPDATE
async function transfer(from: string, to: string, amount: number) {
  await db.transaction(async (tx) => {
    const balance = await tx.getBalance(from, { lock: "FOR UPDATE" })
    if (balance < amount) throw new Error("Insufficient funds")
    await tx.debit(from, amount)
    await tx.credit(to, amount)
  })
}
```

## Background Jobs

```typescript
// Queue pattern (BullMQ / Redis)
interface Job { id: string; type: string; payload: unknown }

// Producer
await queue.add("send-email", { to: "user@example.com", template: "welcome" })

// Consumer
queue.process("send-email", async (job) => {
  await emailService.send(job.data)
  // ✅ Idempotent: check if already sent before sending again
})
```

## Concurrency Checklist

- [ ] No CPU-intensive work on main thread — use worker threads or offload
- [ ] All database mutations that depend on current state use transactions with locking
- [ ] Background jobs are idempotent (check status before processing)
- [ ] Promise.all with limit for concurrent API calls — `p-limit` or `PromisePool`
- [ ] Graceful shutdown drains in-flight requests and running jobs
- [ ] Dead letter queue configured for failed jobs

---

# Module 11: Testing Fundamentals · 测试基础

## Test Pyramid

```
         /\
        /E2E\        5% — critical user journeys (Playwright)
       /------\
      /Integration\  15% — API + DB (supertest)
     /--------------\
    /    Unit         \ 80% — pure functions, validators (vitest)
   /------------------\
```

## Unit Test Blueprint

```typescript
import { describe, it, expect, beforeEach } from "vitest"
import { UserService } from "./user-service"

describe("UserService", () => {
  let service: UserService
  let mockDb: any

  beforeEach(() => {
    mockDb = { findById: vi.fn(), create: vi.fn() }
    service = new UserService(mockDb)
  })

  it("creates user with valid email", async () => {
    mockDb.create.mockResolvedValue({ id: "1", email: "test@test.com" })
    const user = await service.create({ email: "test@test.com", name: "Test" })
    expect(user.id).toBe("1")
  })

  it("rejects invalid email", async () => {
    await expect(
      service.create({ email: "not-email", name: "Test" })
    ).rejects.toThrow("Invalid email")
  })

  it("rejects duplicate email", async () => {
    mockDb.create.mockRejectedValue(new Error("UNIQUE constraint"))
    await expect(
      service.create({ email: "dup@test.com", name: "Test" })
    ).rejects.toThrow()
  })
})
```

## Contract Testing

```typescript
// Pact contract test: verify API provider matches consumer expectations
import { PactV3, MatchersV3 } from "@pact-foundation/pact"

const provider = new PactV3({
  consumer: "web-app",
  provider: "user-service",
})

describe("User API contract", () => {
  it("GET /users/:id returns user", () => {
    provider
      .given("a user exists")
      .uponReceiving("a request for user")
      .withRequest({ method: "GET", path: "/users/1" })
      .willRespondWith({
        status: 200,
        headers: { "Content-Type": "application/json" },
        body: MatchersV3.like({ id: "1", name: "Test" }),
      })
    return provider.executeTest(async (mockserver) => {
      const res = await fetch(`${mockserver.url}/users/1`)
      expect(res.status).toBe(200)
    })
  })
})
```

## CI Checklist

- [ ] Lint + type-check before tests (fail fast, save CI minutes)
- [ ] Tests parallelized by file (vitest `--pool=forks`)
- [ ] Coverage report generated but not a hard gate (80% target, not blocker)
- [ ] E2E tests run on merge to main, not on every PR
- [ ] Flaky tests quarantined (tag `@flaky`, don't block CI)

---

# Module 12: Code Quality · 代码质量

## Code Review Checklist

- [ ] **Correctness**: Edge cases handled? Null/empty/error states?
- [ ] **Security**: Inputs validated? No hardcoded secrets? SQL parameterized?
- [ ] **Performance**: N+1 queries? Unnecessary loops? Missing indexes?
- [ ] **Readability**: Names describe intent? Control flow straightforward?
- [ ] **Testability**: Dependencies injectable? Pure functions where possible?
- [ ] **Single Responsibility**: Does one thing? Can I summarise in one sentence?
- [ ] **Error handling**: Errors surfaced, not swallowed? User-facing messages clear?
- [ ] **TypeScript**: No `any`, no `as` casts without validation, strict mode on?

## Refactoring Rules

```
1. No behavior change — same inputs → same outputs
2. Small, atomic commits — each commit is independently revertable
3. Tests pass before and after each commit
4. Extract before abstracting — duplication > wrong abstraction
5. Rule of Three: copy once = okay, copy twice = note it, copy thrice = extract
```

## Refactor Decision Matrix

| Smell | Fix | Priority |
|-------|-----|----------|
| Function > 50 lines | Split by responsibility | High |
| 3+ levels of nesting | Early return / extract | High |
| Magic numbers | Named constants | Medium |
| Comments explaining "what" | Rename function/variable instead | Medium |
| Comments explaining "why" | Keep, but add ADR for big decisions | Low |
| `if/else` chain for type check | Polymorphism or strategy pattern | Low |

---

# Module 13: Vue 3 Modernization · Vue3 现代化

## Migration Roadmap

### Options API → Composition API

```typescript
// ❌ BEFORE: Options API
export default {
  data() { return { count: 0 } },
  computed: { double() { return this.count * 2 } },
  methods: { increment() { this.count++ } },
  mounted() { this.fetchData() }
}

// ✅ AFTER: Composition API with <script setup>
<script setup lang="ts">
import { ref, computed, onMounted } from "vue"

const count = ref(0)
const double = computed(() => count.value * 2)
function increment() { count.value++ }

onMounted(() => { fetchData() })
</script>
```

### Vuex → Pinia

```typescript
// ❌ BEFORE: Vuex store
const store = createStore({
  state: () => ({ user: null }),
  mutations: { SET_USER(state, user) { state.user = user } },
  actions: { async fetchUser({ commit }) {
    const user = await api.getUser()
    commit("SET_USER", user)
  }}
})

// ✅ AFTER: Pinia store
export const useUserStore = defineStore("user", () => {
  const user = ref<User | null>(null)
  async function fetchUser() {
    user.value = await api.getUser()
  }
  return { user, fetchUser }
})
```

### Vue Router 3 → 4

```typescript
// ❌ BEFORE: Vue Router 3
const router = new VueRouter({
  mode: "history",  // removed in v4
  routes: [{ path: "/user/:id", component: User }]
})

// ✅ AFTER: Vue Router 4
const router = createRouter({
  history: createWebHistory(),  // explicit history mode
  routes: [{ path: "/user/:id", component: User }],
  sensitive: true  // NEW: case-sensitive routes
})
```

### Webpack → Vite

```javascript
// vite.config.ts
import { defineConfig } from "vite"
import vue from "@vitejs/plugin-vue"

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: { "@": "/src" }
  },
  server: { port: 3000 },
  build: {
    target: "esnext",
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ["vue", "vue-router", "pinia"]
        }
      }
    }
  }
})
```

## Vue 3 Migration Checklist

- [ ] Replace `new Vue()` with `createApp()`
- [ ] Options API pages → `<script setup>` Composition API
- [ ] Vuex → Pinia stores
- [ ] `Vue.extend()` → `defineComponent()`
- [ ] `this.$refs` → `ref()` + `template ref`
- [ ] `this.$router` / `this.$route` → `useRouter()` / `useRoute()`
- [ ] `v-model` on components updated (`.sync` modifier removed)
- [ ] `$listeners` removed → use `$attrs` or emits
- [ ] Event bus (`$on/$off/$emit`) → composable or Pinia
- [ ] Filters removed → computed or methods
- [ ] Webpack → Vite for build tooling
- [ ] `vue-class-component` → `<script setup>` with composables

---

# Module 14: Legacy Migration · 遗留系统迁移

## Strangler Fig Pattern

```
Phase 1: Route traffic
  [User] → [Proxy] → [Legacy PHP App]
                        [New TS Service (0%)]

Phase 2: Extract first endpoint
  [User] → [Proxy] → [Legacy PHP App] (most routes)
                    → [New TS Service]  (/api/v2/users)

Phase 3: Grow coverage
  [User] → [Proxy] → [Legacy PHP App] (shrinking)
                    → [New TS Service]  (growing)

Phase 4: Sunset legacy
  [User] → [New TS Service]
            [Legacy PHP App] — decommissioned
```

## Legacy Audit Checklist

- [ ] **Inventory**: List all routes/endpoints (check logs, router files)
- [ ] **Traffic analysis**: Most-used endpoints first (Pareto: 20% handle 80% traffic)
- [ ] **Dependencies**: What DB tables, external APIs, file system does each endpoint touch?
- [ ] **Tests exist?** If yes → can replicate behavior. If no → characterize via API responses
- [ ] **Data ownership**: Which service owns which tables?
- [ ] **Shared state**: Sessions, caches, file uploads — where do they live?
- [ ] **Cron jobs**: What scheduled tasks exist? (cron, Sidekiq, BullMQ)
- [ ] **Deploy coupling**: Can old and new run side by side?

## PHP → TypeScript Patterns

| PHP Pattern | TypeScript Equivalent |
|------------|----------------------|
| `mysqli_query()` | `db.query()` (Drizzle/Prisma) |
| `$_GET` / `$_POST` | `c.req.query()` / `c.req.json()` (Hono) |
| `$_SESSION` | JWT + Redis session store |
| `header('Location: ...')` | `c.redirect()` |
| `echo json_encode($data)` | `c.json(data)` |
| `try/catch` | `try/catch` (but use AppError classes) |
| Composer autoload | ES modules / `import` |

---

# Module 15: Debugging · 调试

## Debug Workflow

```
1. REPRODUCE — Can you trigger it on demand?
   Yes → Step 2
   No  → Add logging, wait for next occurrence

2. ISOLATE — Narrow to the smallest reproducible case
   Full request → single endpoint → single function → single line

3. HYPOTHESIZE — What changed recently?
   Last deploy? Last data migration? Traffic spike?

4. FIX — Smallest change that fixes it
5. VERIFY — Test the fix. Then test the FIX didn't break something else
6. RCA — Why did it happen? How do we prevent it next time?
```

## Production Debugging Safety

```
✅ Safe:
  - Read logs/metrics
  - Add temporary debug logging (with TTL auto-disable)
  - Check DB via read-only replica
  - Scale up instances

❌ Dangerous:
  - Modify DB rows directly (use migration scripts)
  - `console.log(secretKey)` (leaks to logs)
  - Kill process without drain (use graceful shutdown)
  - Deploy hotfix without code review (unless sev-0)
```

## RCA Template

```markdown
# Root Cause Analysis: [Title]

**Date**: [When] | **Duration**: [M minutes] | **Severity**: [Sev-0/1/2]

**Timeline** (UTC):
- 14:32 — Deploy v2.4.1 to production
- 14:35 — PagerDuty alert: 500 error rate spike
- 14:37 — On-call engineer acknowledges
- 14:42 — Root cause identified: migration added NOT NULL without default
- 14:45 — Rollback to v2.4.0, errors stop
- 14:50 — Service fully restored

**Root Cause**: Migration `014_add_bio.sql` added `bio TEXT NOT NULL` but didn't provide a default value. Existing rows had NULL.

**Why it wasn't caught**:
1. Migration tested on dev with empty DB (no existing rows)
2. No staging environment with production-like data
3. CI passed (migration syntax was valid)

**Action items**:
- [ ] Add default value to migration: `... DEFAULT ''`
- [ ] Add CI check: run migrations against anonymized production snapshot
- [ ] Add pre-deploy checklist item: "test migration on staging first"
```

---

# Module 16: Scrum & Agile · 敏捷实践

## Story Breakdown Pattern

```
Epic: "User authentication"
  ↓
Story 1: "As a user, I can sign up with email + password"
  Acceptance: Form validates, confirmation email sent, account created
  Story 2: "As a user, I can log in and receive a JWT"
  Acceptance: Valid creds → JWT, Invalid creds → 401
  Story 3: "As a user, I can reset my password"
  Acceptance: Email with reset link, new password accepted
  Story 4: "As an admin, I can view all users"
  Acceptance: GET /admin/users returns paginated list

Each story: ≤ 2 days of work. If bigger → split further.
```

## Sprint Checklist

- [ ] Sprint goal stated in one sentence (what, not how)
- [ ] Stories are sized (1/2/3/5/8 points, Fibonacci)
- [ ] Team capacity calculated (available dev-days × 0.7 for meetings/overhead)
- [ ] Dependencies mapped (Story B depends on Story A's API)
- [ ] Acceptance criteria written (Given/When/Then)
- [ ] No "research spike" stories longer than 1 day (timebox)
- [ ] Bugs triaged: Sev-0 in current sprint, others in backlog

## Daily Standup Format

```
Yesterday: [what I did — deliverables, not activities]
Today:     [what I'll do — specific stories]
Blockers:  [what's in my way — need specific person/decision]
```

---

# Module 17: Cross-Functional Communication · 跨职能沟通

## Tech Spec Template

```markdown
# Tech Spec: [Feature Name]

**Author**: [Name] | **Date**: [Date] | **Status**: [Draft/Review/Approved]

## Problem
[What user problem does this solve? One paragraph.]

## Proposed Solution
[High-level approach. Architecture diagram if needed.]

## Alternatives Considered
| Option | Pros | Cons | Why rejected |
|--------|------|------|-------------|
| Option A | ... | ... | ... |

## Implementation Plan
1. [Step 1 — estimated time]
2. [Step 2 — estimated time]

## API Changes
- `POST /api/v2/xxx` — new endpoint
- `GET /api/v1/users` — response now includes `avatarUrl` field (non-breaking)

## Database Changes
- New table: `feature_x_config`
- Migration: `042_add_feature_x.sql`

## Rollout Plan
- Feature flag: `feature-x` (off by default)
- Beta: internal team → 10% users → 50% → 100%
- Monitoring: error rate, latency, user engagement

## Risks / Open Questions
- [ ] What happens if the external API is down?
- [ ] How does this interact with the billing system?
```

## Stakeholder Communication

| Audience | What they care about | How to communicate |
|----------|---------------------|-------------------|
| Product Manager | Timeline, trade-offs, scope | "This will take 3 days if we skip X, or 5 days with X" |
| Designer | Feasibility, constraints | "This animation requires 60fps — can we simplify?" |
| QA | Test surface, edge cases | "The tricky part is the retry logic — focus there" |
| Ops/DevOps | Resources, monitoring | "Adds 2 new API endpoints, expected < 100 req/s" |
| Other engineers | Architecture, patterns | Tech spec + PR description |

---

# Module 18: Feature Ownership · 特性交付

## End-to-End Delivery Checklist

### Discovery
- [ ] Problem validated (user interviews, data, support tickets)
- [ ] Success metric defined (conversion rate, error reduction, time saved)
- [ ] Scope agreed (MVP vs nice-to-have)

### Design
- [ ] Tech spec written and reviewed
- [ ] API contract defined (OpenAPI / Pact)
- [ ] Database schema finalized (migration ready)

### Implementation
- [ ] Feature flag created (safe-off)
- [ ] Core logic with unit tests
- [ ] API endpoints with integration tests
- [ ] Frontend with component tests
- [ ] Error states + loading states + empty states handled
- [ ] Accessibility audit (keyboard nav, screen reader, contrast)

### Pre-Release
- [ ] Code reviewed by 2+ engineers
- [ ] QA sign-off on acceptance criteria
- [ ] Performance tested (load test if user-facing)
- [ ] Monitoring dashboard created
- [ ] Runbook written (alerts + how to debug + how to disable)

### Release
- [ ] Feature flag enabled for internal team (validate in production)
- [ ] Gradual rollout: 10% → 50% → 100%
- [ ] Monitor: error rate, latency, business metrics
- [ ] If any metric degrades → kill switch (feature flag off)

### Post-Release
- [ ] Retrospective: what went well? what didn't?
- [ ] Cleanup: remove flag code after 2 sprints
- [ ] Documentation updated (API docs, internal wiki)
- [ ] Celebrate 🎉

---

## How to Use This Skill

1. **Identify** the engineering problem
2. **Navigate** to the relevant module (Ctrl+F module name)
3. **Apply** the checklist — don't skip items
4. **Implement** using the provided patterns
5. **Validate** against the engineering standards

Each module is designed to be self-contained — read only what you need for the task at hand.
