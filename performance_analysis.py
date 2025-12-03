"""
性能分析和优化建议
"""

import json
from decimal import Decimal
from datetime import datetime, timedelta
from typing import Dict, List
import statistics


class PerformanceAnalyzer:
    """性能分析器"""
    
    def __init__(self, trades: List[Dict]):
        self.trades = trades
    
    def analyze(self) -> Dict:
        """执行完整分析"""
        if not self.trades:
            return {"error": "没有交易数据"}
        
        return {
            "basic_stats": self._basic_stats(),
            "profitability": self._profitability_analysis(),
            "risk_metrics": self._risk_metrics(),
            "recommendations": self._recommendations(),
        }
    
    def _basic_stats(self) -> Dict:
        """基本统计"""
        profits = [t["net_profit"] for t in self.trades]
        quantities = [t["quantity"] for t in self.trades]
        
        return {
            "total_trades": len(self.trades),
            "avg_profit": statistics.mean(profits) if profits else 0,
            "median_profit": statistics.median(profits) if profits else 0,
            "total_profit": sum(profits),
            "avg_trade_size": statistics.mean(quantities) if quantities else 0,
        }
    
    def _profitability_analysis(self) -> Dict:
        """盈利能力分析"""
        profitable = [t for t in self.trades if t["net_profit"] > 0]
        losing = [t for t in self.trades if t["net_profit"] < 0]
        
        profitable_amounts = [t["net_profit"] for t in profitable]
        losing_amounts = [t["net_profit"] for t in losing]
        
        win_rate = len(profitable) / len(self.trades) if self.trades else 0
        
        return {
            "win_rate": f"{win_rate * 100:.1f}%",
            "profitable_trades": len(profitable),
            "losing_trades": len(losing),
            "avg_win": statistics.mean(profitable_amounts) if profitable_amounts else 0,
            "avg_loss": statistics.mean(losing_amounts) if losing_amounts else 0,
            "total_wins": sum(profitable_amounts),
            "total_losses": sum(losing_amounts),
            "profit_factor": sum(profitable_amounts) / abs(sum(losing_amounts)) if losing_amounts and sum(losing_amounts) != 0 else 0,
        }
    
    def _risk_metrics(self) -> Dict:
        """风险指标"""
        profits = [t["net_profit"] for t in self.trades]
        
        if len(profits) < 2:
            return {"error": "数据不足"}
        
        std_dev = statistics.stdev(profits)
        
        # 计算最大回撤
        cumulative = []
        cum_sum = 0
        for p in profits:
            cum_sum += p
            cumulative.append(cum_sum)
        
        peak = max(cumulative) if cumulative else 0
        drawdown = peak - min(cumulative) if cumulative else 0
        
        return {
            "volatility": std_dev,
            "max_single_loss": min(profits),
            "max_single_win": max(profits),
            "max_drawdown": drawdown,
            "sharpe_ratio": self._sharpe_ratio(profits),
        }
    
    def _sharpe_ratio(self, returns: List[float], risk_free_rate: float = 0.02) -> float:
        """计算夏普比率"""
        if len(returns) < 2:
            return 0.0
        
        mean_return = statistics.mean(returns)
        std_dev = statistics.stdev(returns)
        
        if std_dev == 0:
            return 0.0
        
        return (mean_return - risk_free_rate) / std_dev
    
    def _recommendations(self) -> List[str]:
        """优化建议"""
        recommendations = []
        
        stats = self._basic_stats()
        profitability = self._profitability_analysis()
        risk = self._risk_metrics()
        
        # 分析胜率
        try:
            win_rate = float(profitability["win_rate"].strip("%")) / 100
            if win_rate < 0.5:
                recommendations.append("❌ 胜率过低 (<50%)，建议提高最小利润率或改进套利检测逻辑")
            elif win_rate < 0.6:
                recommendations.append("⚠️  胜率一般 (50-60%)，可以优化交易条件")
            else:
                recommendations.append("✓ 胜率良好 (>60%)")
        except:
            pass
        
        # 分析利润因子
        try:
            pf = profitability["profit_factor"]
            if pf > 2:
                recommendations.append("✓ 利润因子优秀 (>2)，策略表现很好")
            elif pf > 1.5:
                recommendations.append("✓ 利润因子良好 (1.5-2)")
            elif pf > 1:
                recommendations.append("⚠️  利润因子一般 (1-1.5)，可以优化")
            else:
                recommendations.append("❌ 利润因子过低 (<1)，策略可能不可行")
        except:
            pass
        
        # 分析交易频率
        if stats["total_trades"] < 10:
            recommendations.append("⚠️  交易次数少，数据不足以做出可靠结论")
        elif stats["total_trades"] > 100:
            recommendations.append("✓ 交易次数充足，统计结果可靠")
        
        # 分析平均利润
        try:
            if stats["avg_profit"] < 1:
                recommendations.append("⚠️  平均利润过小，考虑增加检查频率或监控更多交易对")
            else:
                recommendations.append("✓ 平均利润合理")
        except:
            pass
        
        # 分析风险
        try:
            if risk.get("max_drawdown", 0) > stats.get("total_profit", 0):
                recommendations.append("❌ 最大回撤过大，需要增加风险控制")
            else:
                recommendations.append("✓ 风险控制良好")
        except:
            pass
        
        return recommendations


def generate_report(trades: List[Dict]) -> str:
    """生成性能报告"""
    analyzer = PerformanceAnalyzer(trades)
    analysis = analyzer.analyze()
    
    report = """
╔══════════════════════════════════════════════════════════════════╗
║           Lighter-Hyperliquid 套利程序 - 性能报告              ║
╚══════════════════════════════════════════════════════════════════╝

【基本统计】
"""
    
    if "error" not in analysis.get("basic_stats", {}):
        bs = analysis["basic_stats"]
        report += f"""
  总交易数:        {bs['total_trades']}
  总利润:          ${bs['total_profit']:.2f}
  平均利润/笔:     ${bs['avg_profit']:.2f}
  中位数利润:      ${bs['median_profit']:.2f}
  平均交易规模:    {bs['avg_trade_size']:.4f}
"""
    
    report += "\n【盈利能力】\n"
    if "error" not in analysis.get("profitability", {}):
        prof = analysis["profitability"]
        report += f"""
  胜率:            {prof['win_rate']}
  盈利交易数:      {prof['profitable_trades']}
  亏损交易数:      {prof['losing_trades']}
  平均胜利:        ${prof['avg_win']:.2f}
  平均亏损:        ${prof['avg_loss']:.2f}
  总赢利:          ${prof['total_wins']:.2f}
  总亏损:          ${prof['total_losses']:.2f}
  利润因子:        {prof['profit_factor']:.2f}
"""
    
    report += "\n【风险指标】\n"
    if "error" not in analysis.get("risk_metrics", {}):
        risk = analysis["risk_metrics"]
        report += f"""
  波动率:          {risk.get('volatility', 0):.2f}
  最大单笔亏损:    ${risk['max_single_loss']:.2f}
  最大单笔胜利:    ${risk['max_single_win']:.2f}
  最大回撤:        ${risk['max_drawdown']:.2f}
  夏普比率:        {risk.get('sharpe_ratio', 0):.2f}
"""
    
    report += "\n【优化建议】\n"
    recommendations = analysis.get("recommendations", [])
    for i, rec in enumerate(recommendations, 1):
        report += f"  {i}. {rec}\n"
    
    report += "\n" + "="*64 + "\n"
    
    return report


# 导出
__all__ = [
    "PerformanceAnalyzer",
    "generate_report",
]
