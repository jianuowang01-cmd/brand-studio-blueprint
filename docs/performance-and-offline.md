# Frontend Performance, Isolation & Offline Packaging
# 前端性能重构、样式隔离与离线按需打包

[← Back to README (EN)](../README.md) | [← 返回中文蓝图](../README.zh-CN.md)

---

## 1. Benchmark Summary / 优化前后对比

Migrating from a single-file prototype to a static chunked architecture requires **zero backend code** and delivers an immediate step-change in Time-to-Interactive:

| Layer / 层面 | Monolithic Single-File | Static Chunked Architecture | Engineering Lever / 核心手段 |
|---|---|---|---|
| Initial HTML | ~14.03 MB (~9.9 MB gzipped) | **~153 KB (-98.9%)** | Externalized `/data/*.json` & `/assets/covers/*` |
| Main App Script | ~1.46 MB (blocked behind data) | **~628 KB** (loads immediately) | Decoupled script entrypoint from embedded tables |
| Cover Media | Hundreds of base64 strings inline | **0 bytes on first paint** | External files + native `loading="lazy"` + immutable cache |
| Browser AI Model | Preloaded eagerly at startup | **0 bytes on first paint** | Loaded only for open colloquial queries with `2500ms` timeout |
| Offline Single HTML | Forced on every online visitor | **On-demand Blob assembly** | Fetched & bundled only when user clicks Download |

---

## 2. Race-Condition-Safe Lazy Data Store / 竞态安全的按需数据层

```mermaid
flowchart TD
    CLICK["User Switches View / Runs Query"] --> SEQ["Increment viewRequestSeq (++seq)"]
    SEQ --> CACHE{"rawTables.has(name)?"}
    CACHE -->|Hit| PROM["Reuse Cached Promise"]
    CACHE -->|Miss| FETCH["fetch('/data/name.json?v=hash', { mode: 'same-origin' })"]
    FETCH -->|OK & Valid Array| PROM
    FETCH -->|Network / Parse Error| EVICT["rawTables.delete(name)<br/>(Self-Evict So Retry Works)"]
    PROM --> GUARD{"seq === viewRequestSeq?"}
    GUARD -->|Yes| RENDER["Render View / Run Agent"]
    GUARD -->|No - User Switched Away| DROP["Discard Stale Callback"]
```

---

## 3. Shadow DOM Isolation & Zero-Flicker Feature Flags

### Shadow DOM Workspace (`attachShadow`)
- Mounting the conversational multi-agent workspace inside a Shadow Root isolates layout, typography, chat bubbles, and report card CSS from the outer brand studio shell.
- **Gotcha to Watch**: Helper selectors scoped to `shadowRoot` cannot reach outer-document elements (such as a top navbar button). Any cross-boundary UI guard (like checking if an optional top-level feature tab is enabled) must explicitly query `document.getElementById(...)` or read from the shared runtime config object.

### Zero-Flicker Optional Modules
- To temporarily disable an optional tab (e.g., Notes) without deleting its underlying codebase:
  1. Add the `hidden` attribute directly in initial HTML + `[hidden] { display: none !important; }` in CSS so it never flashes before JS executes.
  2. Read the boolean flag from `config.js` at runtime to toggle both directions cleanly when re-enabled later.

---

## 4. Caching Header Matrix (`_headers`) / 分层缓存策略

```text
/                 -> Cache-Control: public, max-age=0, must-revalidate
/*.html           -> Cache-Control: public, max-age=0, must-revalidate
/data/*           -> Cache-Control: public, max-age=300, stale-while-revalidate=3600
/assets/*         -> Cache-Control: public, max-age=31536000, immutable
/src/*            -> Cache-Control: public, max-age=3600, stale-while-revalidate=86400
```

Because HTML entrypoints always revalidate while referencing `?v=<content-hash>` JSON URLs, pushing a data update propagates cleanly without users ever getting stuck on stale cached JSON.
