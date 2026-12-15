# Low-Risk Deployment, Data Refresh & Enterprise Evolution
# 低风险部署、数据持续更新与企业工作台演进路线

[← Back to README (EN)](../README.md) | [← 返回中文蓝图](../README.zh-CN.md)

---

## 1. Why Private Git + Static Pages Beats a Custom Backend Early On

| Dimension / 维度 | Traditional Backend + DB | Private Git + Static Pages (This Blueprint) |
|---|---|---|
| Operational Risk | Server downtime, DB migrations, auth CVEs | **Near-zero** (global CDN serves immutable files) |
| Data Privacy | Needs RBAC + DB firewall | Private Git repo + optional **Cloudflare Access** email OTP |
| Monthly Cost | Cloud VM + managed DB + LLM tokens | **$0** on free tiers (Cloudflare Pages + GitHub Private) |
| Audit & Rollback | Custom backup pipelines | Built-in **Git commit history** — 1-click rollback |
| Offline Support | Impossible without custom sync | Built-in **on-demand standalone HTML export** |

---

## 2. Three-Stage Evolution Roadmap / 三阶段平滑演进路线

```mermaid
flowchart LR
    S1["Stage 1 · Zero-Risk Static Launch<br/>• Private Git + Static Pages<br/>• Tier 3 0ms NLU + Optional Tier 2 Browser AI<br/>• Manual / AI-assisted JSON commits"]
    S2["Stage 2 · Automated Daily Data Refresh<br/>• Scheduled GitHub Action / Local Script<br/>• Validates schema & updates /data/*.json<br/>• Auto-deploys in ~30s via git push"]
    S3["Stage 3 · Enterprise Workbench Mode<br/>• Set apiEndpoint: '/api/nlu' in config.js<br/>• Enable Cloudflare Workers AI or Internal Gateway<br/>• Enable SSO / Cloudflare Access + Optional Notes"]

    S1 --> S2 --> S3
```

### Safe Data Refresh Principles / 低风险数据更新原则
1. **No Fragile Scraping in Production**: Keep data ingestion decoupled from the live site. Fetch/transform updates in an offline script or scheduled job, validate JSON structure before commit, and let Git + static deploy publish atomically.
2. **Versioned Asset Hashes**: When updating `/data/*.json`, bump the query hash (`?v=<sha>`) so browsers immediately pick up fresh records while keeping immutable image thumbnails cached.
3. **Zero Frontend Rewrites on AI Upgrade**: Because all NLU tiers share the exact same Intent JSON schema ([`ember-nlu-kit`](https://github.com/jianuowang01-cmd/ember-nlu-kit)), switching from pure local rules to Cloudflare Workers AI or an internal corporate LLM gateway requires changing **only one line** (`apiEndpoint`) in `config.js`.
