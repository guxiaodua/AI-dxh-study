'''
日志工具
基于 Python logging，提供统一的日志格式和多输出目标（控制台 + 文件）
'''
import os
import logging
from logging.handlers import RotatingFileHandler

from utils.path_tool import get_abs_path

# 已创建的 logger 缓存
_loggers: dict = {}

# 默认日志格式
_DEFAULT_FMT = '%(asctime)s | %(levelname)-8s | %(filename)s:%(lineno)d | %(message)s'
_DEFAULT_DATEFMT = '%Y-%m-%d %H:%M:%S'


def get_logger(name: str = 'app') -> logging.Logger:
    '''
    获取 logger 实例，同名返回同一实例
    首次获取时自动配置：控制台输出 + 文件输出（保存到项目根目录 logs/ 下）
    Args:
        name: logger 名称，同时作为日志文件名（{name}.log）
    Returns:
        配置好的 logging.Logger 实例
    '''
    if name in _loggers:
        return _loggers[name]

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(fmt=_DEFAULT_FMT, datefmt=_DEFAULT_DATEFMT)

    # ---- 控制台输出 ----
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ---- 文件输出 ----
    log_dir = get_abs_path('logs')
    os.makedirs(log_dir, exist_ok=True)

    file_handler = RotatingFileHandler(
        filename=os.path.join(log_dir, f'{name}.log'),
        maxBytes=10 * 1024 * 1024,   # 单文件最大 10MB
        backupCount=5,                # 保留 5 个历史文件
        encoding='utf-8',
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    _loggers[name] = logger
    return logger


def set_logger(
    name: str = 'app',
    level: int = None,
    fmt: str = None,
    datefmt: str = None,
    max_bytes: int = None,
    backup_count: int = None,
):
    '''
    修改已有 logger 的配置（级别、格式、轮转策略）
    如果 logger 尚未创建，会先调用 get_logger 创建
    Args:
        name: logger 名称
        level: 日志级别（logging.DEBUG / INFO / WARNING / ERROR）
        fmt: 日志格式字符串
        datefmt: 时间格式字符串
        max_bytes: 单个日志文件最大字节数
        backup_count: 保留的历史日志文件数量
    '''
    logger = _loggers.get(name) or get_logger(name)

    if level is not None:
        logger.setLevel(level)
        for handler in logger.handlers:
            handler.setLevel(level)

    if fmt is not None or datefmt is not None:
        formatter = logging.Formatter(
            fmt=fmt or _DEFAULT_FMT,
            datefmt=datefmt or _DEFAULT_DATEFMT,
        )
        for handler in logger.handlers:
            handler.setFormatter(formatter)

    # 更新文件 handler 的轮转配置
    if max_bytes is not None or backup_count is not None:
        for handler in logger.handlers:
            if isinstance(handler, RotatingFileHandler):
                if max_bytes is not None:
                    handler.maxBytes = max_bytes
                if backup_count is not None:
                    handler.backupCount = backup_count

# 全局导出，供外部 import
logger = get_logger("app")

if __name__ == '__main__':
    logger = get_logger('test')
    logger.info('这是一条 info 日志')
    logger.warning('这是一条 warning 日志')
    logger.error('这是一条 error 日志')
