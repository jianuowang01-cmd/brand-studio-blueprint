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
| Browser AI Model | Preloaded eagerly at startup | **Opt-in / 0 bytes by default** | Tier 2B off by default (opt-in via config); Tier 2A Chrome AI isolates each query via `session.clone()` + `destroy()` |
| Heavy Utility Modules | Bundled eagerly in main JS | **Lazy `import()` per slot** | Heavy tools (e.g. Signature Builder, Radar snapshots) load only when opened |
| Offline Single HTML | Forced on every online visitor | **Tiered On-Demand Export** | **Lite** (~1–2 MB, default) or **Full** (optional, with per-image retry & no oversized print masters) |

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
/                 -> Cache-Control: public, no-cache, no-transform
/*.html           -> Cache-Control: public, no-cache, no-transform
/app.js           -> Cache-Control: public, max-age=0, must-revalidate
/i18n.js          -> Cache-Control: public, max-age=0, must-revalidate
/config.js        -> Cache-Control: public, max-age=0, must-revalidate
/src/*            -> Cache-Control: public, max-age=0, must-revalidate
/offline-shell.txt -> Cache-Control: public, max-age=0, must-revalidate
/offline.txt      -> Cache-Control: public, max-age=0, must-revalidate
/data/*           -> Cache-Control: public, no-cache
/assets/*         -> Cache-Control: public, max-age=31536000, immutable
```

> **Key Rule / 核心原则**：Content-hashed static assets (`/assets/*`) can be cached forever (`immutable`). Any unhashed ESM module or runtime config (`/config.js`, `/src/*`, `/offline*.txt`) **must** revalidate (`max-age=0, must-revalidate`) so config or NLU fixes propagate immediately without stale-cache drift.

---

## 5. Tiered Offline Export & Resilience / 双档离线导出与重试

When a workspace grows to hundreds of thumbnails and multi-megabyte brand masters, embedding every image as Base64 into one HTML Blob can exceed 50+ MB and risk mobile OOM or single-request failure:
- **Lite Offline Copy (~1–2 MB, recommended default)**: Bundles the full UI shell, NLU rules, and structured `/data/*.json` while keeping cover media as external links.
- **Full Offline Copy (optional)**: Adds **per-image retry (3 attempts)** inside the concurrent worker pool, skips oversized print-resolution masters in favor of compressed previews, and exposes progress feedback.

See also: [Anti-Bloat Governance & Low-Token AI Iteration](./anti-bloat-governance.md).
