"""
测试 SOCKS5 代理连接
"""

import asyncio
import aiohttp
from aiohttp_socks import SocksConnector
import logging

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 代理配置
PROXY_HOST = "113.154.66.154"
PROXY_PORT = 1080
PROXY_URL = f"socks5://{PROXY_HOST}:{PROXY_PORT}"

# 测试 URL
TEST_URLS = [
    "https://api.lighter.ai/",
    "https://api.hyperliquid.xyz/",
    "https://www.google.com",
    "https://httpbin.org/ip"
]


async def test_without_proxy():
    """不使用代理测试"""
    logger.info("=" * 60)
    logger.info("【不使用代理的测试】")
    logger.info("=" * 60)
    
    async with aiohttp.ClientSession() as session:
        for url in TEST_URLS:
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status == 200:
                        logger.info(f"✅ {url} - 状态码: {resp.status}")
                        text = await resp.text()
                        logger.info(f"   响应长度: {len(text)} 字节")
                    else:
                        logger.info(f"⚠️  {url} - 状态码: {resp.status}")
            except Exception as e:
                logger.error(f"❌ {url} - 错误: {type(e).__name__}: {e}")


async def test_with_proxy():
    """使用 SOCKS5 代理测试"""
    logger.info("=" * 60)
    logger.info("【使用 SOCKS5 代理的测试】")
    logger.info(f"代理地址: {PROXY_URL}")
    logger.info("=" * 60)
    
    try:
        connector = SocksConnector.from_url(PROXY_URL)
        logger.info("✅ 代理连接器创建成功")
    except Exception as e:
        logger.error(f"❌ 代理连接器创建失败: {e}")
        return
    
    async with aiohttp.ClientSession(connector=connector) as session:
        for url in TEST_URLS:
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        logger.info(f"✅ {url} - 状态码: {resp.status}")
                        text = await resp.text()
                        logger.info(f"   响应长度: {len(text)} 字节")
                    else:
                        logger.info(f"⚠️  {url} - 状态码: {resp.status}")
            except asyncio.TimeoutError:
                logger.error(f"❌ {url} - 连接超时")
            except Exception as e:
                logger.error(f"❌ {url} - 错误: {type(e).__name__}: {e}")


async def test_api_accessibility():
    """测试 API 的具体可访问性"""
    logger.info("=" * 60)
    logger.info("【测试 API 端点可访问性】")
    logger.info("=" * 60)
    
    api_tests = [
        ("Lighter API - /v1/orderbook", "https://api.lighter.ai/v1/orderbook?symbol=BTC"),
        ("Hyperliquid API - /info", "https://api.hyperliquid.xyz/info"),
    ]
    
    try:
        connector = SocksConnector.from_url(PROXY_URL)
    except Exception as e:
        logger.error(f"代理连接器创建失败: {e}")
        return
    
    async with aiohttp.ClientSession(connector=connector) as session:
        for name, url in api_tests:
            try:
                logger.info(f"\n测试: {name}")
                logger.info(f"URL: {url}")
                
                if "hyperliquid" in url:
                    # Hyperliquid 需要 POST 请求
                    payload = {"type": "l2Book", "coin": "BTC"}
                    async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                        logger.info(f"状态码: {resp.status}")
                        if resp.status == 200:
                            logger.info("✅ API 可访问")
                        else:
                            logger.warning(f"⚠️  返回状态码: {resp.status}")
                else:
                    # Lighter 使用 GET 请求
                    async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                        logger.info(f"状态码: {resp.status}")
                        if resp.status == 200:
                            logger.info("✅ API 可访问")
                        else:
                            logger.warning(f"⚠️  返回状态码: {resp.status}")
                            
            except asyncio.TimeoutError:
                logger.error(f"❌ 连接超时")
            except Exception as e:
                logger.error(f"❌ 错误: {type(e).__name__}: {e}")


async def main():
    """主函数"""
    logger.info("\n🚀 开始代理测试...\n")
    
    # 测试不使用代理
    await test_without_proxy()
    
    logger.info("\n")
    
    # 测试使用代理
    await test_with_proxy()
    
    logger.info("\n")
    
    # 测试 API 端点
    await test_api_accessibility()
    
    logger.info("\n✅ 测试完成\n")


if __name__ == "__main__":
    asyncio.run(main())
