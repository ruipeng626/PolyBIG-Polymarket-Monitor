"""
完整的套利机器人 - 整合版本
"""

import asyncio
import logging
from decimal import Decimal
from datetime import datetime
from typing import Optional, Dict

from arbitrage_bot import ArbitrageBot, PriceData
from config_manager import ConfigManager
from database import TradeDatabase, PerformanceMonitor
from advanced_strategies import AdvancedArbitrageStrategy, TradeConfig

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IntegratedArbitrageBot:
    """集成版套利机器人"""
    
    def __init__(self):
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config()
        
        self.db = TradeDatabase()
        self.monitor = PerformanceMonitor(self.db)
        
        self.trade_config = TradeConfig(
            max_position_size=Decimal("100"),
            max_daily_loss=self.config.max_daily_loss,
            slippage_tolerance=self.config.slippage_tolerance,
            fee_rate=self.config.fee_rate,
        )
        
        self.strategy = AdvancedArbitrageStrategy(self.trade_config)
        
        # 获取启用的交易对
        enabled_symbols = [s.symbol for s in self.config.symbols if s.enabled]
        
        # 获取最小利润率（使用第一个启用的交易对的配置）
        min_profit = self.config.symbols[0].min_profit_margin if self.config.symbols else Decimal("0.01")
        
        self.bot = ArbitrageBot(
            symbols=enabled_symbols,
            min_profit_margin=min_profit
        )
    
    async def init(self):
        """初始化"""
        await self.bot.init()
        logger.info("套利机器人已初始化")
    
    async def close(self):
        """关闭"""
        await self.bot.close()
        logger.info("套利机器人已关闭")
    
    async def execute_with_strategy(self, opportunity):
        """使用策略执行套利"""
        # 获取对应交易对的配置
        symbol_config = None
        for s in self.config.symbols:
            if s.symbol == opportunity.symbol:
                symbol_config = s
                break
        
        if not symbol_config:
            logger.warning(f"找不到交易对配置: {opportunity.symbol}")
            return False
        
        quantity = symbol_config.trade_quantity
        
        # 计算净利润
        net_profit, fees = self.strategy.calculate_net_profit(
            opportunity.buy_price,
            opportunity.sell_price,
            quantity
        )
        
        # 检查风险
        if not self.strategy.check_risk(quantity, net_profit):
            logger.warning(f"风险检查未通过: {opportunity.symbol}")
            return False
        
        # 执行套利
        success = await self.bot.execute_arbitrage(opportunity, quantity)
        
        # 记录交易
        if success:
            self.db.record_trade({
                "timestamp": datetime.now().isoformat(),
                "symbol": opportunity.symbol,
                "buy_exchange": opportunity.buy_exchange,
                "sell_exchange": opportunity.sell_exchange,
                "buy_price": opportunity.buy_price,
                "sell_price": opportunity.sell_price,
                "quantity": quantity,
                "fees": fees,
                "gross_profit": (opportunity.sell_price - opportunity.buy_price) * quantity,
                "net_profit": net_profit,
                "status": "completed",
            })
            
            self.strategy.record_trade(True, net_profit)
            logger.info(f"交易记录已保存: {opportunity.symbol}, 净利润: ${net_profit}")
        else:
            self.strategy.record_trade(False, Decimal("0"))
            logger.warning(f"交易执行失败: {opportunity.symbol}")
        
        return success
    
    async def monitor_with_reporting(self):
        """带报告的监控"""
        logger.info("=" * 60)
        logger.info("Lighter-Hyperliquid 套利机器人启动")
        logger.info(f"监控交易对: {', '.join([s.symbol for s in self.config.symbols if s.enabled])}")
        logger.info(f"检查间隔: {self.config.check_interval}秒")
        logger.info(f"最小利润率: {self.config.symbols[0].min_profit_margin * 100:.2f}%")
        logger.info("=" * 60)
        
        try:
            check_count = 0
            while True:
                for symbol_config in self.config.symbols:
                    if not symbol_config.enabled:
                        continue
                    
                    symbol = symbol_config.symbol
                    
                    lighter_price, hyperliquid_price = await self.bot.fetch_prices(symbol)
                    
                    if lighter_price and hyperliquid_price:
                        opportunity = self.bot.detect_opportunity(lighter_price, hyperliquid_price)
                        
                        if opportunity:
                            await self.execute_with_strategy(opportunity)
                
                check_count += 1
                
                # 每10次检查报告一次性能
                if check_count % 10 == 0:
                    stats = self.monitor.get_daily_stats()
                    logger.info(f"当前性能 - 交易: {stats.get('trade_count', 0)}, "
                              f"利润: ${stats.get('total_profit', 0):.2f}, "
                              f"胜率: {stats.get('win_rate', 0):.1f}%")
                
                self.strategy.reset_daily_stats()
                await asyncio.sleep(self.config.check_interval)
                
        except KeyboardInterrupt:
            logger.info("监控已停止")
            logger.info(self.strategy.get_stats_summary())
        except Exception as e:
            logger.error(f"监控过程中出错: {e}")
            logger.error(self.strategy.get_stats_summary())


async def main():
    """主函数"""
    bot = IntegratedArbitrageBot()
    
    await bot.init()
    
    try:
        await bot.monitor_with_reporting()
    finally:
        await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
