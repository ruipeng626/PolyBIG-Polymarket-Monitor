"""
日志配置模块
"""

import logging
import logging.handlers
from pathlib import Path
from datetime import datetime


def setup_logging(log_dir: str = "logs", log_level: int = logging.INFO) -> logging.Logger:
    """
    设置日志系统
    
    Args:
        log_dir: 日志目录
        log_level: 日志级别
    
    Returns:
        Logger 实例
    """
    # 创建日志目录
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)
    
    # 创建主 logger
    logger = logging.getLogger("arbitrage")
    logger.setLevel(log_level)
    
    # 日志格式
    log_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(log_format)
    logger.addHandler(console_handler)
    
    # 文件处理器（每日轮转）
    log_file = log_path / f"arbitrage_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.handlers.RotatingFileHandler(
        str(log_file),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=10
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    logger.addHandler(file_handler)
    
    # 错误日志处理器
    error_log_file = log_path / f"arbitrage_error_{datetime.now().strftime('%Y%m%d')}.log"
    error_handler = logging.FileHandler(str(error_log_file))
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(log_format)
    logger.addHandler(error_handler)
    
    return logger


# 导出
__all__ = ["setup_logging"]
