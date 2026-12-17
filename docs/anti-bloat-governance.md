# Anti-Bloat Governance & Low-Token AI Iteration
# AI 协同迭代下的反膨胀治理与低 Token 工程规范

[← Back to README (EN)](../README.md) | [← 返回中文蓝图](../README.zh-CN.md)

---

## 1. Why AI-Iterated Static Workspaces Bloat / 为什么纯静态站容易越改越胖？

Static single-file or hand-patched sites often start sleek (~150 KB), yet after dozens of AI-assisted iterations they silently accumulate "geological strata":

- **Appended `<style>` layers**: Instead of editing existing CSS, new `<style>` blocks get appended to `index.html`, causing the same selector (such as `header nav button`) to be overridden 20–30 times while deleted views leave dead IDs/classes behind.
- **Unreferenced Base64 payloads**: Legacy inline images stay embedded in HTML/JS long after their UI was replaced, wasting 100+ KB on every first paint.
- **Online/Offline drift**: Hand-maintaining an online bundle (`app.js`) and an offline mirror (`offline.txt`) causes bug fixes in one path to miss the other.
- **Heavy non-first-paint modules in the main bundle**: Utility tools like rich email-signature builders (200+ KB of CSS/templates) load eagerly even when a visitor never opens that tab.

---

## 2. Four Core Anti-Bloat Rules / 四条核心反膨胀原则

### Rule A · Keep History in Git, Never Inside Active Source Files（靠 Git 留底，不在源码里囤积旧代码）
- **Active files** contain only live, executed code. When replacing a parser, state machine, or stylesheet rule, **delete the old implementation immediately**.
- **Rollback & debugging history** belong exclusively to **Git (`commit`, `tag`, `git diff`, `git show`)**. Git history costs **0 extra tokens** during normal AI code searches and **0 bytes** for site visitors.

### Rule B · Separate `src/` From Generated `dist/`（源与产物分离，单一真源）
- Edit **only** `src/` and `config.js`. Never hand-edit generated bundles (`dist/` or `offline*.txt`) when a sync or build script owns them.
- Use one deterministic build/sync command to generate online assets, offline templates, SRI hashes, CSP hashes, and `?v=<hash>` links from the exact same source.

### Rule C · Coarse-Grained Modularity for Low-Token AI Editing（粗粒度模块化：最省 Token、最少扫盘）
- **Monolithic file (6,000+ lines)**: Forces AI tools to search and read thousands of irrelevant lines (30k–80k tokens per small change).
- **Over-fragmented micro-files (150+ files)**: Forces AI tools to hop across dozens of tiny files, inflating tool-call turns and scan overhead.
- **Sweet spot**: Split by functional workbench slot into **10–15 coarse-grained source files (~200–600 lines each)** plus a 20-line **File Map** pointing each UI area to its exact file, while excluding `dist/`, `assets/covers/`, and `.git/` from routine scans.

### Rule D · Lazy-Load Heavy Slots & Tier Offline Exports（重型槽位懒加载 + 双档离线导出）
1. **Dynamic `import()` per heavy workbench slot**: Load heavy utility editors (e.g., Signature Builder, Canvas generators) and heavy data snapshots (e.g., Radar JSON) only when their tab is opened or invoked by an Agent.
2. **Dual-tier Offline HTML Export**:
   - **Lite Offline Copy (~1–2 MB, default)**: Bundles UI + NLU + full structured JSON tables while keeping large cover/print images as external links — fast export, zero mobile OOM.
   - **Full Offline Copy (optional)**: Adds progress feedback, **per-image retry (3 attempts)** so one transient blip across hundreds of assets never aborts the whole export, and skips oversized print-resolution masters in favor of compressed previews.

---

## 3. Automated Release Guard (`.agents/skills/release-audit`) / 自动化防膨胀门禁

Pair `.agents/skills/data-sync` (for datasets) with [`.agents/skills/release-audit`](../.agents/skills/release-audit/SKILL.md) (for code & static assets) so every release automatically checks:

- Bundle size delta vs. `git HEAD` (flags unexpected >15% bloat)
- Inline `<style>` block **ratchet** (count may stay flat or decrease, never increase)
- Duplicate large Base64 images and unreferenced inline image keys
- `_headers` cache coverage for unhashed ESM/config entrypoints (`/config.js`, `/src/*`, `/offline*.txt`)
- Oversized assets and preview-larger-than-full regressions
