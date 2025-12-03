#!/bin/bash

# Lighter-Hyperliquid 套利程序 - 快速启动脚本

echo "================================"
echo "Lighter-Hyperliquid 套利程序"
echo "================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装"
    exit 1
fi

echo "✓ Python3 已安装"

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

echo "✓ 虚拟环境已激活"

# 安装依赖
if [ ! -f "venv/installed" ]; then
    echo "📥 安装依赖..."
    pip install --upgrade pip
    pip install -r requirements.txt
    touch venv/installed
fi

echo "✓ 依赖已安装"

# 检查配置文件
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  .env 文件不存在"
    echo "📋 创建 .env 文件..."
    cp .env.example .env
    echo "请编辑 .env 文件，填入你的 API 密钥"
    echo ""
fi

if [ ! -f "config.json" ]; then
    echo "⚠️  config.json 文件不存在"
    echo "📋 创建 config.json 文件..."
    cp config.json.example config.json
    echo "可选：编辑 config.json 文件调整交易参数"
    echo ""
fi

# 运行测试
echo ""
echo "🧪 运行单元测试..."
python3 -m pytest test_arbitrage.py -v 2>/dev/null || python3 test_arbitrage.py

echo ""
echo "================================"
echo "启动选项:"
echo "================================"
echo "1. 基础版本: python arbitrage_bot.py"
echo "2. 完整版本: python integrated_bot.py"
echo ""
echo "按 Enter 运行完整版本或输入 'exit' 退出..."
read -r choice

if [ "$choice" != "exit" ]; then
    echo ""
    echo "🚀 启动完整套利机器人..."
    echo "================================"
    python3 integrated_bot.py
else
    echo "👋 再见"
fi
