.PHONY: help install setup test run run-basic run-full clean logs

help:
	@echo "Lighter-Hyperliquid 套利程序 - 可用命令:"
	@echo ""
	@echo "  make install      - 安装依赖"
	@echo "  make setup        - 创建虚拟环境和依赖安装"
	@echo "  make test         - 运行单元测试"
	@echo "  make examples     - 运行使用示例"
	@echo "  make run          - 运行完整版本"
	@echo "  make run-basic    - 运行基础版本"
	@echo "  make run-full     - 运行完整集成版本"
	@echo "  make clean        - 清理临时文件"
	@echo "  make logs         - 查看日志"
	@echo ""

install:
	pip install -r requirements.txt

setup:
	python3 -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	@echo ""
	@echo "✓ 设置完成!"
	@echo "激活虚拟环境: source venv/bin/activate"
	@echo "复制 .env 文件: cp .env.example .env"
	@echo "复制配置文件: cp config.json.example config.json"

test:
	python -m pytest test_arbitrage.py -v || python test_arbitrage.py

examples:
	python examples.py

run: run-full

run-basic:
	python arbitrage_bot.py

run-full:
	python integrated_bot.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build dist .pytest_cache .coverage

logs:
	tail -f logs/arbitrage_*.log

.DEFAULT_GOAL := help
