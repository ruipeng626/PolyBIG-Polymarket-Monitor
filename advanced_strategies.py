"""
高级套利策略
包含更复杂的套利检测和执行逻辑
"""

import asyncio
import logging
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class TradeConfig:
    """交易配置"""
    max_position_size: Decimal = Decimal("100")  # 最大头寸
    max_daily_loss: Decimal = Decimal("1000")     # 最大日损失
    slippage_tolerance: Decimal = Decimal("0.001") # 滑点容差 0.1%
    fee_rate: Decimal = Decimal("0.001")          # 手续费率 0.1%


@dataclass
class TradeStats:
    """交易统计"""
    total_trades: int = 0
    successful_trades: int = 0
    failed_trades: int = 0
    total_profit: Decimal = Decimal("0")
    total_loss: Decimal = Decimal("0")
    daily_profit: Decimal = Decimal("0")
    daily_loss: Decimal = Decimal("0")
    last_reset: datetime = field(default_factory=datetime.now)
    
    @property
    def win_rate(self) -> Decimal:
        if self.total_trades == 0:
            return Decimal("0")
        return Decimal(self.successful_trades) / Decimal(self.total_trades)
    
    @property
    def profit_factor(self) -> Decimal:
        if self.total_loss == 0:
            return Decimal("0")
        return self.total_profit / self.total_loss


class AdvancedArbitrageStrategy:
    """高级套利策略"""
    
    def __init__(self, config: TradeConfig = TradeConfig()):
        self.config = config
        self.stats = TradeStats()
        self.price_history: Dict[str, List[Tuple[datetime, Decimal]]] = {}
        self.spread_history: Dict[str, List[Tuple[datetime, Decimal]]] = {}
        
    def calculate_fees(self, buy_price: Decimal, sell_price: Decimal, 
                      quantity: Decimal) -> Decimal:
        """计算手续费"""
        buy_fee = buy_price * quantity * self.config.fee_rate
        sell_fee = sell_price * quantity * self.config.fee_rate
        return buy_fee + sell_fee
    
    def calculate_net_profit(self, buy_price: Decimal, sell_price: Decimal,
                            quantity: Decimal) -> Tuple[Decimal, Decimal]:
        """计算净利润（扣除手续费）"""
        gross_profit = (sell_price - buy_price) * quantity
        fees = self.calculate_fees(buy_price, sell_price, quantity)
        net_profit = gross_profit - fees
        return net_profit, fees
    
    def check_risk(self, quantity: Decimal, net_profit: Decimal) -> bool:
        """检查风险"""
        # 检查头寸大小
        if quantity > self.config.max_position_size:
            logger.warning(f"头寸过大: {quantity}")
            return False
        
        # 检查日损失限制
        if net_profit < 0 and (self.stats.daily_loss + abs(net_profit)) > self.config.max_daily_loss:
            logger.warning(f"日损失超限: {self.stats.daily_loss + abs(net_profit)}")
            return False
        
        # 检查最小利润
        if net_profit < Decimal("0.001"):
            logger.debug(f"利润过小: {net_profit}")
            return False
        
        return True
    
    def record_trade(self, success: bool, profit: Decimal):
        """记录交易"""
        self.stats.total_trades += 1
        
        if success:
            self.stats.successful_trades += 1
            if profit > 0:
                self.stats.total_profit += profit
                self.stats.daily_profit += profit
            else:
                self.stats.total_loss += abs(profit)
                self.stats.daily_loss += abs(profit)
        else:
            self.stats.failed_trades += 1
    
    def reset_daily_stats(self):
        """重置每日统计"""
        if datetime.now().date() > self.stats.last_reset.date():
            self.stats.daily_profit = Decimal("0")
            self.stats.daily_loss = Decimal("0")
            self.stats.last_reset = datetime.now()
            logger.info("每日统计已重置")
    
    def get_stats_summary(self) -> str:
        """获取统计摘要"""
        return f"""
交易统计:
  总交易数: {self.stats.total_trades}
  成功交易: {self.stats.successful_trades}
  失败交易: {self.stats.failed_trades}
  胜率: {self.stats.win_rate * 100:.2f}%
  总利润: ${self.stats.total_profit:.2f}
  总损失: ${self.stats.total_loss:.2f}
  盈利因子: {self.stats.profit_factor:.2f}
  每日利润: ${self.stats.daily_profit:.2f}
  每日损失: ${self.stats.daily_loss:.2f}
        """


