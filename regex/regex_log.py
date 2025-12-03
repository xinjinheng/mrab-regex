"""日志管理系统

该模块提供全面的日志记录功能，支持环境变量配置、动态配置、日志轮转等功能。
"""

import logging
import os
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import sys
import traceback
import datetime
from typing import Optional, Dict, Any, Union

# 默认配置
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FILE = None  # None表示只输出到控制台
DEFAULT_MAX_BYTES = 10 * 1024 * 1024  # 10MB
DEFAULT_BACKUP_COUNT = 30  # 保留30天
DEFAULT_DETAILED_LOG = True

# 环境变量前缀
ENV_PREFIX = "REGEX_"

# 全局日志配置
_log_config = {
    "log_level": DEFAULT_LOG_LEVEL,
    "log_file": DEFAULT_LOG_FILE,
    "max_bytes": DEFAULT_MAX_BYTES,
    "backup_count": DEFAULT_BACKUP_COUNT,
    "detailed_log": DEFAULT_DETAILED_LOG,
}

# 已初始化的日志记录器
_logger = None


def _get_log_level(level_str: str) -> int:
    """将日志级别字符串转换为logging模块的常量"""
    level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    return level_map.get(level_str.upper(), logging.INFO)


def _create_file_handler(log_file: str) -> Optional[logging.Handler]:
    """创建文件处理器"""
    if not log_file:
        return None

    try:
        # 创建日志目录
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        # 使用按日期轮转的文件处理器
        handler = TimedRotatingFileHandler(
            log_file,
            when="midnight",
            interval=1,
            backupCount=_log_config["backup_count"],
            encoding="utf-8",
        )
        return handler
    except Exception as e:
        print(f"Failed to create file handler: {e}", file=sys.stderr)
        return None


def _create_console_handler() -> logging.Handler:
    """创建控制台处理器"""
    return logging.StreamHandler()


def _setup_logger() -> logging.Logger:
    """设置日志记录器"""
    global _logger

    if _logger:
        return _logger

    # 创建日志记录器
    logger = logging.getLogger("regex")
    logger.setLevel(_get_log_level(_log_config["log_level"]))

    # 移除所有已存在的处理器
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # 创建格式器
    if _log_config["detailed_log"]:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    # 添加文件处理器
    file_handler = _create_file_handler(_log_config["log_file"])
    if file_handler:
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # 添加控制台处理器
    console_handler = _create_console_handler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    _logger = logger
    return logger

# 从环境变量加载配置，但不立即初始化日志系统
_env_config = load_env_config()
if _env_config:
    _log_config.update(_env_config)


def _get_logger() -> logging.Logger:
    """获取日志记录器"""
    return _setup_logger()


def load_env_config() -> Dict[str, Any]:
    """从环境变量加载配置"""
    config = {}
    for key, default_value in _log_config.items():
        env_key = f"{ENV_PREFIX}{key.upper()}"
        if env_key in os.environ:
            env_value = os.environ[env_key]
            if isinstance(default_value, bool):
                config[key] = env_value.lower() in ["true", "1", "yes"]
            elif isinstance(default_value, int):
                try:
                    config[key] = int(env_value)
                except (ValueError, TypeError):
                    config[key] = default_value
            else:
                config[key] = env_value
    return config


def set_log_config(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    max_bytes: Optional[int] = None,
    backup_count: Optional[int] = None,
    detailed_log: Optional[bool] = None,
) -> None:
    """动态配置日志系统

    参数:
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径，None表示只输出到控制台
        max_bytes: 日志文件最大字节数
        backup_count: 保留的日志文件数量
        detailed_log: 是否启用详细日志模式
    """
    global _log_config, _logger

    # 更新配置
    if log_level is not None:
        _log_config["log_level"] = log_level
    if log_file is not None:
        _log_config["log_file"] = log_file
    if max_bytes is not None:
        _log_config["max_bytes"] = max_bytes
    if backup_count is not None:
        _log_config["backup_count"] = backup_count
    if detailed_log is not None:
        _log_config["detailed_log"] = detailed_log

    # 重置日志记录器
    _logger = None
    _setup_logger()


def get_log_config() -> Dict[str, Any]:
    """获取当前日志配置"""
    return _log_config.copy()


def log_exception(
    exc_type: type,
    exc_value: Exception,
    exc_traceback: Any,
    func_name: Optional[str] = None,
    args: Optional[tuple] = None,
    kwargs: Optional[dict] = None,
) -> None:
    """记录异常信息

    参数:
        exc_type: 异常类型
        exc_value: 异常对象
        exc_traceback: 异常跟踪信息
        func_name: 函数名
        args: 函数参数
        kwargs: 函数关键字参数
    """
    logger = _get_logger()

    # 构建异常信息
    exc_info = (exc_type, exc_value, exc_traceback)
    traceback_str = "".join(traceback.format_exception(*exc_info))

    # 脱敏处理参数
    def sanitize_param(value: Any) -> str:
        """参数脱敏处理"""
        if isinstance(value, str):
            # 简单的字符串脱敏示例，可以根据实际需求扩展
            if len(value) > 20:
                return f"{value[:20]}..."
        return repr(value)

    # 构建参数信息
    param_info = []
    if args:
        param_info.append("args: " + ", ".join(sanitize_param(arg) for arg in args))
    if kwargs:
        param_info.append(
            "kwargs: " + ", ".join(f"{k}={sanitize_param(v)}" for k, v in kwargs.items())
        )
    param_str = "; ".join(param_info) if param_info else ""

    # 构建日志消息
    if func_name:
        if param_str:
            message = f"Exception in {func_name} ({param_str}): {exc_value}\n{traceback_str}"
        else:
            message = f"Exception in {func_name}: {exc_value}\n{traceback_str}"
    else:
        message = f"Exception: {exc_value}\n{traceback_str}"

    # 记录日志
    logger.error(message)


# 延迟初始化日志系统，直到第一次使用
# 这样可以避免在模块导入时立即初始化，导致潜在的循环导入问题
# 日志系统将在第一次使用时自动初始化