"""
使用示例
展示如何使用套利程序的各个模块
"""

import asyncio
from decimal import Decimal
from datetime import datetime

from arbitrage_bot import ArbitrageBot, PriceData
from config_manager import ConfigManager, BotConfig
from database import TradeDatabase, PerformanceMonitor
from advanced_strategies import AdvancedArbitrageStrategy, TradeConfig
from performance_analysis import generate_report


# ============================================================================
# 示例 1: 基础套利机器人使用
# ============================================================================

async def example_basic_arbitrage():
    """基础套利机器人示例"""
    print("=" * 60)
    print("示例 1: 基础套利机器人")
    print("=" * 60)
    
    # 创建机器人
    bot = ArbitrageBot(
        symbols=["BTC", "ETH"],
        min_profit_margin=Decimal("0.01")  # 1% 最小利润
    )
    
    await bot.init()
    
    try:
        # 获取价格
        btc_lighter, btc_hyper = await bot.fetch_prices("BTC")
        
        if btc_lighter and btc_hyper:
            print(f"\nBTC 价格:")
            print(f"  Lighter: {btc_lighter.bid} / {btc_lighter.ask}")
            print(f"  Hyperliquid: {btc_hyper.bid} / {btc_hyper.ask}")
            
            # 检测套利机会
            opportunity = bot.detect_opportunity(btc_lighter, btc_hyper)
            
            if opportunity:
                print(f"\n✓ 发现套利机会!")
                print(f"  买入: {opportunity.buy_exchange} @ {opportunity.buy_price}")
                print(f"  卖出: {opportunity.sell_exchange} @ {opportunity.sell_price}")
                print(f"  利润率: {opportunity.profit_margin * 100:.2f}%")
            else:
                print("\n✗ 没有发现套利机会")
    
    finally:
        await bot.close()


# ============================================================================
# 示例 2: 配置管理
# ============================================================================

def example_config_management():
    """配置管理示例"""
    print("=" * 60)
    print("示例 2: 配置管理")
    print("=" * 60)
    
    # 加载配置
    manager = ConfigManager()
    config = manager.load_config()
    
    print(f"\n已加载配置:")
    print(f"  交易所数量: {len(config.exchanges)}")
    print(f"  交易对数量: {len(config.symbols)}")
    print(f"  检查间隔: {config.check_interval} 秒")
    print(f"  最大每日亏损: ${config.max_daily_loss}")
    
    print(f"\n启用的交易对:")
    for symbol in config.symbols:
        if symbol.enabled:
            print(f"  - {symbol.symbol}: 最小利润 {symbol.min_profit_margin * 100:.1f}%, "
                  f"交易量 {symbol.trade_quantity}, 最大头寸 {symbol.max_position}")


# ============================================================================
# 示例 3: 高级策略使用
# ============================================================================

def example_advanced_strategy():
    """高级策略示例"""
    print("=" * 60)
    print("示例 3: 高级策略")
    print("=" * 60)
    
    # 配置交易参数
    trade_config = TradeConfig(
        max_position_size=Decimal("100"),
        max_daily_loss=Decimal("1000"),
        fee_rate=Decimal("0.001")
    )
    
    strategy = AdvancedArbitrageStrategy(trade_config)
    
    # 模拟交易
    print("\n模拟交易...")
    
    buy_price = Decimal("42000")
    sell_price = Decimal("42100")
    quantity = Decimal("1")
    
    # 计算手续费
    fees = strategy.calculate_fees(buy_price, sell_price, quantity)
    print(f"手续费: ${fees:.2f}")
    
    # 计算净利润
    net_profit, _ = strategy.calculate_net_profit(buy_price, sell_price, quantity)
    print(f"净利润: ${net_profit:.2f}")
    
    # 风险检查
    risk_ok = strategy.check_risk(quantity, net_profit)
    print(f"风险检查: {'通过' if risk_ok else '未通过'}")
    
    # 记录交易
    strategy.record_trade(True, net_profit)
    
    # 显示统计
    print(f"\n交易统计:")
    print(strategy.get_stats_summary())


# ============================================================================
# 示例 4: 数据库使用
# ============================================================================

