# 🚀 Vercel 部署指南

这个指南将教你如何一键将套利机器人部署到 Vercel，并在线运行。

---

## 📋 前置要求

1. **GitHub 账户** - 需要将代码推送到 GitHub
2. **Vercel 账户** - 免费注册 https://vercel.com
3. **API 密钥** - Lighter 和 Hyperliquid 的 API 密钥

---

## ✅ 步骤 1: 准备代码

代码已经为 Vercel 部署做好了准备。以下文件已配置：

```
✅ vercel.json         - Vercel 配置文件
✅ api/index.py        - Serverless 函数
✅ index.html          - 前端仪表板
✅ requirements.txt    - Python 依赖
```

---

## 📤 步骤 2: 推送到 GitHub

在你的项目目录运行：

```bash
# 初始化 Git（如果还没有）
git init

# 添加所有文件
git add .

# 提交
git commit -m "Add Vercel deployment configuration"

# 推送到 GitHub
git push origin main
```

**或者** 直接在 GitHub 上创建仓库，然后推送代码。

---

## 🔗 步骤 3: 连接 Vercel

### 方法 A: 使用 Vercel 按钮（最简单）

1. 访问你的 GitHub 仓库
2. 点击 "Add file" → "Create new file"
3. 创建文件：`.github/workflows/deploy.yml`
4. 或者直接访问：https://vercel.com/new
5. 选择 "Import Git Repository"
6. 选择你的 `PolyBIG-Polymarket-Monitor` 仓库

### 方法 B: 使用 Vercel CLI

```bash
# 安装 Vercel CLI
npm i -g vercel

# 登录
vercel login

# 部署
vercel
```

---

## 🔐 步骤 4: 配置环境变量

在 Vercel 仪表板中：

1. 进入项目 → Settings → Environment Variables
2. 添加以下环境变量：

| 变量名 | 示例值 | 说明 |
|--------|--------|------|
| `LIGHTER_API_KEY` | `your_lighter_api_key` | Lighter API 密钥 |
| `HYPERLIQUID_API_KEY` | `your_hyperliquid_api_key` | Hyperliquid API 密钥 |
| `HYPERLIQUID_PRIVATE_KEY` | `0x...` | Hyperliquid 私钥 |

3. 点击 "Save"

---

## 🌐 步骤 5: 访问部署的应用

部署完成后，你会获得一个 URL，例如：

```
https://your-project-name.vercel.app
```

### 访问的端点：

- **主页**: `https://your-project-name.vercel.app` - 仪表板
- **API**: `https://your-project-name.vercel.app/api` - API 首页
- **价格**: `https://your-project-name.vercel.app/api/prices` - 获取价格
- **机会**: `https://your-project-name.vercel.app/api/opportunities` - 获取套利机会
- **状态**: `https://your-project-name.vercel.app/api/status` - 获取状态
- **性能**: `https://your-project-name.vercel.app/api/performance` - 获取性能指标

---

## 📊 使用仪表板

打开主页后，你会看到：

1. **🤖 机器人状态** - 实时运行状态和统计
2. **💰 今日收益** - 利润和成功率
3. **💱 当前价格** - 两个交易所的价格
4. **🎯 套利机会** - 实时检测到的套利机会

数据每 10 秒自动刷新一次。

---

## 🔄 自动部署

当你推送代码到 GitHub 时，Vercel 会自动重新部署：

```bash
# 修改代码后
git add .
git commit -m "Update bot logic"
git push origin main

# Vercel 会自动部署新版本
```

---

## 📈 性能优化建议

Vercel 免费层限制：
- 每月 1,000,000 个函数调用
- 每个函数最长执行时间 10 秒
- 每个函数最多 512MB 内存

对于生产环保用，建议：

1. **付费升级** - Vercel Pro ($20/月)
   - 更高的调用限制
   - 更长的执行时间（60 秒）
   - 更多内存

2. **使用 Cron Job** - 定期运行套利检测
   ```json
   // vercel.json 中添加
   "crons": [{
     "path": "/api/check-opportunities",
     "schedule": "0 */6 * * *"
   }]
   ```

3. **分离计算** - 在 VPS 上运行核心逻辑，通过 API 调用 Vercel

---

## 🐛 故障排除

### 问题 1: "无法连接到 API"

**原因**: 可能是环境变量未正确设置

**解决**:
1. 检查 Vercel Settings → Environment Variables
2. 确保 `LIGHTER_API_KEY` 和 `HYPERLIQUID_API_KEY` 已添加
3. 重新部署: Settings → Deployments → 选择最新部署 → Redeploy

### 问题 2: "404 Not Found"

**原因**: API 路由配置有问题

**解决**:
1. 检查 `api/index.py` 文件是否存在
2. 检查 `vercel.json` 配置是否正确
3. 查看 Vercel 日志: Settings → Functions → Logs

### 问题 3: 性能缓慢

**原因**: 免费层 Vercel 冷启动较慢

**解决**:
1. 升级到 Vercel Pro
2. 使用国内 CDN 加速
3. 优化代码体积

---

## 🚀 进阶：本地测试

在部署前，可以本地测试：

```bash
# 安装 Vercel CLI
npm i -g vercel

# 本地启动
vercel dev

# 访问 http://localhost:3000
```

---

## 📝 常用命令

```bash
# 查看部署状态
vercel status

# 查看日志
vercel logs [url]

# 删除部署
vercel remove [url]

# 查看环境变量
vercel env ls

# 设置环境变量
vercel env add LIGHTER_API_KEY
```

---

## 💡 下一步

1. ✅ 部署到 Vercel
2. ✅ 配置 API 密钥
3. ✅ 访问仪表板
4. 🔄 定时检测套利机会（使用 Cron）
5. 📱 创建移动端告警通知
6. 🎯 优化套利策略

---

## 🔗 有用的链接

- **Vercel 文档**: https://vercel.com/docs
- **Python on Vercel**: https://vercel.com/docs/functions/serverless-functions/python
- **环境变量**: https://vercel.com/docs/concepts/projects/environment-variables
- **Cron Jobs**: https://vercel.com/docs/concepts/projects/cron-jobs

---

## ❓ 需要帮助？

如果遇到问题，可以：

1. 查看 Vercel 日志：Settings → Functions → Logs
2. 检查 GitHub Actions 日志
3. 在 GitHub Issues 中提问
4. 联系 Vercel 支持

---

**祝你部署顺利！🎉**