class TriangularArbitrage:
    """三角套利"""
    
    def __init__(self, strategy: AdvancedArbitrageStrategy):
        self.strategy = strategy
    
    async def find_opportunity(self, prices: Dict[str, Dict[str, Decimal]]) -> Optional[Dict]:
        """
        寻找三角套利机会
        例: BTC -> ETH -> USDT -> BTC
        """
        # 简化示例：需要根据实际交易对调整
        symbols = ["BTC", "ETH", "USDT"]
        
        if not all(s in prices for s in symbols):
            return None
        
        # 检查循环套利机会
        # BTC/USDT -> ETH/USDT -> BTC/ETH
        btc_usd = prices["BTC"]["USDT"]
        eth_usd = prices["ETH"]["USDT"]
        btc_eth = prices["BTC"]["ETH"]
        
        # 直接交易 vs 间接交易
        direct = 1 / btc_eth  # BTC to ETH 直接
        indirect = eth_usd / btc_usd  # BTC to ETH 间接
        
        profit_rate = (indirect - direct) / direct
        
        if profit_rate > Decimal("0.001"):  # 0.1% 利润
            return {
                "type": "triangular",
                "symbols": symbols,
                "profit_rate": profit_rate,
                "path": "BTC -> ETH -> USDT -> BTC"
            }
        
        return None


class StatisticalArbitrage:
    """统计套利"""
    
    def __init__(self, strategy: AdvancedArbitrageStrategy, window_size: int = 20):
        self.strategy = strategy
        self.window_size = window_size
        self.spreads: Dict[str, List[Decimal]] = {}
    
    def update_spread(self, symbol: str, spread: Decimal):
        """更新价差"""
        if symbol not in self.spreads:
            self.spreads[symbol] = []
        
        self.spreads[symbol].append(spread)
        
        # 仅保持窗口大小的数据
        if len(self.spreads[symbol]) > self.window_size:
            self.spreads[symbol].pop(0)
    
    def get_mean_spread(self, symbol: str) -> Optional[Decimal]:
        """获取平均价差"""
        if symbol not in self.spreads or not self.spreads[symbol]:
            return None
        
        total = sum(self.spreads[symbol])
        return total / Decimal(len(self.spreads[symbol]))
    
    def get_std_dev(self, symbol: str) -> Optional[Decimal]:
        """获取标准差"""
        if symbol not in self.spreads or not self.spreads[symbol]:
            return None
        
        mean = self.get_mean_spread(symbol)
        if mean is None:
            return None
        
        variance = sum((x - mean) ** 2 for x in self.spreads[symbol]) / Decimal(len(self.spreads[symbol]))
        return variance.sqrt()
    
    def detect_anomaly(self, symbol: str, current_spread: Decimal, 
                      threshold_std: Decimal = Decimal("2")) -> bool:
        """检测价差异常（Z-score）"""
        mean = self.get_mean_spread(symbol)
        std_dev = self.get_std_dev(symbol)
        
        if mean is None or std_dev is None:
            return False
        
        if std_dev == 0:
            return False
        
        z_score = abs(current_spread - mean) / std_dev
        return z_score > threshold_std


class DynamicPricingArbitrage:
    """动态定价套利"""
    
    def __init__(self, strategy: AdvancedArbitrageStrategy):
        self.strategy = strategy
        self.volatility_history: Dict[str, List[Decimal]] = {}
    
    def calculate_volatility(self, symbol: str, prices: List[Decimal]) -> Decimal:
        """计算波动率"""
        if len(prices) < 2:
            return Decimal("0")
        
        mean = sum(prices) / Decimal(len(prices))
        variance = sum((p - mean) ** 2 for p in prices) / Decimal(len(prices))
        return variance.sqrt()
    
    def adjust_profit_threshold(self, symbol: str, volatility: Decimal) -> Decimal:
        """根据波动率调整利润阈值"""
        # 高波动率时要求更高的利润
        base_threshold = Decimal("0.001")
        adjusted = base_threshold * (Decimal("1") + volatility)
        return adjusted


# 导出
__all__ = [
    "TradeConfig",
    "TradeStats",
    "AdvancedArbitrageStrategy",
    "TriangularArbitrage",
    "StatisticalArbitrage",
    "DynamicPricingArbitrage",
]
