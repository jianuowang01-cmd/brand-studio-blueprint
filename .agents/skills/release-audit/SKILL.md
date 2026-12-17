---
name: release-audit
description: >-
  Reusable pre-release code hygiene and anti-bloat gate for AI-iterated static
  web workspaces. Checks bundle size deltas vs. git HEAD, inline <style> layer
  ratchets, duplicate Base64 images, unhashed ESM cache headers (_headers), and
  oversized or duplicate image assets before committing or publishing.
---

# `release-audit` — Anti-Bloat & Pre-Release Hygiene Skill
# `release-audit` — 静态工作台防膨胀与发版前体检 Skill

A zero-dependency companion to `.agents/skills/data-sync`. While `data-sync` protects `/data/*.json` updates, `release-audit` prevents AI-assisted code edits from accumulating CSS strata, dead Base64 assets, online/offline drift, or stale cache headers.

与 `.agents/skills/data-sync` 配套使用的发版前体检 Skill：`data-sync` 负责守护数据安全，`release-audit` 负责防止 AI 多轮迭代带来的 CSS 叠层、死图滞留、体积暴涨与缓存失效盲区。

---

## Core Rules / 核心原则

1. **In-Place Edits Only / 原地修改不叠层**：Modify existing CSS rules and delete replaced code immediately. Use Git commits/tags (`v1.0`, `v1.1`) for rollback instead of keeping dead code inside active files.
2. **Low-Token File Map First / 先查地图再读文件**：Maintain a short file map of your 10–15 core source files and avoid scanning large image folders (`assets/covers/`), generated `dist/`, or `.git/`.
3. **Single Source of Truth / 单一真源**：Edit `config.js` / `src/*` only, then run your sync/build step so online bundles, offline mirrors, SRI hashes, and CSP script hashes stay aligned.
4. **No Unhashed Stale Caches / 杜绝无哈希缓存盲区**：Any entrypoint or ESM file loaded without a `?v=<hash>` query string (such as `/config.js`, `/src/*`, `/offline*.txt`) must use `Cache-Control: public, max-age=0, must-revalidate`.
5. **Approval Before Push / 汇报体积变化再推送**：Run the audit script locally, report changed files and byte deltas (`before -> after`), and wait for approval before pushing.

---

## Usage / 使用方法

Run from your static workspace repository root before committing or publishing:

```bash
python3 .agents/skills/release-audit/scripts/release_audit.py \
  --root . \
  --dist dist
```

Optional flags:
- `--dist .` — when your static site lives at the repository root instead of `dist/`.
- `--max-growth 0.15` — fail if any tracked HTML/JS bundle grows by more than 15% vs. `git HEAD`.
- `--allow-growth` — allow intentional large feature additions while still printing exact byte deltas.
- `--max-asset-mb 2.0` — advisory threshold for flagging oversized PNG/JPG assets.
