# Lighter-Hyperliquid 套利程序 - 快速开始

## 快速安装（5分钟）

### 1️⃣ 准备环境
```bash
# 进入项目目录
cd /workspaces/PolyBIG-Polymarket-Monitor

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 2️⃣ 安装依赖
```bash
pip install -r requirements.txt
```

### 3️⃣ 配置 API 密钥
```bash
# 创建 .env 文件
cp .env.example .env

# 编辑 .env，填入你的 API 密钥
# LIGHTER_API_KEY=your_key_here
# HYPERLIQUID_API_KEY=your_key_here
# HYPERLIQUID_PRIVATE_KEY=your_key_here
```

### 4️⃣ 配置交易参数（可选）
```bash
# 创建 config.json
cp config.json.example config.json

# 根据需要编辑配置文件
```

## 运行程序

### 方式一：快速启动（推荐）
```bash
bash run.sh
```

### 方式二：直接运行基础版本
```bash
python arbitrage_bot.py
```

### 方式三：运行完整集成版本
```bash
python integrated_bot.py
```

## 测试程序

### 运行单元测试
```bash
python test_arbitrage.py
```

### 运行使用示例
```bash
python examples.py
```

## 主要文件说明

| 文件 | 说明 |
|------|------|
| `arbitrage_bot.py` | 核心套利机器人 |
| `integrated_bot.py` | 完整集成版本（推荐） |
| `advanced_strategies.py` | 高级套利策略 |
| `config_manager.py` | 配置管理 |
| `database.py` | 数据库和性能监控 |
| `performance_analysis.py` | 性能分析工具 |
| `test_arbitrage.py` | 单元测试 |
| `examples.py` | 使用示例 |

## 文件结构

```
.
├── arbitrage_bot.py              # ⭐ 核心模块
├── integrated_bot.py             # ⭐ 推荐使用
├── advanced_strategies.py
├── config_manager.py
├── database.py
├── performance_analysis.py
├── test_arbitrage.py
├── examples.py
├── run.sh
├── requirements.txt
├── config.json                   # 配置文件（需创建）
├── config.json.example           # 配置模板
├── .env                          # 环境变量（需创建）
├── .env.example                  # 环境变量模板
├── trades.db                     # 交易历史（运行后自动创建）
├── README_ARBITRAGE.md           # 详细文档
└── QUICK_START.md               # 本文件
```

## 工作流程

```
启动机器人
    ↓
加载配置 (config.json)
    ↓
初始化交易所客户端
    ↓
进入监控循环
    ├─→ 获取 Lighter 价格
    ├─→ 获取 Hyperliquid 价格
    ├─→ 检测套利机会
    ├─→ [如果有机会]
    │   ├─→ 计算净利润
    │   ├─→ 风险检查
    │   ├─→ 执行交易
    │   └─→ 保存到数据库
    └─→ 等待 check_interval 秒后重复
```

## 配置示例

### 最小配置
```json
{
  "exchanges": [
    {"name": "lighter", "api_key": "your_key"},
    {"name": "hyperliquid", "api_key": "your_key"}
  ],
  "symbols": [
    {"symbol": "BTC", "min_profit_margin": "0.01"}
  ],
  "check_interval": 5,
  "enabled": true
}
```

### 完整配置
```json
{
  "exchanges": [...],
  "symbols": [
    {
      "symbol": "BTC",
      "min_profit_margin": "0.01",
      "trade_quantity": "0.1",
      "max_position": "10",
      "enabled": true
    }
  ],
  "check_interval": 5,
  "max_daily_loss": "1000",
  "slippage_tolerance": "0.001",
  "fee_rate": "0.001",
  "enabled": true
}
```

## 常见问题

### Q1: 如何获取 API 密钥？

**Lighter:**
1. 访问 https://lighter.ai
2. 登录账户
3. API 管理 → 创建新密钥

**Hyperliquid:**
1. 访问 https://hyperliquid.xyz
2. 登录账户
3. API 管理 → 创建新密钥

### Q2: 程序提示 "没有发现套利机会"

这是正常的。可能的原因：
- 两个交易所的价格差异 < 最小利润率
- 流动性不足
- 检查间隔太长

**解决方案：**
- 降低 `min_profit_margin`
- 增加检查频率（减少 `check_interval`）
- 监控更多交易对

### Q3: 交易执行失败

检查：
1. ✓ API 密钥是否正确
2. ✓ 账户余额是否足够
3. ✓ 网络连接是否正常
4. ✓ 下单数量是否超过最大头寸

### Q4: 如何查看交易历史？

```python
from database import TradeDatabase

db = TradeDatabase()

# 查看最近50笔交易
trades = db.get_trades(limit=50)

# 查看统计
stats = db.get_stats()
print(f"总利润: ${stats['total_profit']:.2f}")
print(f"胜率: {stats['win_rate'] * 100:.1f}%")

# 生成报告
from performance_analysis import generate_report
report = generate_report(trades)
print(report)
```

### Q5: 如何优化性能？

1. **增加检查频率**
   ```json
   "check_interval": 1  # 改为 1 秒
   ```

2. **监控更多交易对**
   ```json
   "symbols": [
     {"symbol": "BTC"},
     {"symbol": "ETH"},
     {"symbol": "SOL"}
   ]
   ```

3. **降低利润阈值**（谨慎）
   ```json
   "min_profit_margin": "0.005"  # 改为 0.5%
   ```

4. **使用 VPS**
   - 选择离交易所服务器更近的 VPS
   - 可以降低网络延迟

## 性能指标

### 关键指标
- **胜率**: 盈利交易占比（目标 > 60%）
- **利润因子**: 总利润 / 总亏损（目标 > 1.5）
- **最大回撤**: 最坏时期的亏损（越小越好）
- **夏普比率**: 风险调整后的收益（> 1 为好）

### 查看性能
```bash
python examples.py
```

## 风险提示 ⚠️

1. **从小开始**: 先用模拟账户测试
2. **设置止损**: 配置 `max_daily_loss` 限制
3. **监控网络**: 确保延迟 < 500ms
4. **定期检查**: 每天查看交易记录
5. **了解风险**: 可能的亏损场景

## 支持和反馈

- 📖 详细文档: 参考 `README_ARBITRAGE.md`
- 🧪 测试: 运行 `test_arbitrage.py`
- 📊 示例: 查看 `examples.py`
- 🐛 问题: 提交 GitHub Issue

---

**祝你交易愉快！** 🚀

