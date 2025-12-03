"""
监控和数据库模块
用于存储交易历史和性能指标
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict
from decimal import Decimal
import sqlite3

logger = logging.getLogger(__name__)


class TradeDatabase:
    """交易历史数据库"""
    
    def __init__(self, db_path: str = "trades.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 创建交易表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    symbol TEXT NOT NULL,
                    buy_exchange TEXT NOT NULL,
                    sell_exchange TEXT NOT NULL,
                    buy_price REAL NOT NULL,
                    sell_price REAL NOT NULL,
                    quantity REAL NOT NULL,
                    fees REAL NOT NULL,
                    gross_profit REAL NOT NULL,
                    net_profit REAL NOT NULL,
                    status TEXT NOT NULL,
                    notes TEXT
                )
            """)
            
            # 创建日志表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL
                )
            """)
            
            conn.commit()
            conn.close()
            
            logger.info(f"数据库初始化成功: {self.db_path}")
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
    
    def record_trade(self, trade_data: Dict) -> bool:
        """记录交易"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO trades (
                    timestamp, symbol, buy_exchange, sell_exchange,
                    buy_price, sell_price, quantity, fees, gross_profit,
                    net_profit, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trade_data.get("timestamp", datetime.now().isoformat()),
                trade_data["symbol"],
                trade_data["buy_exchange"],
                trade_data["sell_exchange"],
                float(trade_data["buy_price"]),
                float(trade_data["sell_price"]),
                float(trade_data["quantity"]),
                float(trade_data.get("fees", 0)),
                float(trade_data.get("gross_profit", 0)),
                float(trade_data.get("net_profit", 0)),
                trade_data.get("status", "completed"),
                trade_data.get("notes", "")
            ))
            
            conn.commit()
            conn.close()
            
            return True
        except Exception as e:
            logger.error(f"记录交易失败: {e}")
            return False
    
    def get_trades(self, symbol: Optional[str] = None, 
                   limit: int = 100) -> List[Dict]:
        """获取交易历史"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if symbol:
                cursor.execute("""
                    SELECT * FROM trades WHERE symbol = ? 
                    ORDER BY timestamp DESC LIMIT ?
                """, (symbol, limit))
            else:
                cursor.execute("""
                    SELECT * FROM trades 
                    ORDER BY timestamp DESC LIMIT ?
                """, (limit,))
            
            columns = [description[0] for description in cursor.description]
            trades = []
            for row in cursor.fetchall():
                trades.append(dict(zip(columns, row)))
            
            conn.close()
            return trades
        except Exception as e:
            logger.error(f"获取交易历史失败: {e}")
            return []
    
    def get_stats(self, symbol: Optional[str] = None) -> Dict:
        """获取统计数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if symbol:
                query = "WHERE symbol = ?"
                params = (symbol,)
            else:
                query = ""
                params = ()
            
            # 总利润
            cursor.execute(f"SELECT SUM(net_profit) FROM trades {query}", params)
            total_profit = cursor.fetchone()[0] or 0
            
            # 交易数
            cursor.execute(f"SELECT COUNT(*) FROM trades {query}", params)
            trade_count = cursor.fetchone()[0] or 0
            
            # 盈利交易数
            cursor.execute(f"SELECT COUNT(*) FROM trades WHERE net_profit > 0 {query}", params)
            profit_count = cursor.fetchone()[0] or 0
            
            # 最大单笔利润
            cursor.execute(f"SELECT MAX(net_profit) FROM trades {query}", params)
            max_profit = cursor.fetchone()[0] or 0
            
            # 最大单笔亏损
            cursor.execute(f"SELECT MIN(net_profit) FROM trades {query}", params)
            max_loss = cursor.fetchone()[0] or 0
            
            conn.close()
            
            win_rate = (profit_count / trade_count * 100) if trade_count > 0 else 0
            
            return {
                "total_profit": total_profit,
                "trade_count": trade_count,
                "profit_count": profit_count,
                "win_rate": win_rate,
                "max_profit": max_profit,
                "max_loss": max_loss,
                "avg_profit": total_profit / trade_count if trade_count > 0 else 0
            }
        except Exception as e:
            logger.error(f"获取统计数据失败: {e}")
            return {}


class PerformanceMonitor:
    """性能监控"""
    
    def __init__(self, db: TradeDatabase):
        self.db = db
    
    def get_daily_stats(self, symbol: Optional[str] = None) -> Dict:
        """获取每日统计"""
        stats = self.db.get_stats(symbol)
        return stats
    
    def get_sharpe_ratio(self, symbol: Optional[str] = None, 
                        risk_free_rate: float = 0.02) -> float:
        """计算夏普比率"""
        trades = self.db.get_trades(symbol)
        
        if len(trades) < 2:
            return 0.0
        
        profits = [t["net_profit"] for t in trades]
        
        # 计算平均收益
        mean_return = sum(profits) / len(profits)
        
        # 计算标准差
        variance = sum((x - mean_return) ** 2 for x in profits) / len(profits)
        std_dev = variance ** 0.5
        
        if std_dev == 0:
            return 0.0
        
        # 夏普比率 = (平均收益 - 无风险收益率) / 标准差
        sharpe_ratio = (mean_return - risk_free_rate) / std_dev
        
        return sharpe_ratio
    
    def get_max_drawdown(self, symbol: Optional[str] = None) -> float:
        """计算最大回撤"""
        trades = self.db.get_trades(symbol)
        
        if not trades:
            return 0.0
        
        cumulative_profit = 0
        peak = 0
        max_drawdown = 0
        
        for trade in reversed(trades):  # 从最早的交易开始
            cumulative_profit += trade["net_profit"]
            
            if cumulative_profit > peak:
                peak = cumulative_profit
            
            drawdown = peak - cumulative_profit
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        return max_drawdown


# 导出
__all__ = [
    "TradeDatabase",
    "PerformanceMonitor",
]
