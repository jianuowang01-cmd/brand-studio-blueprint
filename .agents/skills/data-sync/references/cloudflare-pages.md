# Cloudflare Pages & Static Hosting Reference
# Cloudflare Pages 与静态托管配置参考

## 1. Zero-Build Static Deployment / 零构建自动上线

Cloudflare Pages natively supports **Private GitHub repositories** on the free tier with automatic deploys (~30s after `git push`).  
Cloudflare Pages 免费版原生支持绑定 **Private 私有 GitHub 仓库**，每次 `git push` 后约 30 秒自动发布上线：

1. Open Cloudflare Dashboard -> **Workers & Pages** -> **Create** -> **Pages** -> **Connect to Git**.
2. Select your static workspace repository (Private or Public). / 选择你的私有或公开仓库。
3. Build settings / 构建配置：
   - **Framework preset**: `None`
   - **Build command**: *(leave empty / 留空)*
   - **Build output directory**: `.`
4. Click **Save and Deploy** / 点击保存并部署。

## 2. Recommended `_headers` File / 推荐缓存与 UTF-8 响应头配置

```text
/
  Cache-Control: public, max-age=0, must-revalidate
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin

/*.html
  Cache-Control: public, max-age=0, must-revalidate
  X-Content-Type-Options: nosniff

/data/*
  Content-Type: application/json; charset=utf-8
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/assets/*
  Cache-Control: public, max-age=31536000, immutable
```

## 3. Optional Team Login Gate / 可选团队邮箱登录门禁（零代码改动）

To restrict a deployed site to internal team emails without building backend auth:  
无需写一行后端登录代码即可限制仅内部邮箱访问：
- Enable **Cloudflare Zero Trust -> Access -> Applications -> Self-hosted**.
- Bind your `*.pages.dev` or custom domain and allow only approved emails/domains via one-time email PIN (free up to 50 users / 50 人内免费).
