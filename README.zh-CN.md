# Brand Studio Blueprint

**A complete static workspace built with multiple AI agents.**  
**一套完全基于纯静态架构的多 AI Agent 品牌工作台设计蓝图、核心逻辑与全套流程图。**

[English](./README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![纯静态优先](https://img.shields.io/badge/架构模式-纯静态优先-2563eb.svg)](#1-系统全景图纯静态多-agent-工作台)
[![零后端零登录](https://img.shields.io/badge/基础设施-零数据库%20%2F%20零登录-16a34a.svg)](#5-低风险独立托管与数据持续更新流水线)
[![配套 NLU 引擎](https://img.shields.io/badge/配套开源引擎-ember--nlu--kit-f59e0b.svg)](https://github.com/jianuowang01-cmd/ember-nlu-kit)
[![交互式蓝图](https://img.shields.io/badge/在线浏览-交互式架构蓝图-7c3aed.svg)](https://jianuowang01-cmd.github.io/brand-studio-blueprint/docs/)

> **起因**：日常工作文档和零散资料实在太多了，每次来回翻找非常耗时，所以搭建了这个纯静态的多 Agent 工作台，把检索、整理和出简报都收拢到了一个地方。
>
> **配套可运行 NLU 引擎**：如果你想直接复用本架构底层的五层轻量 NLU 引擎源码与在线试验台，请查看 [**`ember-nlu-kit`**](https://github.com/jianuowang01-cmd/ember-nlu-kit)。  
> **在线交互式蓝图**：打开 [**交互式架构蓝图浏览页**](https://jianuowang01-cmd.github.io/brand-studio-blueprint/docs/)（零外部依赖，支持中英文一键切换）。
>
> **`v1.1` 更新概要**：新增 [AI 协同反膨胀治理专题](./docs/anti-bloat-governance.md) 与通用发版体检 Skill [`.agents/skills/release-audit`](./.agents/skills/release-audit/SKILL.md)；修正无哈希 ESM/配置缓存头（`/config.js`、`/src/*`）；状态机推荐零依赖原生实现（不再强依赖 XState）；完善 Tier 2 浏览器 AI 安全规范（默认 `opt-in` + 按次 `clone()/destroy()` 隔离）；补充重型槽位懒加载与 Lite/Full 双档离线导出。*（旧版 `v1.0` 已通过 Git Tag 永久留存。）*

---

## 核心设计理念

大多数团队做内部品牌工作台或运营知识库时，往往陷入两个极端：
- **重后端自建系统**：还没验证好日常工作流，就要先维护服务器、数据库、账号登录和权限系统，成本和风险都很高。
- **黑盒大模型套壳**：直接把问题丢给远程大模型，容易编造产品参数、价格和链接（幻觉），且强依赖付费 API 与网络环境。

**Brand Studio Blueprint** 探索并验证了第三条路——**用 100% 纯静态文件跑起一整套生产级多 Agent 协作工作台**：

1. **零后端、零登录、零幻觉**：所有事实性回答全部来自本地版本化静态 JSON 分片的确定性检索，并附带可点击的原文来源编号（`[1][2]`）。
2. **语言理解与事实执行彻底解耦**：轻量 NLU（[`ember-nlu-kit`](https://github.com/jianuowang01-cmd/ember-nlu-kit)）只负责把自然语言翻译为严格受控的 `Intent JSON`，各专职 Agent 负责精准查证与组合输出。
3. **单文件原型 → 高性能静态分片 + 全槽位一键导出**：首页 HTML 从 **约 14 MB 降到约 153 KB（-98.9%）**，并且从出发点就坚持**每个工作台槽位都支持纯前端一键导出交付物（SVG / PNG / 富文本 / JSON / PDF）**，整站也保留**点击时实时拼装的离线单文件 HTML 导出能力**。
4. **平滑演进路线**：今天零成本零风险跑在私有 Git + 静态托管上；未来随时可以通过一行配置接入边缘 AI（`POST /api/nlu`）、团队邮箱登录门禁或自动定时数据更新，前端业务无需重写。

---

## 1. 框架全景图：用多个 Agent 调用可插拔静态工作台

这套框架的核心建构思路是把 **「多 Agent 控制面」** 与 **「可插拔的静态工作台板块」** 解耦：
- **工作台内容完全可按需替换**：不管是品牌工具、知识库还是统计面板，都是标准化的纯静态槽位，任何团队都能按自己的业务内容自由替换；
- **由多个专职 Agent 统一调用与编排这些工作台**：使用者既可以直接点导航栏手动操作，也可以在统一入口说一句话（自然语言、`@模块`、`/指令`），让多个专职 Agent 自动**检索知识库工作台、唤起工具工作台，或跨多个工作台组合出带原文引用的综合简报**。

```mermaid
flowchart TB
    USER["用户输入：自然语言 · @指定模块 · /快捷指令 · 或直接点击导航页签"]

    subgraph CONTROL["多 Agent 调度控制面（Shadow DOM 样式隔离）"]
        direction LR
        HUB["Agent 统一命令入口<br/>@模块 · /指令 · 场景快捷卡片"]
        NLU["Ember NLU 路由引擎<br/>(ember-nlu-kit)<br/>0ms 规则先行 -> 可选浏览器/边缘 AI"]
        FSM["零依赖原生状态机 (Native FSM)<br/>clarify · review · direct · empty"]
        AGENTS["专职 Agent 协作层<br/>产品 · 内容 · 竞品 · 创意 · 工具 · 统计"]
        HUB --> NLU --> FSM --> AGENTS
    end

    subgraph SHELL["通用静态壳体底座（~153 KB 首页 HTML + 版本化主程序 JS）"]
        direction LR
        INFRA["Hash 路由 (#tab) · 零闪烁功能开关<br/>动效开关（参考 React Bits 交互风） · 专注模式 · 按需离线打包"]
    end

    subgraph WORKBENCHES["可插拔静态工作台槽位（按业务自由替换 · 每个槽位均支持本地一键导出）"]
        direction LR
        W1["槽位 A · 交互式轻工具工作台<br/>• Brand Canvas（色卡/Logo/字体/名片）<br/>• Social Icons（矩阵/对比度）<br/>• Email Signature（双模板）<br/>↳ 一键导出：SVG · PNG · 富文本 · 色值"]
        W2["槽位 B · 按需分片知识库工作台<br/>• Products（MiniSearch + CSV 叠加）<br/>• Content（封面懒加载 + 页内追加）<br/>• Radar（品牌归一化快照）<br/>↳ 一键导出：JSON 快照 · 带引用简报"]
        W3["槽位 C · 输出与本地统计工作台<br/>• 零闪烁开关的 Notes & 报告卡<br/>• Usage 本地用量与时间轴回放<br/>↳ 一键导出：纯前端 PDF · Markdown 复制"]
    end

    subgraph STORAGE["静态分片存储 & 本地一键导出交付物"]
        direction LR
        D1["/data/*.json?v=hash<br/>（首次查询才按需拉取）"]
        D2["/assets/* (loading=lazy)<br/>（不可变 CDN 长期缓存）"]
        D3["纯前端一键导出产物<br/>各槽位：SVG / PNG / JSON / PDF<br/>整站级：按需拼装离线单文件 HTML"]
    end

    USER --> HUB
    USER -.->|直接手动切换| SHELL
    SHELL --- WORKBENCHES
    AGENTS ==>|唤起/直达工具| W1
    AGENTS ==>|并行确定性查库| W2
    AGENTS ==>|汇总简报/导出/统计| W3
    W2 -.->|按需缓存| D1 & D2
    W1 -.->|按需加载图文指南| D2
    W1 & W2 & W3 ==>|槽位一键导出| D3
    SHELL ==>|整站一键离线 HTML| D3
    WORKBENCHES -.->|logAction()| W3
```

### 可插拔工作台槽位、多 Agent 调用与一键导出能力

| 框架槽位 | 多 Agent 如何调用 | 纯前端一键导出能力 | 本蓝图参考案例（可按行业替换） |
|---|---|---|---|
| **槽位 A · 交互式轻工具工作台** | 工具/模板类 Agent 识别需求后，直接唤起对应工具页签或返回可直接复制的模板与步骤 | **矢量 SVG**（名片/标识）、**PNG**（社媒头像）、**HEX/RGB/CMYK/Pantone** 色值、**富文本 HTML** 邮件签名 | Brand Canvas、Social Icons、Email Signature *（可替换为配置生成器、SOP 模板、入职清单）* |
| **槽位 B · 按需分片知识库工作台** | 产品/内容/竞品类 Agent 并行对按需加载的 `/data/*.json` 做确定性检索，汇总带 `[1][2]` 引用与缺口提示的报告 | **便携 JSON 快照**（`Export data` 导出/流转）、**带原文引用的结构化简报** | Products、Content Archive、Competitor Radar *（可替换为文档库、FAQ、报价/供应商台账）* |
| **槽位 C · 输出与本地统计工作台** | 创意类 Agent 将跨工作台资料整合成简报；统计类 Agent 按需读取本地 `localStorage` 台账 | **纯前端 PDF 文档**（`downloadPDF`）、**一键复制简报**，以及**整站一键离线单文件 HTML** | Notes/PDF、Usage 本地用量分析 *（可替换为项目评审包、本地操作审计日志）* |

完整可插拔框架拆解：[`docs/workspace-modules.md`](./docs/workspace-modules.md)

---

## 2. 多 Agent 编排与状态机闭环

工作台不是把问题塞进一个黑盒提示词，而是让每一次查询都经过可预测的 **状态机闭环**，对歧义和信息缺口给出明确反馈。

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Parsing : 用户输入（@模块 / /brief / 自然语言）
    Parsing --> Clarify : 检测到模糊简称（如 500 / ５００）
    Clarify --> Parsing : 点击候选按钮（NFKC 安全替换后重查）

    Parsing --> Dispatching : 经过 Schema 防火墙校验的 Intent JSON
    Dispatching --> ParallelFetch : 按需并发加载所需 /data/*.json（带竞态防抖）

    ParallelFetch --> ReviewCard : 多模块汇总 / 拍摄简报 / 带时间或排除过滤报告
    ParallelFetch --> DirectView : 单模块精准直达结果清单
    ParallelFetch --> EmptyGuide : 无命中时透明列出缺失维度与放宽建议

    ReviewCard --> Idle : 一键复制简报 / 导出 PDF / 写入笔记（可选）
    ReviewCard --> Parsing : 多轮追问（“帮我总结一下”）或点击五联深挖按钮
    DirectView --> Parsing : 修改范围（Edit scope）或补充过滤条件
    EmptyGuide --> Parsing : 调整时间范围 / 渠道 / 排除条件后重试
```

### 核心编排逻辑
- **确定性优先守卫**：明确的型号、品牌、渠道、日期和排除条件在本地 `0ms` 锁定，绝不被模糊语义模型覆盖或扩大范围。
- **真实证据 + 缺口透明**：综合报告按 Agent 分组呈现真实条目，附带经 `safeUrl()` 校验的可点击原文链接 `[1][2]`；若某一维度没查到，明确提示缺口（例如“找到产品参数，但近 30 天无对应渠道视频”），绝不胡编。
- **不可变底表 + 会话级临时叠加**：原始 JSON 数据快照保持不可变，用户可在当前标签页临时导入 CSV 叠加测试，刷新即恢复纯净状态。

深入阅读：[`docs/multi-agent-orchestration.md`](./docs/multi-agent-orchestration.md)

---

## 3. 前端工程与性能演进（`14.03 MB → 153 KB`）

很多内部工作台早期都是为了方便分享而做成的单文件 HTML，但一旦塞进几百条数据与内嵌封面图，首屏体积就会膨胀到 **14 MB**。下面是不引入后端、让首页体积直降 **98.9%** 的完整重构架构：

```mermaid
flowchart LR
    subgraph BEFORE["优化前：单体单文件 HTML"]
        B1["index.html（14.03 MB）<br/>• 内联全量 JSON 数据（~13.7 MB）<br/>• 数百张 Base64 封面内联（~12.4 MB）<br/>• 全量主程序逻辑（~1.5 MB）<br/>• 页面启动即预加载 AI 模型抢带宽"]
    end

    subgraph AFTER["优化后：静态分片按需架构"]
        direction TB
        A1["1. 极简首屏壳体<br/>index.html（~153 KB）+ app.js（~628 KB）<br/>首屏秒开、交互瞬间就绪"]
        A2["2. 竞态安全的按需 JSON 加载器<br/>getTable(name) + viewRequestSeq<br/>仅在查询对应模块时拉取并缓存"]
        A3["3. 图片外部化与原生懒加载<br/>/assets/covers/* + loading='lazy'<br/>配合 CDN 永久不可变缓存"]
        A4["4. AI 与离线导出全部按需化<br/>• 浏览器语义模型仅对开放口语按需加载<br/>• 离线 HTML 仅在点击下载时动态组装"]
    end

    BEFORE ==>|"纯静态分片重构<br/>（首页体积 -98.9%）"| AFTER
```

### 关键工程细节
- **防竞态序列号（`viewRequestSeq`）**：快速连续切换模块时，递增请求序号并自动丢弃已过期的旧异步回调，杜绝画面错乱闪回。
- **失败自驱逐缓存**：只缓存成功的同域 JSON 响应；一旦偶发断网失败，立即从缓存 `Map` 中移除 Promise，确保用户点击重试立刻恢复。
- **Shadow DOM 样式隔离**：把多 Agent 对话工作台挂载在独立 Shadow Root 内，与主壳体的视觉规范、色卡和布局样式彻底互不干扰。
- **零闪烁功能开关**：像 Notes 这类可阶段性启停的模块，同时在首屏 HTML `[hidden]` 样式层和运行时 `config.js` 层受控，关闭时首屏零闪现，日后一行配置即可恢复。

深入阅读：[`docs/performance-and-offline.md`](./docs/performance-and-offline.md)

---

## 4. 离线 HTML 按需打包流程

既保留“一键发一个单文件 HTML 给同事离线打开”的便利，又绝不让日常在线访问背着 14 MB 包袱：

```mermaid
sequenceDiagram
    actor User as 使用者
    participant App as 在线静态工作台 (153 KB)
    participant CDN as 静态托管 / CDN
    participant Browser as 浏览器端组装引擎

    Note over User,CDN: 日常在线使用：永远不下载离线壳模板
    User->>App: 打开工作台网址
    App->>CDN: 加载极简 index.html + app.js（首屏秒开）

    Note over User,Browser: 仅在用户主动点击「下载离线版」时触发
    User->>App: 点击“下载离线 HTML”
    App->>CDN: 并发拉取 offline-shell 壳模板 + 最新 /data/*.json
    CDN-->>App: 返回壳模板与最新数据分片
    App->>Browser: 将 "<" 转义为 "\u003c" 防注入并拼装成单文件 Blob
    Browser-->>User: 浏览器触发下载（standalone-workspace.html）
```

---

## 5. 低风险独立托管与数据持续更新流水线

面向希望 **零运维、低风险、数据私有、又想持续更新内容库** 的团队，推荐「私有 Git 仓库 + 边缘静态托管」架构：

```mermaid
flowchart LR
    subgraph SOURCE["私有单一事实源（Private Git）"]
        GIT["Private Git 仓库<br/>• 纯静态壳体与 Agent 逻辑<br/>• /data/*.json 结构化数据<br/>• _headers 分层缓存头"]
        UPD["数据更新入口<br/>人工/AI 助手提交更新<br/>或定时脚本同步 JSON"]
        UPD -->|git push| GIT
    end

    subgraph HOST["边缘静态托管（Cloudflare Pages）"]
        BUILD["推送后 30 秒自动上线<br/>零构建环境依赖"]
        ACCESS["可选零信任门禁<br/>Cloudflare Access（邮箱验证码）"]
        EDGE["可选 Tier 1 边缘 NLU<br/>Pages Function + Workers AI"]
    end

    subgraph CLIENT["终端用户浏览器"]
        WEB["全球加速独立站点<br/>桌面端 / 移动端秒开"]
        OFFLINE["可选离线单文件副本<br/>彻底断网也可查阅"]
    end

    GIT --> BUILD --> ACCESS --> WEB
    WEB -.->|改一行配置即升级| EDGE
    WEB -.->|按需点击| OFFLINE
```

深入阅读：[`docs/deployment-and-evolution.md`](./docs/deployment-and-evolution.md)

---

## 6. 配套双 Agent Skill（`data-sync` + `release-audit`）

本仓库内置**两套互补、中英双语的可复用 Agent Skill**（兼容 Antigravity 等支持 Skill 的 AI 助手），覆盖数据更新与代码防膨胀全链路：

### A. `.agents/skills/data-sync` — 数据增量同步与安全发布（[`SKILL.md`](./.agents/skills/data-sync/SKILL.md)）
- **单平台安全增量合并（`scripts/merge_dataset.py`）**：自动识别 `UTF-8-SIG / UTF-8 / GB18030`，规范化各平台链接（兼容 Instagram `/<用户名>/reel/<ID>/` 路径），严格按唯一页面 ID 去重，100% 保留其余平台历史数据与封面，带 `--dry-run` 预演、自动备份与原子写入。
- **防覆盖独立转码器（`scripts/ingest_utf8_json.py`）**：默认拒绝覆盖已存在的非空 JSON（除非显式传 `--force-replace`），采用原子写入并打印 `?v=<hash>`。
- **发布前强制安全门禁（`scripts/pre_publish_audit.py`）**：检查全部文本 UTF-8 完整性、校验多平台 Schema、拦截重复唯一页面 ID 与相对 `git HEAD` 的数据骤降，并拦截本机路径或自定义敏感词。

### B. `.agents/skills/release-audit` — 反膨胀与发版前体检（[`SKILL.md`](./.agents/skills/release-audit/SKILL.md)）
- **体积与 CSS 叠层棘轮门禁（`scripts/release_audit.py`）**：对比 `git HEAD` 拦截单包异常膨胀，并限制 `index.html` 中 `<style>` 数量只减不增。
- **资产与缓存盲区扫描**：自动检测重复大体积 Base64、`_headers` 漏配 `/config.js` / `/src/*`、超大图片与重复封面。
- **AI 低 Token 工程治理**：详见 [`docs/anti-bloat-governance.md`](./docs/anti-bloat-governance.md)（10–15 个粗粒度模块 + 定位地图、`src/` 与 `dist/` 分离、用 Git Tag 留底而非在源码里囤旧代码）。

---

## 仓库目录结构

```text
brand-studio-blueprint/
├── README.md                          # 英文完整架构蓝图与 5 张原生 Mermaid 流程图
├── README.zh-CN.md                    # 中文完整架构蓝图（当前文件）
├── LICENSE                            # MIT 开源协议
├── .agents/
│   └── skills/
│       ├── data-sync/                 # 可复用双语数据更新 Skill（增量合并、防覆盖、安全门禁）
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   ├── merge_dataset.py
│       │   │   ├── ingest_utf8_json.py
│       │   │   └── pre_publish_audit.py
│       │   └── references/
│       │       └── cloudflare-pages.md
│       └── release-audit/             # 可复用双语发版体检 Skill（防膨胀门禁、CSS 棘轮、缓存校验）
│           ├── SKILL.md
│           └── scripts/
│               └── release_audit.py
└── docs/
    ├── index.html                     # 交互式双语架构蓝图浏览页（已适配 GitHub Pages）
    ├── workspace-modules.md           # 专题：可插拔工作台、多 Agent 调用与槽位一键导出
    ├── multi-agent-orchestration.md   # 专题：多 Agent 协作、原生状态机、引用与缺口机制
    ├── performance-and-offline.md     # 专题：14 MB → 153 KB 分片重构、缓存矩阵与双档离线打包
    ├── anti-bloat-governance.md       # 专题：AI 协同反膨胀、低 Token 粗粒度模块化与 Git 留底
    └── deployment-and-evolution.md    # 专题：私有仓库托管、零风险数据更新与企业工作台演进
```

## 开源组件与参考致谢

本蓝图中的静态分片性能重构（`14.03 MB → 153 KB`）、防竞态按需数据缓存、Shadow DOM 样式隔离、确定性优先守卫与按需离线 HTML 打包器，均是在解决真实办公场景与首屏性能瓶颈的过程中逐步设计并优化落地。

架构中实际使用或思路参考的 GitHub 开源项目：

- **架构中使用的核心开源组件**
  - [lucaong/minisearch](https://github.com/lucaong/minisearch)（MIT）—— 用于前端本地 JSON 目录的轻量模糊/前缀全文检索引擎。
  - [statelyai/xstate](https://github.com/statelyai/xstate)（MIT）—— 状态机建模思路参考（纯静态生产版可直接用 6 行零依赖原生状态转移表替代）。
  - [huggingface/transformers.js](https://github.com/huggingface/transformers.js)（Apache-2.0）—— 通过 `ember-nlu-kit` 按需接入的浏览器端语义推理运行时。
- **架构与交互动效参考**
  - [DavidHDev/react-bits](https://github.com/DavidHDev/react-bits)（MIT）—— 参考了工作台中的交互动效、卡片微交互与视觉反馈思路。
  - [TiddlyWiki/TiddlyWiki5](https://github.com/TiddlyWiki/TiddlyWiki5)（BSD-3-Clause）—— 零后端单文件离线便携工作台的经典开源先驱。
  - [aurelio-labs/semantic-router](https://github.com/aurelio-labs/semantic-router)（MIT）—— 参考了基于向量余弦相似度做确定性意图路由的设计思路。

## 关联仓库

- [**`ember-nlu-kit`**](https://github.com/jianuowang01-cmd/ember-nlu-kit) — 从本工作台架构中抽离的可运行五层轻量 NLU 引擎（含在线交互试验台、交互式 NLU 架构图与 14 项自动化回归测试）。

## 开源协议

[MIT](./LICENSE)
