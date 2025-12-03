"""
单元测试 - 测试套利机器人的各个模块
"""

import unittest
from decimal import Decimal
from datetime import datetime
from unittest.mock import Mock, patch, AsyncMock

from arbitrage_bot import PriceData, ArbitrageBot, ArbitrageOpportunity
from advanced_strategies import AdvancedArbitrageStrategy, TradeConfig
from config_manager import ExchangeConfig, SymbolConfig, BotConfig


class TestPriceData(unittest.TestCase):
    """测试价格数据"""
    
    def test_mid_price_calculation(self):
        """测试中间价格计算"""
        price = PriceData(
            exchange="Lighter",
            symbol="BTC",
            bid=Decimal("42000"),
            ask=Decimal("42100"),
            timestamp=datetime.now()
        )
        
        expected_mid = Decimal("42050")
        self.assertEqual(price.mid_price, expected_mid)


class TestAdvancedArbitrageStrategy(unittest.TestCase):
    """测试高级套利策略"""
    
    def setUp(self):
        """设置测试环境"""
        self.config = TradeConfig(
            max_position_size=Decimal("100"),
            max_daily_loss=Decimal("1000"),
            fee_rate=Decimal("0.001")
        )
        self.strategy = AdvancedArbitrageStrategy(self.config)
    
    def test_fee_calculation(self):
        """测试手续费计算"""
        buy_price = Decimal("42000")
        sell_price = Decimal("42100")
        quantity = Decimal("1")
        
        fees = self.strategy.calculate_fees(buy_price, sell_price, quantity)
        
        # 买单手续费 + 卖单手续费
        expected_fees = buy_price * quantity * Decimal("0.001") + sell_price * quantity * Decimal("0.001")
        self.assertEqual(fees, expected_fees)
    
    def test_net_profit_calculation(self):
        """测试净利润计算"""
        buy_price = Decimal("42000")
        sell_price = Decimal("42100")
        quantity = Decimal("1")
        
        net_profit, fees = self.strategy.calculate_net_profit(
            buy_price, sell_price, quantity
        )
        
        gross_profit = (sell_price - buy_price) * quantity
        expected_net = gross_profit - fees
        
        self.assertEqual(net_profit, expected_net)
        self.assertGreater(net_profit, Decimal("0"))
    
    def test_risk_check_position_size(self):
        """测试头寸大小风险检查"""
        # 头寸过大
        large_quantity = Decimal("1000")
        risk_ok = self.strategy.check_risk(large_quantity, Decimal("100"))
        self.assertFalse(risk_ok)
        
        # 头寸正常
        normal_quantity = Decimal("10")
        risk_ok = self.strategy.check_risk(normal_quantity, Decimal("100"))
        self.assertTrue(risk_ok)
    
    def test_trade_recording(self):
        """测试交易记录"""
        self.strategy.record_trade(True, Decimal("50"))
        
        self.assertEqual(self.strategy.stats.total_trades, 1)
        self.assertEqual(self.strategy.stats.successful_trades, 1)
        self.assertEqual(self.strategy.stats.total_profit, Decimal("50"))


class TestArbitrageOpportunity(unittest.TestCase):
    """测试套利机会"""
    
    def test_opportunity_creation(self):
        """测试套利机会创建"""
        opp = ArbitrageOpportunity(
            symbol="BTC",
            buy_exchange="Lighter",
            sell_exchange="Hyperliquid",
            buy_price=Decimal("42000"),
            sell_price=Decimal("42100"),
            profit_margin=Decimal("0.00238"),
            timestamp=datetime.now()
        )
        
        self.assertEqual(opp.symbol, "BTC")
        self.assertEqual(opp.profit_margin, Decimal("0.00238"))


class TestConfigManager(unittest.TestCase):
    """测试配置管理"""
    
    def test_symbol_config_creation(self):
        """测试交易对配置创建"""
        config = SymbolConfig(
            symbol="BTC",
            min_profit_margin=Decimal("0.01"),
            trade_quantity=Decimal("0.1"),
            max_position=Decimal("10")
        )
        
        self.assertEqual(config.symbol, "BTC")
        self.assertEqual(config.min_profit_margin, Decimal("0.01"))
        self.assertTrue(config.enabled)
    
    def test_exchange_config_creation(self):
        """测试交易所配置创建"""
        config = ExchangeConfig(
            name="lighter",
            api_key="test_key"
        )
        
        self.assertEqual(config.name, "lighter")
        self.assertEqual(config.api_key, "test_key")
        self.assertTrue(config.enabled)


class TestArbitrageDetection(unittest.TestCase):
    """测试套利检测"""
    
    def test_arbitrage_opportunity_detection_buy_low_sell_high(self):
        """测试检测买低卖高的机会"""
        bot = ArbitrageBot(
            symbols=["BTC"],
            min_profit_margin=Decimal("0.001")
        )
        
        lighter_price = PriceData(
            exchange="Lighter",
            symbol="BTC",
            bid=Decimal("42000"),
            ask=Decimal("42010"),  # 问价较低
            timestamp=datetime.now()
        )
        
        hyperliquid_price = PriceData(
            exchange="Hyperliquid",
            symbol="BTC",
            bid=Decimal("42100"),  # 买价较高
            ask=Decimal("42110"),
            timestamp=datetime.now()
        )
        
        opportunity = bot.detect_opportunity(lighter_price, hyperliquid_price)
        
        # 应该检测到机会：在 Lighter 买（42010），在 Hyperliquid 卖（42100）
        self.assertIsNotNone(opportunity)
        self.assertEqual(opportunity.buy_exchange, "Lighter")
        self.assertEqual(opportunity.sell_exchange, "Hyperliquid")
    
    def test_no_arbitrage_opportunity_small_spread(self):
        """测试价差太小时不检测"""
        bot = ArbitrageBot(
            symbols=["BTC"],
            min_profit_margin=Decimal("0.01")  # 最小 1%
        )
        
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
            bid=Decimal("42015"),  # 价差太小
            ask=Decimal("42025"),
            timestamp=datetime.now()
        )
        
        opportunity = bot.detect_opportunity(lighter_price, hyperliquid_price)
        
        # 价差不足 1%，不应该检测到机会
        self.assertIsNone(opportunity)


if __name__ == "__main__":
    unittest.main()
