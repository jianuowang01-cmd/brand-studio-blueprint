# Pluggable Static Workbench Framework Driven by Multiple Agents
# 多 Agent 驱动的可插拔静态工作台框架

[← Back to README (EN)](../README.md) | [← 返回中文蓝图](../README.zh-CN.md)

---

## Core Architectural Idea / 核心建构思路

Rather than hardcoding a single-purpose chatbot or a rigid set of pages, this framework separates **the multi-agent control plane** from **pluggable static workbenches**:

- **Every workbench is a swappable slot with built-in one-click export**: You can use any workbench manually via the top tab bar, swap its domain entirely to fit your team, and **export ready-to-use deliverables locally in one click** (SVG, PNG, rich HTML, JSON snapshots, PDF briefs, or an entire standalone offline HTML copy) with zero server rendering.
- **Multiple specialist agents invoke and compose those workbenches**: When a user types a natural-language request, `@agent`, or `/command`, the NLU router ([`ember-nlu-kit`](https://github.com/jianuowang01-cmd/ember-nlu-kit)) dispatches one or more specialist agents to **query data workbenches, trigger utility workbenches, or jump directly to the right tool** — then unifies their outputs inside a single cited report or direct view.

这套框架的核心不是写死几个固定页面，而是把 **「多 Agent 调度控制面」**、**「可插拔的静态工作台槽位」** 与 **「全槽位纯前端一键导出」** 结合在一起：

- **工作台板块全部可按需替换，且自带一键导出**：既可以点击顶部导航手动使用，也可以按团队业务（品牌运营、研发文档、HR、客服）自由替换具体内容；每个槽位都能在浏览器端**一键导出成品交付物**（SVG、PNG、富文本、JSON 快照、PDF 简报，以及整站离线单文件 HTML），零服务端依赖；
- **由多个专职 Agent 统一调用这些工作台**：用户只要在命令栏或对话流里发一句话、输入 `@模块` 或 `/指令`，就会由对应的专职 Agent 自动去**查知识库工作台、唤起效率工具工作台、或者串联多个工作台生成综合简报**。

---

## 1. Control Plane vs. Pluggable Workbenches / 多 Agent 调用工作台架构图

```mermaid
flowchart TB
    USER["User Entry: Natural Language · @Agent · /Command · Or Direct Tab Click"]

    subgraph CONTROL["Multi-Agent Control Plane (Shadow DOM Isolated)"]
        direction LR
        NLU["Ember NLU Router<br/>(ember-nlu-kit)"]
        FSM["XState State Machine<br/>clarify · review · direct · empty"]
        AGENTS["Specialist Agents<br/>Catalog · Archive · Radar · Creative · Utility · Telemetry"]
        NLU --> FSM --> AGENTS
    end

    subgraph SHELL["Reusable Static Shell Infrastructure"]
        direction LR
        INFRA["Hash Router (#tab) · Zero-Flicker Feature Flags<br/>Motion Toggle (React Bits Style) · Focus Mode · Offline Bundler"]
    end

    subgraph SLOTS["Pluggable Static Workbenches (Swappable Per Team · Built-In One-Click Export)"]
        direction LR
        S1["Slot A · Interactive Utility Workbenches<br/>• Brand Canvas · Social Icons · Email Signature<br/>↳ 1-Click Export: SVG · PNG · Rich HTML"]
        S2["Slot B · Lazy Knowledge Workbenches<br/>• Product Finder · Content Archive · Competitor Radar<br/>↳ 1-Click Export: JSON Snapshots · Cited Briefs"]
        S3["Slot C · Output & Telemetry Workbenches<br/>• Optional Notes/PDF · Local Usage Analytics<br/>↳ 1-Click Export: Pure-JS PDF · Markdown"]
    end

    EXPORT["Zero-Backend Local Export Layer<br/>Per-Slot Deliverables (SVG/PNG/JSON/PDF)<br/>+ Whole-Workspace Standalone Offline HTML"]

    USER --> CONTROL
    USER -.->|Direct Manual Access| SHELL
    SHELL --- SLOTS
    AGENTS ==>|Invoke / Open Tool| S1
    AGENTS ==>|Deterministic Query| S2
    AGENTS ==>|Export / Summarize / Log| S3
    S1 & S2 & S3 ==>|Slot 1-Click Export| EXPORT
    SHELL ==>|Whole-App Offline Export| EXPORT
```

---

## 2. How Multiple Agents Call Each Workbench Slot / 多 Agent 如何调用各类工作台

| Workbench Slot / 工作台槽位 | Reference Example Included / 当前参考实现示例 | How Agents Invoke It / 多 Agent 调用方式 | Swap For Other Teams / 其他团队可替换为 |
|---|---|---|---|
| **Slot A: Interactive Utility Workbenches**<br/>交互式工具工作台 | **Brand Canvas** (HEX/RGB/CMYK/Pantone, Logo, Type, Flip Card SVG)<br/>**Social Icons** (Matrix, WCAG Contrast, PNG)<br/>**Email Signature** (New/Reply templates, Rich copy) | Utility/Template Agent matches intent (e.g. *"email signature for reply"*) → jumps directly to the configured template/tool or returns ready-to-use snippets & setup guides. | Config generators, code/API template builders, onboarding checklists, design token kits |
| **Slot B: Lazy Knowledge Workbenches**<br/>按需分片知识库工作台 | **Product Finder** (`MiniSearch` + in-tab CSV overlay)<br/>**Content Archive** (bilingual taxonomy + lazy covers + append)<br/>**Competitor Radar** (canonical brands + JSON Export/Load) | Catalog / Archive / Radar Agents run **parallel deterministic queries** against lazy-loaded `/data/*.json?v=hash` chunks, then synthesize verified evidence with `[1][2]` citations and gap warnings. | Internal wikis, SOP libraries, release notes, ticket archives, vendor/pricing catalogs |
| **Slot C: Output & Telemetry Workbenches**<br/>输出与本地统计工作台 | **Optional Notes & Client PDF** (zero-flicker `[hidden]` toggle + `makePDF()`)<br/>**Local Usage Analytics** (`localStorage` KPIs + interactive Timeline Scrubber) | Creative Agents (Hooks / Storyboard) push structured briefs to clipboard or PDF; Telemetry Agent queries local `localStorage` counts (`Today / 7d / 30d`) on demand without external trackers. | Team review packets, exportable audit logs, sprint summaries, local productivity stats |

---

## 3. Shared Shell Patterns (Reusable Across Every Workbench) / 全工作台通用壳体能力

Regardless of which custom workbenches you plug into Slots A, B, and C, every module inherits the same static engineering foundation:

1. **Zero-Build Static Shell & Hash Routing (`#tab`)**: Every workbench is directly linkable and loads cleanly on static hosting without server-side routing rules.
2. **Expressive Micro-Interactions with Accessibility Escape Hatch**: Interactive cards, transitions, and tactile feedback (inspired by [`react-bits`](https://github.com/DavidHDev/react-bits)) paired with a global **`Motion: On/Off`** toggle and **`Hide/Show panels`** focus mode.
3. **Immutable Snapshot + Mutable Session Overlay**: Knowledge workbenches cache immutable JSON snapshots from `/data/*.json` while allowing temporary in-tab CSV imports, record appends, or local JSON Export/Load.
4. **Shadow DOM Control-Plane Isolation**: Keeping the multi-agent chat & state machine inside `attachShadow()` guarantees that styling any new custom workbench never breaks the conversational control plane.
5. **100% Local Action Ledger (`logAction`)**: Every manual click or agent invocation logs locally to `localStorage`, feeding the Usage Analytics workbench with zero privacy risk.
