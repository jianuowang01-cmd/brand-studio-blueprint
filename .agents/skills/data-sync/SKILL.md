---
name: data-sync
description: >-
  Use this skill whenever uploading, transcoding, validating, or deploying updated
  datasets (/data/*.json, /assets/*) for a static multi-agent workspace. Handles
  automatic UTF-8/GB18030 transcoding (zero garbled text), versioned cache-busting
  hashes (?v=), pre-publish audits, and explicit user approval before git commit/push.
---

# `data-sync` — Static Workspace Data Update & Deploy Skill
# `data-sync` — 纯静态工作台数据上传、更新与安全发布 Skill

A reusable, extensible runbook for keeping static workspace datasets fresh without
encoding bugs, stale CDN caches, or unapproved pushes.

一套可复用、可扩展的数据同步与发布 SOP，专门负责把新数据安全、零乱码地更新到纯静态工作台并发布上线。

---

## Core Safeguards / 核心守则（不可跳过）

1. **Approval Gate / 先确认再推送**：Always complete transcoding, edits, and audits **locally first**. Show a concise summary (`git status -s`, row counts, `?v=` hash, audit output) and **wait for explicit user approval** before `git commit` or `git push`.
2. **Zero Garbled Text / 强制 UTF-8 转码**：Never copy raw Excel CSVs directly into JSON. Always run `scripts/ingest_utf8_json.py` (auto-detects `utf-8-sig`, `utf-8`, and `gb18030`).
3. **Public vs. Private Isolation / 公私库防泄露边界**：Before pushing to any **Public** repository, always pass `--blocklist` to `scripts/pre_publish_audit.py` so private brand data or local paths never leak.
4. **Preserve Host Settings / 不覆盖已有配置**：Never modify custom `<title>`, feature flags (e.g., `enableNotes`), or `_headers` unless explicitly requested.

---

## Standard Pipeline / 标准更新流程

### Step 1: Ingest & Transcode Incoming Data / 数据转码入库

Run the encoding-safe ingestor for any incoming `.csv`, `.tsv`, or `.json` file:

```bash
python3 .agents/skills/data-sync/scripts/ingest_utf8_json.py \
  --input <path/to/incoming.csv> \
  --output data/<dataset>.json
```

- Automatically probes `utf-8-sig` -> `utf-8` -> `gb18030` (fixes Windows/macOS Excel CJK garbled CSVs).
- Writes clean UTF-8 (no BOM, `ensure_ascii=False`) JSON.
- Prints the short SHA-256 hash (`?v=<hash>`) for Step 2.

**Optional browser-side guard** (for in-tab CSV drag-and-drop previews):

```js
async function readFileSafely(file) {
  const buf = await file.arrayBuffer();
  try {
    return new TextDecoder("utf-8", { fatal: true }).decode(buf);
  } catch {
    return new TextDecoder("gb18030").decode(buf);
  }
}
```

### Step 2: Refresh Cache-Busting Hash & Assets / 更新版本哈希与静态资源

1. Update the `?v=<hash>` query string for the modified dataset in `app.js` (e.g. `dataPaths`) so browsers immediately fetch the new snapshot instead of stale cache.
2. Place any new cover/tutorial images under `assets/` (never inline base64 into `index.html`) and render them with `loading="lazy"`.
3. Keep `_headers` intact (`/*.html` must-revalidate, `/data/*` `charset=utf-8`, `/assets/*` immutable). See [references/cloudflare-pages.md](./references/cloudflare-pages.md).

### Step 3: Run Pre-Publish Audit / 发布前自动体检

```bash
python3 .agents/skills/data-sync/scripts/pre_publish_audit.py \
  --root . \
  --check-json \
  --blocklist "<optional-comma-separated-private-terms>"
```

Confirm:
- Zero UTF-8 decoding errors and zero `U+FFFD` replacement characters.
- Every `.json` file parses cleanly.
- Zero leaked local paths or forbidden private terms (mandatory for public repos).
- Existing regression tests (if present) pass 100%.

### Step 4: Present Diff & Wait for Approval / 汇报摘要并等待批准

Report changed files, updated record counts, new `?v=` hashes, and audit status to the user. **Stop and wait for explicit approval.**

### Step 5: Commit & Push / 批准后提交并推送

```bash
git add -A
git commit -m "data: sync <dataset> (<summary>)"
git push origin main
```

Connected Cloudflare Pages / GitHub Pages sites rebuild and go live automatically (~30-60s).

---

## Extending with New Update Methods / 后续扩展新的更新方式

This `data-sync` folder is designed to grow as your workflow evolves. Drop new ingestion or sync methods directly into `scripts/` and register them here:

本 `data-sync` 目录预留了长期扩展位，后续有新的更新渠道直接往 `scripts/` 新增脚本并登记到下方即可：

- `scripts/ingest_utf8_json.py` — Active: Local CSV / TSV / JSON encoding-safe transcode & hash generator（已启用：本地表格/JSON 防乱码转码与哈希生成）
- `scripts/pre_publish_audit.py` — Active: Pre-publish encoding, JSON syntax, HTML size & leak audit（已启用：发布前编码、JSON、体积与防泄露体检）
- *(Planned slot / 预留槽位)* `scripts/ingest_xlsx.py` — Direct `.xlsx` workbook sheet importer（直接读取 Excel 多工作表）
- *(Planned slot / 预留槽位)* `scripts/sync_remote.py` — Scheduled API / RSS / webhook JSON snapshot sync（定时抓取外部源并自动校验更新）
