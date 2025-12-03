# 快速参考卡 - Lighter-Hyperliquid 套利程序

## 🚀 5分钟快速开始

```bash
# 1. 虚拟环境
python3 -m venv venv && source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API
cp .env.example .env
# 编辑 .env 填入密钥

# 4. 运行程序
python integrated_bot.py
```

## ⚙️ 常用命令

```bash
make setup      # 完整设置
make test       # 运行测试
make run        # 运行程序
make examples   # 运行示例
make logs       # 查看日志
make clean      # 清理缓存
```

## 📁 重要文件

| 文件 | 用途 |
|------|------|
| `arbitrage_bot.py` | 核心逻辑 |
| `integrated_bot.py` | 完整版本 ⭐ |
| `config.json` | 配置参数 |
| `.env` | API 密钥 |

## 🔑 必填配置

```bash
# .env 文件
LIGHTER_API_KEY=xxx
HYPERLIQUID_API_KEY=xxx
HYPERLIQUID_PRIVATE_KEY=xxx
```

## 📊 配置参数

```json
{
  "symbols": ["BTC", "ETH"],
  "min_profit_margin": "0.01",      // 1% 最小利润
  "check_interval": 5,               // 5 秒检查一次
  "max_daily_loss": "1000"           // $1000 止损
}
```

## 💻 Python 使用

### 基础套利
```python
from arbitrage_bot import ArbitrageBot
from decimal import Decimal

bot = ArbitrageBot(symbols=["BTC"], min_profit_margin=Decimal("0.01"))
await bot.init()

# 获取价格
lighter, hyperliquid = await bot.fetch_prices("BTC")

# 检测机会
opportunity = bot.detect_opportunity(lighter, hyperliquid)

if opportunity:
    await bot.execute_arbitrage(opportunity, Decimal("0.1"))
```

### 查看数据库
```python
from database import TradeDatabase

db = TradeDatabase()
stats = db.get_stats()
print(f"利润: ${stats['total_profit']}")
print(f"胜率: {stats['win_rate']*100}%")
```

### 生成报告
```python
from performance_analysis import generate_report

trades = db.get_trades(limit=100)
report = generate_report(trades)
print(report)
```

## 🐛 调试

```bash
# 查看日志
tail -f logs/arbitrage_*.log

# 运行测试
python test_arbitrage.py

# 运行示例
python examples.py
```

## ❓ 常见问题

| 问题 | 解决方案 |
|------|---------|
| API 密钥无效 | 检查 .env 文件配置 |
| 无法连接 | 检查网络连接 |
| 没有发现机会 | 降低 min_profit_margin |
| 交易失败 | 检查账户余额 |

## 📈 关键指标

- **胜率** > 60% ✓
- **利润因子** > 1.5 ✓
- **夏普比率** > 1.0 ✓
- **最大回撤** 越小越好

## ⚠️ 风险提示

1. 从模拟账户开始
2. 从小额交易开始
3. 设置止损限制
4. 定期检查日志
5. 监控延迟 < 500ms

## 📚 文档导航

- **快速开始**: QUICK_START.md
- **详细文档**: README_ARBITRAGE.md
- **部署指南**: DEPLOYMENT_GUIDE.md
- **项目总结**: PROJECT_SUMMARY.md
- **项目交付**: PROJECT_DELIVERY.md
- **文件结构**: FILE_STRUCTURE.txt

## �� 工作流程

```
启动 → 加载配置 → 初始化客户端 → 监控循环
                                    ↓
                         获取价格 ← 检测机会
                                    ↓
                         执行交易 ← 风险检查
                                    ↓
                         保存数据库 → 报告统计
```

## 💡 性能优化

```python
# 增加检查频率
"check_interval": 1  # 改为 1 秒

# 降低利润阈值
"min_profit_margin": "0.005"  # 改为 0.5%

# 监控更多交易对
"symbols": ["BTC", "ETH", "SOL"]

# 使用 VPS（降低延迟）
```

## 🔔 监控告警

```python
# 查看今日统计
from database import TradeDatabase
db = TradeDatabase()
stats = db.get_stats()
if stats['total_profit'] > 0:
    print("✓ 今日盈利")
else:
    print("✗ 今日亏损")
```

## 🛠️ 维护清单

- [ ] 每天检查日志
- [ ] 每周备份数据库
- [ ] 每月分析性能
- [ ] 定期更新依赖

## 📞 技术支持

- 查看文档
- 运行示例
- 查看日志
- 运行测试

---

**快速链接**: 
- 文档: `README_ARBITRAGE.md`
- 示例: `examples.py`
- 测试: `test_arbitrage.py`
- 配置: `config.json.example`

**提示**: 使用 `make help` 查看所有命令
