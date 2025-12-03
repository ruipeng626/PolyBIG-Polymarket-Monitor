"""
演示版套利机器人 - 无需网络连接，可离线运行
用于测试和理解程序的工作原理
"""

import asyncio
import logging
from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class PriceData:
    """价格数据类"""
    exchange: str
    symbol: str
    bid: Decimal
    ask: Decimal
    timestamp: datetime
    
    @property
    def mid_price(self) -> Decimal:
        return (self.bid + self.ask) / 2


@dataclass
class ArbitrageOpportunity:
    """套利机会"""
    symbol: str
    buy_exchange: str
    sell_exchange: str
    buy_price: Decimal
    sell_price: Decimal
    profit_margin: Decimal
    timestamp: datetime


class DemoArbitrageBot:
    """演示版套利机器人 - 使用模拟数据"""
    
    def __init__(self, symbols: List[str], min_profit_margin: Decimal = Decimal("0.01")):
        self.symbols = symbols
        self.min_profit_margin = min_profit_margin
        self.opportunities: List[ArbitrageOpportunity] = []
        self.trade_count = 0
        self.profit_sum = Decimal("0")
        
        # 模拟价格数据
        self.lighter_prices = {
            "BTC": {"bid": Decimal("42000"), "ask": Decimal("42010")},
            "ETH": {"bid": Decimal("2250"), "ask": Decimal("2260")},
            "SOL": {"bid": Decimal("175"), "ask": Decimal("176")},
        }
        
        self.hyperliquid_prices = {
            "BTC": {"bid": Decimal("42200"), "ask": Decimal("42210")},
            "ETH": {"bid": Decimal("2200"), "ask": Decimal("2210")},
            "SOL": {"bid": Decimal("170"), "ask": Decimal("180")},
        }
    
    async def get_prices(self, symbol: str) -> Tuple[Optional[PriceData], Optional[PriceData]]:
        """获取模拟价格"""
        lighter = PriceData(
            exchange="Lighter",
            symbol=symbol,
            bid=self.lighter_prices[symbol]["bid"],
            ask=self.lighter_prices[symbol]["ask"],
            timestamp=datetime.now()
        )
        
        hyperliquid = PriceData(
            exchange="Hyperliquid",
            symbol=symbol,
            bid=self.hyperliquid_prices[symbol]["bid"],
            ask=self.hyperliquid_prices[symbol]["ask"],
            timestamp=datetime.now()
        )
        
        return lighter, hyperliquid
    
    def detect_opportunity(self, lighter: PriceData, hyperliquid: PriceData) -> Optional[ArbitrageOpportunity]:
        """检测套利机会"""
        symbol = lighter.symbol
        
        # 场景1：在 Lighter 买，在 Hyperliquid 卖
        if lighter.ask < hyperliquid.bid:
            profit_margin = (hyperliquid.bid - lighter.ask) / lighter.ask
            if profit_margin >= self.min_profit_margin:
                return ArbitrageOpportunity(
                    symbol=symbol,
                    buy_exchange="Lighter",
                    sell_exchange="Hyperliquid",
                    buy_price=lighter.ask,
                    sell_price=hyperliquid.bid,
                    profit_margin=profit_margin,
                    timestamp=datetime.now()
                )
        
        # 场景2：在 Hyperliquid 买，在 Lighter 卖
        if hyperliquid.ask < lighter.bid:
            profit_margin = (lighter.bid - hyperliquid.ask) / hyperliquid.ask
            if profit_margin >= self.min_profit_margin:
                return ArbitrageOpportunity(
                    symbol=symbol,
                    buy_exchange="Hyperliquid",
                    sell_exchange="Lighter",
                    buy_price=hyperliquid.ask,
                    sell_price=lighter.bid,
                    profit_margin=profit_margin,
                    timestamp=datetime.now()
                )
        
        return None
    
    async def execute_arbitrage(self, opportunity: ArbitrageOpportunity, quantity: Decimal) -> bool:
        """执行套利交易"""
        logger.info(f"🎯 发现套利机会: {opportunity.symbol}")
        logger.info(f"   买入: {opportunity.buy_exchange} @ ${opportunity.buy_price}")
        logger.info(f"   卖出: {opportunity.sell_exchange} @ ${opportunity.sell_price}")
        logger.info(f"   利润率: {opportunity.profit_margin * 100:.2f}%")
        
        # 计算利润
        gross_profit = (opportunity.sell_price - opportunity.buy_price) * quantity
        fee_rate = Decimal("0.001")
        fees = (opportunity.buy_price + opportunity.sell_price) * quantity * fee_rate
        net_profit = gross_profit - fees
        
        logger.info(f"   数量: {quantity}")
        logger.info(f"   毛利: ${gross_profit:.2f}")
        logger.info(f"   手续费: ${fees:.2f}")
        logger.info(f"   净利: ${net_profit:.2f}")
        
        self.trade_count += 1
        self.profit_sum += net_profit
        self.opportunities.append(opportunity)
        
        return True
    
    async def monitor(self, quantity: Decimal = Decimal("1"), iterations: int = 5):
        """监控和执行套利"""
        logger.info("=" * 60)
        logger.info("Lighter-Hyperliquid 套利机器人 (演示模式)")
        logger.info(f"监控交易对: {', '.join(self.symbols)}")
        logger.info(f"最小利润率: {self.min_profit_margin * 100:.2f}%")
        logger.info("=" * 60)
        
        for iteration in range(iterations):
            logger.info(f"\n【检查 {iteration + 1}/{iterations}】")
            
            for symbol in self.symbols:
                lighter, hyperliquid = await self.get_prices(symbol)
                
                if lighter and hyperliquid:
                    logger.debug(
                        f"{symbol}: Lighter={lighter.bid}/{lighter.ask} "
                        f"Hyperliquid={hyperliquid.bid}/{hyperliquid.ask}"
                    )
                    
                    opportunity = self.detect_opportunity(lighter, hyperliquid)
                    if opportunity:
                        await self.execute_arbitrage(opportunity, quantity)
            
            if iteration < iterations - 1:
                await asyncio.sleep(1)  # 演示模式加快速度
        
        # 显示总结
        logger.info("\n" + "=" * 60)
        logger.info("📊 交易统计")
        logger.info("=" * 60)
        logger.info(f"总交易数: {self.trade_count}")
        logger.info(f"总利润: ${self.profit_sum:.2f}")
        if self.trade_count > 0:
            logger.info(f"平均利润/笔: ${self.profit_sum / self.trade_count:.2f}")
        logger.info("=" * 60)


async def main():
    """演示程序"""
    bot = DemoArbitrageBot(
        symbols=["BTC", "ETH", "SOL"],
        min_profit_margin=Decimal("0.001")  # 0.1% 以便检测到机会
    )
    
    # 运行 5 次检查循环
    await bot.monitor(quantity=Decimal("1"), iterations=5)
    
    logger.info("\n✅ 演示完成！")
    logger.info("\n💡 这个演示展示了程序的工作原理。")
    logger.info("   要连接真实交易所，请配置 .env 文件中的 API 密钥。")


if __name__ == "__main__":
    asyncio.run(main())
