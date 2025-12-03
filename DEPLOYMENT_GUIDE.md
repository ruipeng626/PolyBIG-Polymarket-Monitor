# Lighter-Hyperliquid 套利程序 - 部署指南

## 📦 项目统计

| 统计项 | 数量 |
|--------|------|
| 总 Python 代码行数 | 2,000+ |
| 总文档行数 | 880+ |
| 核心模块数 | 6 |
| 测试用例数 | 11 |
| 使用示例数 | 6 |
| 配置文件数 | 2 |

## 📁 项目文件清单

### 核心代码文件（6个）
- ✅ `arbitrage_bot.py` (450+ 行) - 套利机器人核心
- ✅ `integrated_bot.py` (200+ 行) - 完整集成版本
- ✅ `advanced_strategies.py` (320+ 行) - 高级策略
- ✅ `config_manager.py` (180+ 行) - 配置管理
- ✅ `database.py` (280+ 行) - 数据库
- ✅ `performance_analysis.py` (250+ 行) - 性能分析

### 支持文件（3个）
- ✅ `test_arbitrage.py` - 单元测试（11个测试）
- ✅ `examples.py` - 使用示例（6个）
- ✅ `logger_config.py` - 日志配置

### 配置和脚本（4个）
- ✅ `.env.example` - 环境变量模板
- ✅ `config.json.example` - 配置模板
- ✅ `requirements.txt` - 依赖列表
- ✅ `run.sh` - 启动脚本

### 文档文件（5个）
- ✅ `README_ARBITRAGE.md` - 详细文档
- ✅ `QUICK_START.md` - 快速开始
- ✅ `PROJECT_SUMMARY.md` - 项目总结
- ✅ `Makefile` - 快捷命令
- ✅ `DEPLOYMENT_GUIDE.md` - 本文件

**总计: 21 个文件**

## 🚀 部署步骤

### 步骤 1: 环境准备 (5分钟)

```bash
# 克隆/下载项目
cd /workspaces/PolyBIG-Polymarket-Monitor

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 步骤 2: 安装依赖 (2分钟)

```bash
# 升级 pip
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

### 步骤 3: 配置 API 密钥 (10分钟)

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入 API 密钥
nano .env  # 或使用你喜欢的编辑器
```

**需要填写的内容:**
```
LIGHTER_API_KEY=你的_lighter_api_密钥
HYPERLIQUID_API_KEY=你的_hyperliquid_api_密钥
HYPERLIQUID_PRIVATE_KEY=你的_hyperliquid_私钥
```

### 步骤 4: 配置交易参数 (可选)

```bash
# 复制配置文件模板
cp config.json.example config.json

# 编辑 config.json
nano config.json
```

**可配置项:**
- `symbols`: 监控的交易对
- `min_profit_margin`: 最小利润率（默认 1%）
- `trade_quantity`: 每笔交易数量
- `max_position`: 最大头寸
- `check_interval`: 检查间隔（秒）
- `max_daily_loss`: 最大每日损失

### 步骤 5: 验证安装

```bash
# 运行单元测试
python test_arbitrage.py

# 或使用 pytest
pytest test_arbitrage.py -v

# 运行示例
python examples.py
```

**预期输出:**
```
OK (所有测试通过)
```

### 步骤 6: 运行程序

```bash
# 方式 1: 使用快速启动脚本（推荐）
bash run.sh

# 方式 2: 直接运行完整版本
python integrated_bot.py

# 方式 3: 使用 Makefile
make run

# 方式 4: 运行基础版本
python arbitrage_bot.py
```

## 🔍 调试和测试

### 测试连接
```python
# 测试脚本: test_connection.py
import asyncio
from arbitrage_bot import LighterClient, HyperliquidClient

async def test():
    lighter = LighterClient()
    hyperliquid = HyperliquidClient()
    
    await lighter.init()
    await hyperliquid.init()
    
    try:
        lighter_price = await lighter.get_orderbook("BTC")
        print(f"✓ Lighter 连接成功: {lighter_price}")
    except Exception as e:
        print(f"✗ Lighter 连接失败: {e}")
    
    try:
        hyperliquid_price = await hyperliquid.get_orderbook("BTC")
        print(f"✓ Hyperliquid 连接成功: {hyperliquid_price}")
    except Exception as e:
        print(f"✗ Hyperliquid 连接失败: {e}")
    
    await lighter.close()
    await hyperliquid.close()

asyncio.run(test())
```

### 查看日志
```bash
# 查看最新日志
tail -f logs/arbitrage_*.log

# 查看错误日志
tail -f logs/arbitrage_error_*.log

