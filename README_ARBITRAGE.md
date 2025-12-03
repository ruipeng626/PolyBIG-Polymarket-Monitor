# Lighter-Hyperliquid 套利程序

这是一个用于在 Lighter 和 Hyperliquid 交易所之间执行自动套利的完整程序。

## 功能特性

### 核心功能
- **实时价格监控**: 持续监控两个交易所的价格
- **自动套利检测**: 识别价格差异机会
- **自动交易执行**: 自动下单和执行套利交易
- **风险管理**: 头寸管理、最大损失限制、滑点容差

### 高级功能
- **手续费计算**: 自动计算并扣除手续费
- **净利润分析**: 显示扣除手续费后的实际利润
- **交易历史记录**: 将所有交易保存到数据库
- **性能监控**: 实时统计交易数据
- **配置管理**: 灵活的 JSON 配置文件

### 高级策略（可选）
- 三角套利
- 统计套利（Z-score 异常检测）
- 动态定价

## 项目结构

```
.
├── arbitrage_bot.py           # 核心套利机器人
├── integrated_bot.py          # 完整集成版本
├── advanced_strategies.py     # 高级策略模块
├── config_manager.py          # 配置管理器
├── database.py                # 数据库和监控模块
├── requirements.txt           # Python 依赖
├── config.json.example        # 配置文件示例
└── .env.example              # 环境变量示例
```

## 安装

### 1. 克隆仓库
```bash
git clone https://github.com/ruipeng626/PolyBIG-Polymarket-Monitor.git
cd PolyBIG-Polymarket-Monitor
```

### 2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 配置 API 密钥
复制 `.env.example` 到 `.env` 并填入你的 API 密钥：
```bash
cp .env.example .env
```

编辑 `.env` 文件：
```
LIGHTER_API_KEY=your_lighter_api_key_here
HYPERLIQUID_API_KEY=your_hyperliquid_api_key_here
HYPERLIQUID_PRIVATE_KEY=your_hyperliquid_private_key_here
```

### 5. 配置交易参数
复制 `config.json.example` 到 `config.json`：
```bash
cp config.json.example config.json
```

编辑 `config.json` 调整：
- 交易对列表
- 最小利润率
- 交易数量
- 最大头寸
- 检查间隔

## 使用

### 运行基础版本
```bash
python arbitrage_bot.py
```

### 运行完整集成版本
```bash
python integrated_bot.py
```

## 配置说明

### config.json 参数

```json
{
  "exchanges": [
    {
      "name": "lighter",
      "api_key": "${LIGHTER_API_KEY}",
      "base_url": "https://api.lighter.ai",
      "enabled": true
    },
    {
      "name": "hyperliquid",
      "api_key": "${HYPERLIQUID_API_KEY}",
      "private_key": "${HYPERLIQUID_PRIVATE_KEY}",
      "base_url": "https://api.hyperliquid.xyz",
      "enabled": true
    }
  ],
  "symbols": [
    {
      "symbol": "BTC",
      "min_profit_margin": "0.01",      # 最小利润率 1%
      "trade_quantity": "0.1",          # 每笔交易 0.1 BTC
      "max_position": "10",             # 最大头寸 10 BTC
      "enabled": true
    }
  ],
  "check_interval": 5,                 # 检查间隔 5 秒
  "max_daily_loss": "1000",            # 最大日损失 $1000
  "slippage_tolerance": "0.001",       # 滑点容差 0.1%
  "fee_rate": "0.001",                 # 手续费率 0.1%
  "enabled": true
}
```

## 工作原理

### 基础套利流程

1. **价格监控**: 定期获取两个交易所的订单簿
2. **机会识别**: 检测价格差异
3. **风险评估**: 检查手续费和滑点后的实际利润
4. **风险管理**: 验证头寸大小、每日损失限制
5. **交易执行**: 
   - 在低价交易所买入
   - 在高价交易所卖出
6. **记录管理**: 保存交易数据和统计信息

### 套利机会检测

程序会检测两种套利机会：

**情况1**: 在 Lighter 买，在 Hyperliquid 卖
```
Lighter ask < Hyperliquid bid
利润 = (Hyperliquid bid - Lighter ask) * 数量 - 手续费
```

**情况2**: 在 Hyperliquid 买，在 Lighter 卖
```
Hyperliquid ask < Lighter bid
利润 = (Lighter bid - Hyperliquid ask) * 数量 - 手续费
```

## API 密钥获取

### Lighter API 密钥
1. 访问 [Lighter 官网](https://lighter.ai)
2. 登录账户
3. 进入 API 管理页面
4. 创建新的 API 密钥

### Hyperliquid API 密钥
1. 访问 [Hyperliquid 官网](https://hyperliquid.xyz)
2. 登录账户
3. 进入 API 管理页面
4. 创建新的 API 密钥和私钥

## 日志和监控

程序会生成详细的日志：

```
2025-12-03 10:30:45 - arbitrage_bot - INFO - 发现套利机会: BTC
2025-12-03 10:30:45 - arbitrage_bot - INFO -   买入: Lighter @ 42000
2025-12-03 10:30:45 - arbitrage_bot - INFO -   卖出: Hyperliquid @ 42050
2025-12-03 10:30:45 - arbitrage_bot - INFO -   利润率: 0.12%
```

### 查看交易历史
```python
from database import TradeDatabase

db = TradeDatabase()
trades = db.get_trades()
stats = db.get_stats()

print(f"总交易数: {stats['trade_count']}")
print(f"总利润: ${stats['total_profit']:.2f}")
print(f"胜率: {stats['win_rate']:.1f}%")
```

## 风险提示

⚠️ **重要**: 在实盘交易前，请：

1. **使用模拟账户测试**: 先在交易所的模拟账户上测试
2. **从小额开始**: 从很小的交易量开始
3. **监控网络延迟**: 确保网络稳定，延迟低
4. **理解风险**: 了解可能的风险和亏损
5. **定期检查**: 定期查看交易记录和利润
6. **设置止损**: 配置合理的最大日损失限制

## 常见问题

### Q: 程序报错 "API 密钥无效"
A: 检查：
1. `.env` 文件中的密钥是否正确
2. API 密钥是否已激活
3. 密钥是否有正确的权限

### Q: 没有检测到套利机会
A: 可能的原因：
1. 两个交易所的价格差异太小（小于 1%）
2. 流动性不足
3. 检查间隔太长

### Q: 交易失败
A: 检查：
1. 账户余额是否充足
2. 下单数量是否超过最大头寸
3. 网络连接是否正常

### Q: 交易执行速度慢
A: 优化：
1. 减小 `check_interval` 值
2. 优化网络连接（使用更快的网络）
3. 检查 API 响应时间

## 性能优化建议

1. **增加检查频率**: 减少 `check_interval`（但要注意 API 限额）
2. **优化网络**: 使用独立的 VPS，靠近交易所服务器
3. **增加交易对**: 监控更多交易对以发现更多机会
4. **调整利润率**: 根据市场情况调整 `min_profit_margin`

## 免责声明

这个程序仅供学习和研究使用。使用者自行承担所有风险和损失。开发者不对任何交易损失负责。

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。

---

**更新时间**: 2025-12-03
**版本**: 1.0.0
