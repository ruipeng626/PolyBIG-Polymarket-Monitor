# ⚡ Vercel 快速部署 (3 分钟)

## 🎯 最快的部署方式

### 第 1 步: GitHub 上传代码 (1 分钟)

```bash
git add .
git commit -m "Ready for Vercel"
git push origin main
```

### 第 2 步: 访问 Vercel (1 分钟)

访问: https://vercel.com/new

1. 点击 "Import Git Repository"
2. 选择 `PolyBIG-Polymarket-Monitor` 仓库
3. 点击 "Import"

### 第 3 步: 配置密钥 (1 分钟)

在 Vercel 的 "Configure Project" 页面，添加环境变量：

```
LIGHTER_API_KEY = 你的密钥
HYPERLIQUID_API_KEY = 你的密钥  
HYPERLIQUID_PRIVATE_KEY = 你的私钥
```

点击 "Deploy" ✅

---

## ✨ 完成！

部署完成后，你会获得一个 URL:

```
https://your-app.vercel.app
```

打开这个 URL 就能看到实时仪表板！

---

## 📊 在线访问

- **仪表板**: https://your-app.vercel.app
- **API**: https://your-app.vercel.app/api
- **价格**: https://your-app.vercel.app/api/prices
- **机会**: https://your-app.vercel.app/api/opportunities

---

## 🔄 自动更新

每次推送代码到 GitHub，Vercel 会自动重新部署 ✨

```bash
git push origin main  # Vercel 自动部署！
```

---

更多详情见: [VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md)