# 搜索特定交易对的日志
grep "BTC" logs/arbitrage_*.log
```

### 性能监控
```bash
# 查看交易统计
python -c "
from database import TradeDatabase
db = TradeDatabase()
stats = db.get_stats()
print(f\"总交易: {stats['trade_count']}\")
print(f\"总利润: ${stats['total_profit']:.2f}\")
print(f\"胜率: {stats['win_rate']*100:.1f}%\")
"
```

## 📊 运行成功的标志

### 程序启动正常
```
✓ 配置加载成功
✓ 套利机器人已初始化
✓ 开始监控 2 个交易对
```

### 价格监控正常
```
2025-12-03 10:30:45 - arbitrage_bot - INFO - BTC - Lighter: 42000/42010 Hyperliquid: 42100/42110
```

### 交易执行成功
```
2025-12-03 10:31:00 - arbitrage_bot - INFO - 发现套利机会: BTC
2025-12-03 10:31:00 - arbitrage_bot - INFO -   买入: Lighter @ 42010
2025-12-03 10:31:00 - arbitrage_bot - INFO -   卖出: Hyperliquid @ 42100
2025-12-03 10:31:00 - arbitrage_bot - INFO -   利润率: 0.21%
```

## 🛡️ 安全检查清单

- [ ] API 密钥已通过 .env 配置，未硬编码
- [ ] .env 文件已添加到 .gitignore（防止提交）
- [ ] 只使用 API 密钥，未暴露私钥
- [ ] 已在模拟账户测试过
- [ ] 已设置 max_daily_loss 限制
- [ ] 已设置合理的 min_profit_margin
- [ ] 网络连接正常，延迟 < 500ms
- [ ] 账户余额充足
- [ ] 定期备份交易数据库

## 📈 性能优化建议

### 增加检查频率
```json
"check_interval": 1  // 改为 1 秒
```

### 监控更多交易对
```json
"symbols": [
  {"symbol": "BTC"},
  {"symbol": "ETH"},
  {"symbol": "SOL"},
  {"symbol": "USDC"}
]
```

### 使用 VPS
- 选择靠近交易所的 VPS
- 可降低网络延迟
- 提高交易执行速度

### 调整利润阈值（谨慎）
```json
"min_profit_margin": "0.005"  // 改为 0.5%
```

## 🚨 常见问题排查

### 问题 1: "API 密钥无效"
**解决:**
1. 检查 .env 文件中的密钥是否正确
2. 验证 API 密钥是否已在交易所激活
3. 检查 API 密钥权限是否足够

### 问题 2: "无法连接到交易所"
**解决:**
1. 检查网络连接
2. 检查防火墙设置
3. 尝试使用 VPN

### 问题 3: "没有检测到套利机会"
**解决:**
1. 检查最小利润率设置是否过高
2. 增加检查频率
3. 监控更多交易对

### 问题 4: "交易执行失败"
**解决:**
1. 检查账户余额
2. 检查下单数量是否超过限制
3. 检查网络延迟

## 📋 日常运维

### 每日检查
```bash
# 早晨
1. 检查程序是否正常运行
2. 查看过去24小时的交易统计
3. 检查程序日志是否有错误

# 下午
4. 验证交易是否成交
5. 检查账户余额
6. 查看性能指标

# 晚上
7. 备份交易数据库
8. 查看一天的利润统计
9. 调整参数如需要
```

### 定期维护
```bash
# 每周
- 清理旧日志: logs/
- 检查性能指标趋势
- 更新依赖包

# 每月
- 性能分析报告
- 调整交易参数
- 备份完整项目
```

## 🔄 更新程序

```bash
# 获取最新代码
git pull origin main

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启程序
# 停止当前运行: Ctrl+C
# 重新启动: python integrated_bot.py
```

## 📞 技术支持

### 获取帮助
1. 查看文档: `README_ARBITRAGE.md`
2. 查看示例: `examples.py`
3. 运行测试: `test_arbitrage.py`
4. 查看日志: `logs/`

### 调试命令
```bash
# 运行测试
make test

# 查看示例
python examples.py

# 查看日志
make logs

# 清理缓存
make clean
```

## ✅ 部署检查清单

- [ ] Python 3.8+ 已安装
- [ ] 虚拟环境已创建
- [ ] 依赖已安装
- [ ] .env 文件已配置
- [ ] config.json 已配置（可选）
- [ ] 单元测试通过
- [ ] 示例运行成功
- [ ] API 连接已验证
- [ ] 日志正常输出
- [ ] 首笔交易已测试
- [ ] 性能监控已配置

## 🎉 部署完成

恭喜！你已成功部署 Lighter-Hyperliquid 套利程序。

**下一步:**
1. 监控程序运行情况
2. 验证交易执行
3. 查看性能指标
4. 根据需要调整参数

---

**版本**: 1.0.0  
**最后更新**: 2025-12-03

