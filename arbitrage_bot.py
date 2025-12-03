"""
Lighter-Hyperliquid 套利程序
监控两个交易所的价格差异，自动执行套利交易
"""

import os
import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
from decimal import Decimal

import aiohttp
from dotenv import load_dotenv
import websockets
import json

# 加载环境变量
load_dotenv()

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


class LighterClient:
    """Lighter 交易所客户端"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.base_url = "https://api.lighter.ai"
        self.api_key = api_key or os.getenv("LIGHTER_API_KEY")
        self.session: Optional[aiohttp.ClientSession] = None
        self.prices: Dict[str, PriceData] = {}
        
    async def init(self):
        """初始化 HTTP 会话"""
        self.session = aiohttp.ClientSession()
        
    async def close(self):
        """关闭会话"""
        if self.session:
            await self.session.close()
    
    async def get_orderbook(self, symbol: str) -> Optional[PriceData]:
        """获取订单簿数据"""
        try:
            url = f"{self.base_url}/v1/orderbook"
            params = {"symbol": symbol}
            
            async with self.session.get(url, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    bids = data.get("bids", [])
                    asks = data.get("asks", [])
                    
                    if bids and asks:
                        bid_price = Decimal(str(bids[0][0]))
                        ask_price = Decimal(str(asks[0][0]))
                        
                        price_data = PriceData(
                            exchange="Lighter",
                            symbol=symbol,
                            bid=bid_price,
                            ask=ask_price,
                            timestamp=datetime.now()
                        )
                        self.prices[symbol] = price_data
                        return price_data
        except Exception as e:
            logger.error(f"Lighter 获取订单簿失败: {e}")
        return None
    
    async def place_order(self, symbol: str, side: str, price: Decimal, 
                         quantity: Decimal) -> Optional[str]:
        """下单"""
        try:
            url = f"{self.base_url}/v1/orders"
            payload = {
                "symbol": symbol,
                "side": side,  # "BUY" or "SELL"
                "price": str(price),
                "quantity": str(quantity),
            }
            
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            async with self.session.post(url, json=payload, headers=headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    order_id = data.get("id")
                    logger.info(f"Lighter 下单成功: {order_id}")
                    return order_id
        except Exception as e:
            logger.error(f"Lighter 下单失败: {e}")
        return None


class HyperliquidClient:
    """Hyperliquid 交易所客户端"""
    
    def __init__(self, api_key: Optional[str] = None, private_key: Optional[str] = None):
        self.base_url = "https://api.hyperliquid.xyz"
        self.api_key = api_key or os.getenv("HYPERLIQUID_API_KEY")
        self.private_key = private_key or os.getenv("HYPERLIQUID_PRIVATE_KEY")
        self.session: Optional[aiohttp.ClientSession] = None
        self.prices: Dict[str, PriceData] = {}
        
    async def init(self):
        """初始化 HTTP 会话"""
        self.session = aiohttp.ClientSession()
        
    async def close(self):
        """关闭会话"""
        if self.session:
            await self.session.close()
    
    async def get_orderbook(self, symbol: str) -> Optional[PriceData]:
        """获取订单簿数据"""
        try:
            url = f"{self.base_url}/info"
            payload = {
                "type": "l2Book",
                "coin": symbol.upper()
            }
            
            async with self.session.post(url, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    
                    bids = data.get("bids", [])
                    asks = data.get("asks", [])
                    
                    if bids and asks:
                        bid_price = Decimal(str(bids[0][0]))
                        ask_price = Decimal(str(asks[0][0]))
                        
                        price_data = PriceData(
                            exchange="Hyperliquid",
                            symbol=symbol,
                            bid=bid_price,
                            ask=ask_price,
                            timestamp=datetime.now()
                        )
                        self.prices[symbol] = price_data
                        return price_data
        except Exception as e:
            logger.error(f"Hyperliquid 获取订单簿失败: {e}")
        return None
    
    async def place_order(self, symbol: str, side: str, price: Decimal, 
                         quantity: Decimal) -> Optional[str]:
        """下单"""
        try:
            url = f"{self.base_url}/exchange"
            payload = {
                "action": "placeOrder",
                "coin": symbol.upper(),
                "side": side,  # "Buy" or "Sell"
                "price": str(price),
                "size": str(quantity),
            }
            
            headers = {}
            if self.api_key:
                headers["Authorization"] = self.api_key
            
            async with self.session.post(url, json=payload, headers=headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    order_id = data.get("response", {}).get("data", {}).get("orderId")
                    logger.info(f"Hyperliquid 下单成功: {order_id}")
                    return order_id
        except Exception as e:
            logger.error(f"Hyperliquid 下单失败: {e}")
        return None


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


class ArbitrageBot:
    """套利机器人"""
    
    def __init__(self, symbols: List[str], min_profit_margin: Decimal = Decimal("0.01")):
        self.lighter = LighterClient()
        self.hyperliquid = HyperliquidClient()
        self.symbols = symbols
        self.min_profit_margin = min_profit_margin  # 最小利润率（1%）
        self.opportunities: List[ArbitrageOpportunity] = []
        
    async def init(self):
        """初始化客户端"""
        await self.lighter.init()
        await self.hyperliquid.init()
        
    async def close(self):
        """关闭客户端"""
        await self.lighter.close()
        await self.hyperliquid.close()
    
    async def fetch_prices(self, symbol: str) -> Tuple[Optional[PriceData], Optional[PriceData]]:
        """获取两个交易所的价格"""
        lighter_price = await self.lighter.get_orderbook(symbol)
        hyperliquid_price = await self.hyperliquid.get_orderbook(symbol)
        return lighter_price, hyperliquid_price
    
    def detect_opportunity(self, lighter_price: PriceData, 
                          hyperliquid_price: PriceData) -> Optional[ArbitrageOpportunity]:
        """检测套利机会"""
        symbol = lighter_price.symbol
        
        # 场景1：在 Lighter 买，在 Hyperliquid 卖
        if lighter_price.ask < hyperliquid_price.bid:
            profit_margin = (hyperliquid_price.bid - lighter_price.ask) / lighter_price.ask
            if profit_margin >= self.min_profit_margin:
                return ArbitrageOpportunity(
                    symbol=symbol,
                    buy_exchange="Lighter",
                    sell_exchange="Hyperliquid",
                    buy_price=lighter_price.ask,
                    sell_price=hyperliquid_price.bid,
                    profit_margin=profit_margin,
                    timestamp=datetime.now()
                )
        
        # 场景2：在 Hyperliquid 买，在 Lighter 卖
        if hyperliquid_price.ask < lighter_price.bid:
            profit_margin = (lighter_price.bid - hyperliquid_price.ask) / hyperliquid_price.ask
            if profit_margin >= self.min_profit_margin:
                return ArbitrageOpportunity(
                    symbol=symbol,
                    buy_exchange="Hyperliquid",
                    sell_exchange="Lighter",
                    buy_price=hyperliquid_price.ask,
                    sell_price=lighter_price.bid,
                    profit_margin=profit_margin,
                    timestamp=datetime.now()
                )
        
        return None
    
    async def execute_arbitrage(self, opportunity: ArbitrageOpportunity, 
                               quantity: Decimal) -> bool:
        """执行套利交易"""
        logger.info(f"发现套利机会: {opportunity.symbol}")
        logger.info(f"  买入: {opportunity.buy_exchange} @ {opportunity.buy_price}")
        logger.info(f"  卖出: {opportunity.sell_exchange} @ {opportunity.sell_price}")
        logger.info(f"  利润率: {opportunity.profit_margin * 100:.2f}%")
        
        try:
            # 在买入交易所下买单
            if opportunity.buy_exchange == "Lighter":
                buy_order = await self.lighter.place_order(
                    opportunity.symbol, "BUY", opportunity.buy_price, quantity
                )
            else:
                buy_order = await self.hyperliquid.place_order(
                    opportunity.symbol, "Buy", opportunity.buy_price, quantity
                )
            
            if not buy_order:
                logger.error("买单失败")
                return False
            
            # 等待买单成交（实际应用中需要更复杂的订单管理）
            await asyncio.sleep(1)
            
            # 在卖出交易所下卖单
            if opportunity.sell_exchange == "Lighter":
                sell_order = await self.lighter.place_order(
                    opportunity.symbol, "SELL", opportunity.sell_price, quantity
                )
            else:
                sell_order = await self.hyperliquid.place_order(
                    opportunity.symbol, "Sell", opportunity.sell_price, quantity
                )
            
            if sell_order:
                logger.info("套利交易执行成功")
                self.opportunities.append(opportunity)
                return True
            else:
                logger.error("卖单失败")
                return False
                
        except Exception as e:
            logger.error(f"执行套利失败: {e}")
            return False
    
    async def monitor(self, quantity: Decimal = Decimal("1")):
        """持续监控和执行套利"""
        logger.info(f"开始监控 {len(self.symbols)} 个交易对")
        logger.info(f"最小利润率: {self.min_profit_margin * 100:.2f}%")
        
        try:
            while True:
                for symbol in self.symbols:
                    lighter_price, hyperliquid_price = await self.fetch_prices(symbol)
                    
                    if lighter_price and hyperliquid_price:
                        logger.debug(
                            f"{symbol} - Lighter: {lighter_price.bid}/{lighter_price.ask} "
                            f"Hyperliquid: {hyperliquid_price.bid}/{hyperliquid_price.ask}"
                        )
                        
                        opportunity = self.detect_opportunity(lighter_price, hyperliquid_price)
                        if opportunity:
                            await self.execute_arbitrage(opportunity, quantity)
                
                # 每5秒检查一次
                await asyncio.sleep(5)
                
        except KeyboardInterrupt:
            logger.info("监控已停止")
        except Exception as e:
            logger.error(f"监控过程中出错: {e}")


async def main():
    """主函数"""
    # 配置
    symbols = ["BTC", "ETH"]  # 监控的交易对
    min_profit_margin = Decimal("0.01")  # 最小利润率 1%
    trade_quantity = Decimal("0.1")  # 每笔交易数量
    
    # 创建套利机器人
    bot = ArbitrageBot(
        symbols=symbols,
        min_profit_margin=min_profit_margin
    )
    
    await bot.init()
    
    try:
        # 启动监控
        await bot.monitor(quantity=trade_quantity)
    finally:
        await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
