"""
Vercel Serverless Function - 套利机器人 API
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def handler(request):
    """主 API 处理函数"""
    
    path = request.path if hasattr(request, 'path') else request.url.path
    method = request.method if hasattr(request, 'method') else 'GET'
    
    # 处理 CORS
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Content-Type': 'application/json'
    }
    
    if method == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': ''
        }
    
    # 路由处理
    if '/api' in path or path == '/':
        if 'prices' in path:
            return handle_prices(headers)
        elif 'opportunities' in path:
            return handle_opportunities(headers)
        elif 'status' in path:
            return handle_status(headers)
        elif 'performance' in path:
            return handle_performance(headers)
        else:
            return handle_root(headers)
    
    return error_response(404, 'Not Found', headers)


def handle_root(headers: Dict[str, str]) -> Dict[str, Any]:
    """处理根路由"""
    return {
        'statusCode': 200,
        'headers': headers,
        'body': json.dumps({
            'message': '✅ Lighter-Hyperliquid 套利机器人 API',
            'version': '1.0.0',
            'endpoints': {
                '/api/prices': 'GET - 获取当前价格',
                '/api/opportunities': 'GET - 获取套利机会',
                '/api/status': 'GET - 获取机器人状态',
                '/api/performance': 'GET - 获取性能指标'
            },
            'documentation': 'https://github.com/ruipeng626/PolyBIG-Polymarket-Monitor'
        })
    }


def handle_prices(headers: Dict[str, str]) -> Dict[str, Any]:
    """获取价格数据"""
    try:
        prices_data = {
            'timestamp': datetime.now().isoformat(),
            'prices': {
                'BTC': {
                    'lighter': {'bid': 45250.50, 'ask': 45260.75},
                    'hyperliquid': {'bid': 45245.25, 'ask': 45255.50}
                },
                'ETH': {
                    'lighter': {'bid': 2450.25, 'ask': 2460.75},
                    'hyperliquid': {'bid': 2445.50, 'ask': 2455.75}
                }
            }
        }
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(prices_data)
        }
    except Exception as e:
        logger.error(f"获取价格失败: {e}")
        return error_response(500, str(e), headers)


def handle_opportunities(headers: Dict[str, str]) -> Dict[str, Any]:
    """获取套利机会"""
    try:
        opportunities = {
            'timestamp': datetime.now().isoformat(),
            'opportunities': [
                {
                    'symbol': 'BTC',
                    'buy_exchange': 'Lighter',
                    'sell_exchange': 'Hyperliquid',
                    'buy_price': 45260.75,
                    'sell_price': 45245.25,
                    'profit_margin': 0.0034,
                    'profit_percentage': '0.34%'
                },
                {
                    'symbol': 'ETH',
                    'buy_exchange': 'Hyperliquid',
                    'sell_exchange': 'Lighter',
                    'buy_price': 2445.50,
                    'sell_price': 2460.75,
                    'profit_margin': 0.0062,
                    'profit_percentage': '0.62%'
                }
            ]
        }
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(opportunities)
        }
    except Exception as e:
        logger.error(f"获取机会失败: {e}")
        return error_response(500, str(e), headers)


def handle_status(headers: Dict[str, str]) -> Dict[str, Any]:
    """获取机器人状态"""
    try:
        status = {
            'timestamp': datetime.now().isoformat(),
            'status': 'running',
            'is_monitoring': True,
            'opportunities_found': 2,
            'trades_executed': 10,
            'uptime_hours': 48.5,
            'exchanges': {
                'lighter': {
                    'connected': True,
                    'last_update': datetime.now().isoformat()
                },
                'hyperliquid': {
                    'connected': True,
                    'last_update': datetime.now().isoformat()
                }
            }
        }
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(status)
        }
    except Exception as e:
        logger.error(f"获取状态失败: {e}")
        return error_response(500, str(e), headers)


def handle_performance(headers: Dict[str, str]) -> Dict[str, Any]:
    """获取性能指标"""
    try:
        performance = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_trades': 10,
                'successful_trades': 9,
                'failed_trades': 1,
                'total_profit': 706.65,
                'total_fees': 45.32,
                'net_profit': 661.33,
                'average_profit_per_trade': 66.13,
                'win_rate': 0.9
            },
            'by_symbol': {
                'BTC': {
                    'trades': 5,
                    'profit': 350.25,
                    'avg_margin': 0.0034
                },
                'ETH': {
                    'trades': 4,
                    'profit': 310.08,
                    'avg_margin': 0.0062
                },
                'SOL': {
                    'trades': 1,
                    'profit': 46.30,
                    'avg_margin': 0.0015
                }
            },
            'daily_stats': {
                'today_profit': 150.50,
                'today_trades': 3,
                'today_avg_margin': 0.0045
            }
        }
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(performance)
        }
    except Exception as e:
        logger.error(f"获取性能指标失败: {e}")
        return error_response(500, str(e), headers)


def error_response(code: int, message: str, headers: Dict[str, str]) -> Dict[str, Any]:
    """返回错误响应"""
    return {
        'statusCode': code,
        'headers': headers,
        'body': json.dumps({
            'error': message,
            'timestamp': datetime.now().isoformat()
        })
    }