def example_database_usage():
    """数据库使用示例"""
    print("=" * 60)
    print("示例 4: 数据库和性能监控")
    print("=" * 60)
    
    db = TradeDatabase()
    
    # 记录示例交易
    trade = {
        "timestamp": datetime.now().isoformat(),
        "symbol": "BTC",
        "buy_exchange": "Lighter",
        "sell_exchange": "Hyperliquid",
        "buy_price": Decimal("42000"),
        "sell_price": Decimal("42100"),
        "quantity": Decimal("0.1"),
        "fees": Decimal("0.5"),
        "gross_profit": Decimal("10"),
        "net_profit": Decimal("9.5"),
        "status": "completed",
        "notes": "测试交易"
    }
    
    result = db.record_trade(trade)
    print(f"\n交易记录: {'成功' if result else '失败'}")
    
    # 获取统计
    stats = db.get_stats()
    print(f"\n统计数据:")
    print(f"  总交易数: {stats.get('trade_count', 0)}")
    print(f"  总利润: ${stats.get('total_profit', 0):.2f}")
    print(f"  胜率: {stats.get('win_rate', 0) * 100:.1f}%")
    
    # 获取交易历史
    trades = db.get_trades(limit=5)
    print(f"\n最近交易:")
    for t in trades[:3]:
        print(f"  - {t['symbol']}: ${t['net_profit']:.2f} "
              f"({t['buy_exchange']} -> {t['sell_exchange']})")


# ============================================================================
# 示例 5: 性能分析
# ============================================================================

def example_performance_analysis():
    """性能分析示例"""
    print("=" * 60)
    print("示例 5: 性能分析")
    print("=" * 60)
    
    db = TradeDatabase()
    
    # 获取交易历史
    trades = db.get_trades(limit=100)
    
    if trades:
        # 生成报告
        report = generate_report(trades)
        print(report)
    else:
        print("没有交易数据")


# ============================================================================
# 示例 6: 模拟单笔套利
# ============================================================================

async def example_simulate_single_arbitrage():
    """模拟单笔套利交易"""
    print("=" * 60)
    print("示例 6: 模拟单笔套利")
    print("=" * 60)
    
    # 创建模拟价格数据
    lighter_price = PriceData(
        exchange="Lighter",
        symbol="BTC",
        bid=Decimal("42000"),
        ask=Decimal("42010"),
        timestamp=datetime.now()
    )
    
    hyperliquid_price = PriceData(
        exchange="Hyperliquid",
        symbol="BTC",
        bid=Decimal("42200"),  # 更高的买价
        ask=Decimal("42210"),
        timestamp=datetime.now()
    )
    
    # 创建策略
    strategy = AdvancedArbitrageStrategy()
    
    # 计算利润
    buy_price = lighter_price.ask  # 以 Lighter 的卖价买入
    sell_price = hyperliquid_price.bid  # 以 Hyperliquid 的买价卖出
    quantity = Decimal("1")
    
    net_profit, fees = strategy.calculate_net_profit(buy_price, sell_price, quantity)
    
    print(f"\n模拟套利交易:")
    print(f"  买入: Lighter @ ${buy_price}")
    print(f"  卖出: Hyperliquid @ ${sell_price}")
    print(f"  数量: {quantity} BTC")
    print(f"  手续费: ${fees:.2f}")
    print(f"  净利润: ${net_profit:.2f}")
    print(f"  利润率: {(net_profit / (buy_price * quantity) * 100):.2f}%")
    
    # 风险检查
    risk_ok = strategy.check_risk(quantity, net_profit)
    print(f"  风险检查: {'✓ 通过' if risk_ok else '✗ 未通过'}")


# ============================================================================
# 主函数
# ============================================================================

async def main():
    """运行所有示例"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║  Lighter-Hyperliquid 套利程序 - 使用示例" + " " * 17 + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    # 运行示例
    try:
        # 基础示例
        example_config_management()
        print("\n")
        
        example_advanced_strategy()
        print("\n")
        
        example_database_usage()
        print("\n")
        
        # 性能分析示例
        example_performance_analysis()
        print("\n")
        
        # 模拟套利
        await example_simulate_single_arbitrage()
        print("\n")
        
        # 基础套利（需要实际的 API 密钥）
        print("=" * 60)
        print("示例 1: 基础套利机器人 (需要配置 API 密钥)")
        print("=" * 60)
        print("注: 此示例需要配置有效的 API 密钥和网络连接")
        print("取消注释下行代码来运行: await example_basic_arbitrage()")
        # await example_basic_arbitrage()
        
    except Exception as e:
        print(f"错误: {e}")
    
    print("\n" + "=" * 60)
    print("所有示例运行完成!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
