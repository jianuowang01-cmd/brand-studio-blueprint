# Brand Studio Blueprint

**A complete static workspace built with multiple AI agents.**

English | [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Architecture: Static First](https://img.shields.io/badge/Architecture-Static%20First-2563eb.svg)](#1-system-panorama-static-multi-agent-workspace)
[![Zero Backend](https://img.shields.io/badge/Backend-Zero%20DB%20%2F%20Zero%20Login-16a34a.svg)](#5-low-risk-deployment--continuous-data-pipeline)
[![NLU Engine](https://img.shields.io/badge/NLU%20Engine-ember--nlu--kit-f59e0b.svg)](https://github.com/jianuowang01-cmd/ember-nlu-kit)
[![Interactive Blueprint](https://img.shields.io/badge/Interactive-Blueprint%20Viewer-7c3aed.svg)](https://jianuowang01-cmd.github.io/brand-studio-blueprint/docs/)

> **Why I built this**: I had way too many scattered work documents and assets to dig through every day, so I built a self-contained static workspace powered by multiple lightweight AI agents to keep everything searchable in one place.
>
> **Companion Open-Source NLU Engine**: Looking for the runnable 5-layer lightweight NLU code & live playground behind this workspace? See [**`ember-nlu-kit`**](https://github.com/jianuowang01-cmd/ember-nlu-kit).  
> **Interactive Visual Guide**: Open the [**Interactive Blueprint Viewer**](https://jianuowang01-cmd.github.io/brand-studio-blueprint/docs/) (zero CDN dependencies, EN/ZH toggle).
>
> **What's New in `v1.1`**: Added [Anti-Bloat Governance](./docs/anti-bloat-governance.md) & reusable [`.agents/skills/release-audit`](./.agents/skills/release-audit/SKILL.md) Skill, fixed unhashed ESM/config cache headers (`/config.js`, `/src/*`), simplified FSM to zero-dependency native transition tables, hardened Tier 2 Browser AI (`opt-in` + per-query `clone()/destroy()`), and introduced slot lazy-loading & Lite/Full offline export. *(Previous `v1.0` preserved via Git Tag.)*

---

## Core Design Philosophy

Most internal brand & product-ops workspaces fall into two extremes:
- **Heavy SaaS / Custom Backend**: Requires servers, databases, OAuth logins, and constant maintenance before a team even validates daily workflows.
- **Uncontrolled LLM Wrapper**: Hallucinates specs/prices/URLs, leaks internal data to third-party APIs, and stalls on slow networks.

**Brand Studio Blueprint** proves a third path — **a complete, production-grade multi-agent workspace running 100% as static files**:

1. **Zero Backend, Zero Login, Zero Hallucination**: Every factual answer is retrieved deterministically from versioned static JSON chunks with clickable source citations (`[1][2]`).
2. **Decoupled NLU vs. Grounded Execution**: Lightweight NLU ([`ember-nlu-kit`](https://github.com/jianuowang01-cmd/ember-nlu-kit)) only converts natural language into a strict `Intent JSON`; specialist agents execute deterministic lookups.
3. **Single-File Prototype → High-Speed Chunked Static Site**: Cut initial HTML payload from **~14 MB down to ~153 KB (-98.9%)** while keeping **one-click local export everywhere** — every workbench slot exports ready-to-use deliverables client-side (**SVG, PNG, rich HTML, JSON, PDF**), and the whole workspace exports an **on-demand standalone offline HTML** copy.
4. **Smooth Enterprise Upgrade Path**: Start as a private static site today; add Edge AI (`POST /api/nlu`), SSO access control, or scheduled data pipelines later without rewriting the frontend.

---

## 1. Framework Architecture: Multiple Agents Invoking Pluggable Static Workbenches

The core idea of this framework is **decoupling the Multi-Agent Control Plane from Pluggable Static Workbenches**:
- **Workbenches are swappable by domain**: Any team can plug in their own utility generators, searchable JSON knowledge bases, or local analytics panels.
- **Multiple specialist agents invoke and orchestrate those workbenches**: Users can either click any tab manually **or** speak/type in one unified command bar (`@agent`, `/command`, or natural language) — specialist agents automatically query the right data workbenches, launch the right utility workbench, or combine outputs from several workbenches into one cited report.

```mermaid
flowchart TB
    USER["User Input: Natural Language · @Agent · /Command · Or Direct Tab Click"]

    subgraph CONTROL["Multi-Agent Control Plane (Shadow DOM Isolated)"]
        direction LR
        HUB["Agent Command Hub<br/>@Agent · /Command · Quick Chips"]
        NLU["Ember NLU Router<br/>(ember-nlu-kit)<br/>0ms Rules -> Optional Browser/Edge AI"]
        FSM["Lightweight Native FSM (Zero-Dep)<br/>clarify · review · direct · empty"]
        AGENTS["Specialist Agents<br/>Catalog · Archive · Radar · Creative · Utility · Telemetry"]
        HUB --> NLU --> FSM --> AGENTS
    end

    subgraph SHELL["Unified Static Shell (~153 KB HTML + Versioned App JS)"]
        direction LR
        INFRA["Hash Router (#tab) · Zero-Flicker Feature Flags<br/>Motion Toggle (React Bits Style) · Focus Mode · On-Demand Offline Bundler"]
    end

    subgraph WORKBENCHES["Pluggable Static Workbenches (Swappable Per Team · Every Slot Supports One-Click Local Export)"]
        direction LR
        W1["Slot A · Interactive Utility Workbenches<br/>• Brand Canvas (Colors/Logo/Type/Card)<br/>• Social Icons (Matrix/Contrast)<br/>• Email Signature (Templates)<br/>↳ 1-Click Export: SVG · PNG · Rich HTML · Tokens"]
        W2["Slot B · Lazy Knowledge Workbenches<br/>• Product Finder (MiniSearch + CSV Overlay)<br/>• Content Archive (Lazy Covers + Append)<br/>• Competitor Radar (Normalized Brands)<br/>↳ 1-Click Export: JSON Snapshots · Cited Briefs"]
        W3["Slot C · Output & Telemetry Workbenches<br/>• Feature-Flagged Notes & Report Cards<br/>• Local Usage Analytics + Timeline Scrubber<br/>↳ 1-Click Export: Pure-JS PDF · Markdown Copy"]
    end

    subgraph STORAGE["Static Chunked Storage & Local Export Outputs"]
        direction LR
        D1["/data/*.json?v=hash<br/>(Lazy Loaded On First Query)"]
        D2["/assets/* (loading=lazy)<br/>(Immutable CDN Cache)"]
        D3["1-Click Client Deliverables<br/>Per-Slot: SVG / PNG / JSON / PDF<br/>Whole-App: Offline HTML Bundle"]
    end

    USER --> HUB
    USER -.->|Direct Manual Tab Access| SHELL
    SHELL --- WORKBENCHES
    AGENTS ==>|Open / Configure Tool| W1
    AGENTS ==>|Parallel Grounded Lookup| W2
    AGENTS ==>|Brief / PDF / Usage Summary| W3
    W2 -.->|Lazy Cache| D1 & D2
    W1 -.->|Lazy Guides| D2
    W1 & W2 & W3 ==>|1-Click Local Export| D3
    SHELL ==>|On-Demand Offline HTML| D3
    WORKBENCHES -.->|logAction()| W3
```

### Pluggable Workbench Slots (With Multi-Agent Invocation & One-Click Export)

| Framework Slot | How Multiple Agents Invoke It | One-Click Client-Side Export | Reference Example (Swappable) |
|---|---|---|---|
| **Slot A · Utility Workbenches** | Utility/Template Agents match intent and open the configured generator or return ready-to-use templates | **Vector SVG** (business cards/marks), **PNG** (social avatars), **HEX/RGB/CMYK/Pantone** tokens, **Rich HTML** email signatures | Brand Canvas, Social Icons, Email Signature *(swap for config/SOP/checklist generators)* |
| **Slot B · Knowledge Workbenches** | Catalog / Archive / Radar Agents run parallel deterministic queries against lazy JSON chunks and assemble cited `[1][2]` reports | **Portable JSON snapshots** (`Export data`), **cited report briefs** ready to copy/share | Product Finder, Content Archive, Competitor Radar *(swap for wikis, FAQs, vendor/pricing DBs)* |
| **Slot C · Output & Telemetry** | Creative Agents compile cross-workbench findings; Telemetry Agent summarizes local `localStorage` KPIs on demand | **Pure-JS PDF documents** (`downloadPDF`), **structured Markdown copy**, plus **whole-workspace Offline HTML bundle** | Optional Notes/PDF, Local Usage Analytics *(swap for review packets, local audit logs)* |

Full pluggable framework breakdown: [`docs/workspace-modules.md`](./docs/workspace-modules.md)

---

## 2. Multi-Agent Orchestration & Conversation State Machine

Rather than dumping raw text into a single prompt, every user request moves through a predictable **state-machine lifecycle** with explicit ambiguity handling and gap transparency.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Parsing : User submits query (@agent / /brief / free text)
    Parsing --> Clarify : Ambiguous shorthand detected (e.g. 500 / ５００)
    Clarify --> Parsing : User clicks candidate chip (NFKC-safe replace)

    Parsing --> Dispatching : Validated Intent JSON from Schema Firewall
    Dispatching --> ParallelFetch : Lazy-load required /data/*.json chunks (race-guarded)

    ParallelFetch --> ReviewCard : Multi-agent / brief / date-scoped / filtered report
    ParallelFetch --> DirectView : Single-module scoped lookup with hits
    ParallelFetch --> EmptyGuide : Zero hits (list missing dimensions & filters)

    ReviewCard --> Idle : Copy brief / Export PDF / Save note (if enabled)
    ReviewCard --> Parsing : Multi-turn follow-up ("summarize") or 5-way drill-down
    DirectView --> Parsing : Edit scope or refine filter
    EmptyGuide --> Parsing : Broaden date/channel/exclusion filters
```

### Key Orchestration Rules
- **Authoritative Deterministic Guard**: Explicit entities (SKUs, brands, channels, dates, exclusions) are resolved in `0ms` locally and never overwritten by fuzzy semantic suggestions.
- **Grounded Evidence & Gap Transparency**: Every report card groups findings by specialist agent, attaches clickable `[1][2]` source citations sanitized by `safeUrl()`, and explicitly calls out **what is missing** (e.g., *"Catalog specs found, but 0 recent videos matched this filter"*) instead of fabricating filler.
- **Immutable Base + Mutable Session Overlay**: Users can import a temporary CSV in-tab to test new items without mutating the cached immutable base dataset.

Deep dive: [`docs/multi-agent-orchestration.md`](./docs/multi-agent-orchestration.md)

---

## 3. Frontend Performance Architecture (`14.03 MB → 153 KB`)

Many internal AI tools begin as a single portable HTML file — great for demos, terrible once hundreds of records and cover images bloat it past 14 MB. Here is the exact **zero-backend refactoring blueprint** that cuts initial load by **98.9%** without losing offline portability:

```mermaid
flowchart LR
    subgraph BEFORE["Before: Monolithic Single-File HTML"]
        B1["index.html (14.03 MB)<br/>• Inline JSON Datasets (~13.7 MB)<br/>• Hundreds of Base64 Covers (~12.4 MB)<br/>• Inline App Logic (~1.5 MB)<br/>• Eager AI Model Preload on Boot"]
    end

    subgraph AFTER["After: Static Chunked Architecture"]
        direction TB
        A1["1. Lightweight Shell<br/>index.html (~153 KB) + app.js (~628 KB)<br/>Instant First Paint & TTI"]
        A2["2. Race-Safe Lazy JSON Store<br/>getTable(name) + viewRequestSeq<br/>Loads /data/*.json ONLY when queried"]
        A3["3. Native Media Lazy Loading<br/>External /assets/covers/* + loading='lazy'<br/>Immutable 1-Year CDN Cache"]
        A4["4. On-Demand AI & Offline Export<br/>• Browser AI loaded ONLY for open queries<br/>• Offline HTML assembled ONLY on Download click"]
    end

    BEFORE ==>|"Zero-Backend Split<br/>(-98.9% Initial HTML)"| AFTER
```

### Production Engineering Details
- **Race-Condition Guard (`viewRequestSeq`)**: Rapidly switching tabs increments a monotonic sequence counter; stale in-flight fetches are discarded automatically so the UI never flashes out-of-order views.
- **Self-Evicting Error Cache**: Only successful same-origin JSON reads stay cached; network failures evict themselves from the `Map` so retrying works cleanly.
- **Shadow DOM Style Isolation**: Mounting the multi-agent workspace inside a Shadow Root guarantees complex chat/report styles never bleed into or collide with the host brand studio UI.
- **Zero-Flicker Feature Flags**: Optional modules (such as Notes) are hidden statically via HTML `[hidden]` + CSS before first paint and toggled cleanly from runtime `config.js`, keeping the underlying code ready without visual flicker.

Deep dive: [`docs/performance-and-offline.md`](./docs/performance-and-offline.md)

---

## 4. On-Demand Offline HTML Bundler Flow

Teams often love being able to email a single self-contained `.html` file that works with zero internet. Instead of punishing every online visitor with a 14 MB download, assemble the offline bundle **only on demand**:

```mermaid
sequenceDiagram
    actor User
    participant App as Static Web App (153 KB)
    participant CDN as Static Host / CDN
    participant Browser as Client Blob Engine

    Note over User,CDN: Normal online browsing — never downloads offline templates
    User->>App: Open Workspace
    App->>CDN: Fetch index.html + app.js (fast first paint)

    Note over User,Browser: Triggered ONLY when user clicks "Download Offline Copy"
    User->>App: Click "Download Offline HTML"
    App->>CDN: Parallel fetch offline-shell + latest /data/*.json
    CDN-->>App: Shell template + fresh JSON chunks
    App->>Browser: Escape "<" as "\u003c" & inject datasets into shell
    Browser-->>User: Trigger local download (standalone-workspace.html)
```

---

## 5. Low-Risk Deployment & Continuous Data Pipeline

Designed for small teams that want **zero server ops today**, **private data security**, and **effortless daily data updates**:

```mermaid
flowchart LR
    subgraph SOURCE["Private Source of Truth"]
        GIT["Private Git Repository<br/>• Static UI Shell & Agents<br/>• /data/*.json Datasets<br/>• _headers Cache Policy"]
        UPD["Data Refresh Flow<br/>Manual Edit / AI Assistant Commit<br/>or Scheduled Sync Script"]
        UPD -->|git push| GIT
    end

    subgraph HOST["Edge Static Hosting (Cloudflare Pages)"]
        BUILD["Auto-Deploy on Push (~30s)<br/>Zero Build Step Required"]
        ACCESS["Optional Zero-Trust Gate<br/>Cloudflare Access (Email OTP)"]
        EDGE["Optional Tier 1 Edge NLU<br/>Pages Function + Workers AI"]
    end

    subgraph CLIENT["End-User Browser"]
        WEB["Fast Global Static Site<br/>Works on Desktop & Mobile"]
        OFFLINE["Optional Offline HTML Copy<br/>Zero Network Dependency"]
    end

    GIT --> BUILD --> ACCESS --> WEB
    WEB -.->|Optional Config Flip| EDGE
    WEB -.->|On Click| OFFLINE
```

Deep dive: [`docs/deployment-and-evolution.md`](./docs/deployment-and-evolution.md)

---

## 6. Reusable AI Skills (`data-sync` + `release-audit`)

This repository ships with **two complementary, bilingual (EN/ZH) Agent Skills** compatible with Antigravity and Agent-Skill-aware coding assistants:

### A. `.agents/skills/data-sync` — Safe Dataset Updates ([`SKILL.md`](./.agents/skills/data-sync/SKILL.md))
- **Safe Single-Platform Incremental Merge (`scripts/merge_dataset.py`)**: Auto-transcodes `UTF-8-SIG` / `UTF-8` / `GB18030`, normalizes platform URLs (including Instagram `/<user>/reel/<ID>/` paths), deduplicates strictly by unique page ID, preserves untouched platforms, backs up to temp dir, and writes atomically.
- **Overwrite-Protected Standalone Converter (`scripts/ingest_utf8_json.py`)**: Refuses to overwrite existing non-empty JSON datasets unless `--force-replace` is passed, uses atomic writes, and prints the short SHA-256 `?v=<hash>`.
- **Pre-Publish Safety Gate (`scripts/pre_publish_audit.py`)**: Checks UTF-8 integrity, validates JSON schema, blocks duplicate unique page IDs and accidental row/platform drops vs. `git HEAD`, and blocks leaked local paths or private terms.

### B. `.agents/skills/release-audit` — Anti-Bloat & Pre-Release Gate ([`SKILL.md`](./.agents/skills/release-audit/SKILL.md))
- **Bundle Size & CSS Layer Ratchet (`scripts/release_audit.py`)**: Compares HTML/JS/offline bundle sizes against `git HEAD` and blocks appending new inline `<style>` layers.
- **Asset & Cache Hygiene**: Detects duplicate large Base64 payloads, missing `_headers` rules for unhashed `/config.js` & `/src/*`, oversized images, and duplicate image files.
- **Low-Token AI Governance**: Deep dive in [`docs/anti-bloat-governance.md`](./docs/anti-bloat-governance.md) (coarse-grained 10–15 file modularity, `src/` vs. `dist/` separation, Git Tag history instead of dead code).

---

## Repository Map

```text
brand-studio-blueprint/
├── README.md                          # English full architecture blueprint & 5 Mermaid diagrams
├── README.zh-CN.md                    # Chinese full architecture blueprint (简体中文)
├── LICENSE                            # MIT License
├── .agents/
│   └── skills/
│       ├── data-sync/                 # Reusable bilingual Agent Skill (safe incremental merge, audit & deploy)
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   ├── merge_dataset.py
│       │   │   ├── ingest_utf8_json.py
│       │   │   └── pre_publish_audit.py
│       │   └── references/
│       │       └── cloudflare-pages.md
│       └── release-audit/             # Reusable bilingual Agent Skill (anti-bloat gate, CSS ratchet & cache audit)
│           ├── SKILL.md
│           └── scripts/
│               └── release_audit.py
└── docs/
    ├── index.html                     # Interactive bilingual Blueprint Viewer (GitHub Pages ready)
    ├── workspace-modules.md           # Deep dive: Pluggable workbenches, multi-agent calls & 1-click export
    ├── multi-agent-orchestration.md   # Deep dive: Agent contracts, native FSM, citations & gaps
    ├── performance-and-offline.md     # Deep dive: 14 MB -> 153 KB chunking, cache matrix & tiered offline export
    ├── anti-bloat-governance.md       # Deep dive: Anti-bloat rules, low-token modularity & Git rollback hygiene
    └── deployment-and-evolution.md    # Deep dive: Private Git + Static Pages + Enterprise migration
```

## Open-Source Credits & References

The end-to-end chunked static architecture (`14.03 MB → 153 KB`), race-safe lazy data store, Shadow DOM workspace isolation, deterministic-first NLU guard, and on-demand offline HTML bundler were designed and refined directly from real-world workflow bottlenecks.

GitHub open-source projects used in or conceptually inspiring parts of this architecture:

- **Core Building Blocks Used in the Architecture**
  - [lucaong/minisearch](https://github.com/lucaong/minisearch) (MIT) — Lightweight client-side fuzzy & prefix full-text search for local JSON catalogs.
  - [statelyai/xstate](https://github.com/statelyai/xstate) (MIT) — State-machine design inspiration (production static builds can replace it with a 6-line zero-dependency native transition table).
  - [huggingface/transformers.js](https://github.com/huggingface/transformers.js) (Apache-2.0) — Optional on-demand browser semantic routing runtime (via `ember-nlu-kit`).
- **Architectural & UI Interaction Inspiration**
  - [DavidHDev/react-bits](https://github.com/DavidHDev/react-bits) (MIT) — Inspiration for interactive UI motion, tactile card transitions, and micro-interaction patterns across the workspace.
  - [TiddlyWiki/TiddlyWiki5](https://github.com/TiddlyWiki/TiddlyWiki5) (BSD-3-Clause) — Pioneering inspiration for zero-backend, single-file offline-portable personal workspaces.
  - [aurelio-labs/semantic-router](https://github.com/aurelio-labs/semantic-router) (MIT) — Inspiration for embedding-based intent routing over free-form LLM generation.

## Related Repositories

- [**`ember-nlu-kit`**](https://github.com/jianuowang01-cmd/ember-nlu-kit) — The runnable, zero-dependency 5-layer lightweight NLU engine extracted from this architecture, complete with interactive playground and automated regression tests.

## License

[MIT](./LICENSE)
