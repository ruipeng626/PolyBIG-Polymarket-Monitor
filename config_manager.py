"""
套利机器人配置管理
"""

import os
import json
from decimal import Decimal
from typing import Optional
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class ExchangeConfig:
    """交易所配置"""
    name: str
    api_key: str
    api_secret: Optional[str] = None
    private_key: Optional[str] = None
    base_url: str = ""
    enabled: bool = True


@dataclass
class SymbolConfig:
    """交易对配置"""
    symbol: str
    min_profit_margin: Decimal = Decimal("0.01")  # 1%
    trade_quantity: Decimal = Decimal("1")
    max_position: Decimal = Decimal("100")
    enabled: bool = True


@dataclass
class BotConfig:
    """机器人配置"""
    exchanges: list
    symbols: list
    check_interval: int = 5  # 秒
    max_daily_loss: Decimal = Decimal("1000")
    slippage_tolerance: Decimal = Decimal("0.001")
    fee_rate: Decimal = Decimal("0.001")
    enabled: bool = True


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config: Optional[BotConfig] = None
        
    def load_config(self) -> BotConfig:
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    
                # 解析交易所配置
                exchanges = [
                    ExchangeConfig(**exc) for exc in data.get("exchanges", [])
                ]
                
                # 解析交易对配置
                symbols = [
                    SymbolConfig(
                        symbol=sym["symbol"],
                        min_profit_margin=Decimal(sym.get("min_profit_margin", "0.01")),
                        trade_quantity=Decimal(sym.get("trade_quantity", "1")),
                        max_position=Decimal(sym.get("max_position", "100")),
                        enabled=sym.get("enabled", True)
                    )
                    for sym in data.get("symbols", [])
                ]
                
                self.config = BotConfig(
                    exchanges=exchanges,
                    symbols=symbols,
                    check_interval=data.get("check_interval", 5),
                    max_daily_loss=Decimal(data.get("max_daily_loss", "1000")),
                    slippage_tolerance=Decimal(data.get("slippage_tolerance", "0.001")),
                    fee_rate=Decimal(data.get("fee_rate", "0.001")),
                    enabled=data.get("enabled", True)
                )
                
                logger.info(f"配置加载成功: {self.config_file}")
                return self.config
            else:
                logger.warning(f"配置文件不存在: {self.config_file}")
                return self._default_config()
                
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            return self._default_config()
    
    def save_config(self, config: BotConfig) -> bool:
        """保存配置"""
        try:
            data = {
                "exchanges": [asdict(e) for e in config.exchanges],
                "symbols": [asdict(s) for s in config.symbols],
                "check_interval": config.check_interval,
                "max_daily_loss": str(config.max_daily_loss),
                "slippage_tolerance": str(config.slippage_tolerance),
                "fee_rate": str(config.fee_rate),
                "enabled": config.enabled,
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"配置保存成功: {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
            return False
    
    def _default_config(self) -> BotConfig:
        """默认配置"""
        return BotConfig(
            exchanges=[
                ExchangeConfig(name="lighter", api_key=""),
                ExchangeConfig(name="hyperliquid", api_key=""),
            ],
            symbols=[
                SymbolConfig(symbol="BTC", min_profit_margin=Decimal("0.01")),
                SymbolConfig(symbol="ETH", min_profit_margin=Decimal("0.01")),
            ],
            check_interval=5,
            max_daily_loss=Decimal("1000"),
            slippage_tolerance=Decimal("0.001"),
            fee_rate=Decimal("0.001"),
            enabled=True
        )


# 导出
__all__ = [
    "ExchangeConfig",
    "SymbolConfig",
    "BotConfig",
    "ConfigManager",
]
