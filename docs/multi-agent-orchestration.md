# Multi-Agent Orchestration & State Machine Design
# 多 Agent 编排与状态机设计

[← Back to README (EN)](../README.md) | [← 返回中文蓝图](../README.zh-CN.md)

---

## 1. Specialist Agent Matrix / 专职 Agent 职责矩阵

Instead of one monolithic prompt trying to answer everything, the static workspace divides responsibilities into deterministic specialist modules coordinated by one lightweight NLU router ([`ember-nlu-kit`](https://github.com/jianuowang01-cmd/ember-nlu-kit)):

| Role / 模块 | Input Scope / 负责范围 | Retrieval Mechanism / 检索机制 | Output Contract / 输出契约 |
|---|---|---|---|
| **Catalog Agent** | Product specs, prices, accessories, flagship comparisons | Exact SKU map + MiniSearch fuzzy/prefix index + optional in-tab CSV overlay | Verified product rows + spec highlights |
| **Content Archive Agent** | Historical social posts, videos, reels, articles, campaigns | Bilingual synonym taxonomy + channel/date/media-type filters | Chronological media cards + lazy cover URLs |
| **Competitor Radar Agent** | Rival brand updates, pricing, promos, channel presence | Canonical brand normalization + rival SKU isolation | Filtered rival snapshots (exclusion-safe) |
| **Hooks & Storyboard Agents** | Creator briefs, opening hooks, filming shot lists | Triggered by `/brief` or explicit creative cues without hijacking factual lookups | Structured creative brief sections |
| **Utility & Ops Modules** | Brand kit (colors/type/logos), email signatures, client PDF export, local analytics | Pure client-side DOM/Canvas/PDF generators + `localStorage` ledger | Instant copy/download, zero backend calls |

---

## 2. Grounded Report Assembly / 零幻觉报告拼装逻辑

```mermaid
flowchart LR
    PLAN["Sanitized Intent JSON<br/>(models, brands, channels,<br/>range, exclude, brief)"] --> EXEC["Parallel Deterministic Queries<br/>(Only Active Agents Execute)"]
    EXEC --> EVID["Collected Grounded Evidence<br/>Each item carries a safeUrl() citation"]
    EVID --> GAPS["Explicit Gap Detector<br/>Checks requested scope vs. matched rows"]
    GAPS --> CARD["Interactive Report Card<br/>• Grouped Findings [1][2]<br/>• Coverage Gap Warnings<br/>• Next-Step Suggestions<br/>• 5-Way Drill-Down Chips"]
```

### Why Gap Transparency Matters / 为什么必须显式暴露缺口
- When a user asks for a flagship product's specs **and** last month's video posts, but no videos were published last month, a black-box LLM often hallucinates fake video titles.
- In this architecture, the report builder compares **requested agents & filters** against **non-empty deterministic hits**, automatically rendering an explicit gap notice so operators immediately know where content is missing.
- Excluded dimensions (e.g., `exclude: { models: ["NX500"] }`) are **never** flagged as missing gaps.

---

## 3. Multi-Turn Follow-Up & Scope Editing / 多轮追问与范围编辑

1. **Context Follow-Ups**: Short utterances like *"summarize this"* or *"帮我总结一下"* are detected via `isContextFollowup` and operate over the previous turn's verified evidence instead of resetting scope.
2. **Clarification Loop (`clarify`)**: Ambiguous shorthand (including fullwidth digits like `５００`) pauses execution before data retrieval, displays candidate SKU buttons, and uses NFKC-safe boundary replacement (`replaceUnclearToken`) to prevent infinite clarify loops.
3. **5-Way Drill-Down**: Every report card exposes quick one-click follow-up actions (e.g., focus on specs, filter by channel, inspect rival pricing, draft creator brief, or copy structured markdown).
