---
name: data-sync
description: >-
  Use this skill whenever uploading, incrementally merging, transcoding, auditing,
  or deploying updated datasets (/data/*.json, /assets/*) for a static multi-agent
  workspace. Enforces safe incremental merging for multi-platform databases
  (merge_dataset.py), overwrite protection, UTF-8/GB18030 transcoding, versioned
  cache-busting hashes (?v=), pre-publish schema/shrink/duplicate audits, and
  explicit user approval before git commit/push.
---

# `data-sync` — Static Workspace Data Update & Deploy Skill
# `data-sync` — 纯静态工作台数据上传、增量合并与安全发布 Skill

A reusable, extensible runbook for keeping static workspace datasets fresh without
accidental overwrites, encoding bugs, duplicate rows, or stale CDN caches.

一套可复用、可扩展的数据同步与发布 SOP，专门负责把单平台或多平台新数据安全、增量、零乱码地合并到纯静态工作台并发布上线。

---

## Core Safeguards / 核心守则（不可跳过）

1. **Approval Gate / 先确认再推送**：Always complete merging, edits, and audits **locally first**. Show a concise summary (`git status -s`, per-platform row counts, `?v=` hash, audit output) and **wait for explicit user approval** before `git commit` or `git push`.
2. **Incremental Merge First / 严禁全量覆盖多平台库**：When updating an existing multi-platform dataset (such as adding only Instagram or YouTube records to `/data/content.json`), **ALWAYS** use `scripts/merge_dataset.py` (starting with `--dry-run`). Never overwrite an existing multi-platform JSON using `ingest_utf8_json.py`.
3. **Unique Page ID Deduplication / 按唯一页面标识去重**：Deduplicate strictly by platform + canonical video/post ID (IG shortcode, YT 11-char ID, canonical URL). Same content published on a **different date/page** is **added** as a new record; same page ID is merged in-place while preserving existing `img`, `t`, `d` and all untouched platforms.
4. **Zero Garbled Text & Atomic Writes / 强制 UTF-8 转码与原子写入**：Both `merge_dataset.py` and `ingest_utf8_json.py` auto-detect `utf-8-sig`, `utf-8`, and `gb18030` (Excel CJK default) and use **atomic writes** (`tempfile + os.replace`).
5. **Public vs. Private Isolation / 公私库防泄露边界**：Before pushing to any **Public** repository, always pass `--blocklist` to `scripts/pre_publish_audit.py`.

---

## Standard Pipeline / 标准更新流程

### Step 1A (Primary): Safe Single-Platform Incremental Merge

Always preview with `--dry-run` first, then run without `--dry-run`:

```bash
# 1) Preview changes safely (no file written)
python3 .agents/skills/data-sync/scripts/merge_dataset.py \
  --base data/content.json \
  --input <path/to/incoming_ig.csv> \
  --platform ig \
  --dry-run

# 2) Execute atomic merge (auto-backups original to system temp dir)
python3 .agents/skills/data-sync/scripts/merge_dataset.py \
  --base data/content.json \
  --input <path/to/incoming_ig.csv> \
  --platform ig
```

- Automatically transcodes `utf-8-sig` -> `utf-8` -> `gb18030`.
- Normalizes Instagram username URLs (`https://www.instagram.com/<user>/reel/<ID>/` -> `https://www.instagram.com/reel/<ID>/`) and deduplicates strictly by unique page ID.
- Preserves all untouched platforms and prints the new `?v=<hash>`.

### Step 1B (Standalone Conversion Only): `ingest_utf8_json.py`

Use `ingest_utf8_json.py` **only** when creating a brand-new standalone dataset file. It **refuses** to overwrite existing non-empty files unless `--force-replace` is explicitly passed:

```bash
python3 .agents/skills/data-sync/scripts/ingest_utf8_json.py \
  --input <path/to/new_dataset.csv> \
  --output data/<new_dataset>.json
```

### Step 2: Refresh Cache-Busting Hash & Assets / 更新版本哈希与静态资源

1. Update the `?v=<hash>` query string for the modified dataset in `app.js` (`dataPaths`) using the hash printed in Step 1.
2. Place any new cover/tutorial images under `assets/` (never inline base64 into `index.html`) and render them with `loading="lazy"`.
3. Keep `_headers` intact (`/*.html` must-revalidate, `/data/*` `charset=utf-8`, `/assets/*` immutable). See [references/cloudflare-pages.md](./references/cloudflare-pages.md).

### Step 3: Run Pre-Publish Safety Audit / 发布前强制安全门禁

```bash
python3 .agents/skills/data-sync/scripts/pre_publish_audit.py \
  --root . \
  --check-json \
  --dataset data/content.json \
  --blocklist "<optional-comma-separated-private-terms>"
```

Mandatory checks enforced by `pre_publish_audit.py`:
- Valid UTF-8 with zero `U+FFFD` replacement characters and valid JSON syntax.
- Dataset schema integrity (`p/t/d/u/k`) and zero duplicate unique page IDs (including IG shortcodes).
- **Shrink / Wipe Guard vs. `git HEAD`**: automatically **FAILS** if total rows or ANY single platform count drops compared to `HEAD` (unless `--allow-shrink` is explicitly passed).
- Zero leaked local home paths or forbidden private terms.

### Step 4: Present Diff & Wait for Approval / 汇报摘要并等待批准

Report changed files, per-platform row counts (`before -> after`), new `?v=` hashes, and audit status to the user. **Stop and wait for explicit approval.**

### Step 5: Commit & Push / 批准后提交并推送

```bash
git add -A
git commit -m "data: sync <platform> (+N added, M updated)"
git push origin main
```

---

## Extending with New Update Methods / 后续扩展新的更新方式

- `scripts/merge_dataset.py` — Active: Safe single-platform incremental merger with URL normalization, unique page ID deduplication, auto-backup & atomic write（已启用：多平台安全增量合并器）
- `scripts/ingest_utf8_json.py` — Active: Standalone CSV/TSV/JSON UTF-8 converter with overwrite lock & atomic write（已启用：带防覆盖安全锁的独立转码器）
- `scripts/pre_publish_audit.py` — Active: UTF-8, JSON schema, duplicate key, `git HEAD` row-drop guard & leak audit（已启用：发布前全套数据安全门禁）
- *(Planned slot / 预留槽位)* `scripts/ingest_xlsx.py` — Direct `.xlsx` workbook sheet importer（直接读取 Excel 多工作表）
- *(Planned slot / 预留槽位)* `scripts/sync_remote.py` — Scheduled API / official export snapshot sync（定时同步外部源并调用 `merge_dataset.py`）
