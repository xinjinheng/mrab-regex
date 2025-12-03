import logging
import logging.handlers
import os
import sys
import traceback
from typing import Optional, Dict, Any

# 自定义异常类
class RegexRuntimeError(Exception):
    """regex module runtime error"""
    def __init__(self, message: str, original_exception: Optional[Exception] = None):
        super().__init__(message)
        self.original_exception = original_exception


# 全局配置
_logger = None
_enable_exception_handling = True
_log_config = {
    "level": os.getenv("REGEX_LOG_LEVEL", "WARNING").upper(),
    "log_file": os.getenv("REGEX_LOG_FILE", None),
    "detailed": os.getenv("REGEX_LOG_DETAILED", "False").lower() == "true",
    "max_bytes": 10*1024*1024,  # 10MB
    "backup_count": 30,  # 保留30天
    "rotation": os.getenv("REGEX_LOG_ROTATION", "time"),  # time or size
    "encoding": "utf-8",
    "include_pid": os.getenv("REGEX_LOG_INCLUDE_PID", "True").lower() == "true",
    "include_thread": os.getenv("REGEX_LOG_INCLUDE_THREAD", "True").lower() == "true"
}


def enable_exception_handling(enabled: bool) -> None:
    """启用/禁用全局异常捕获"""
    global _enable_exception_handling
    _enable_exception_handling = enabled


def _get_logger() -> logging.Logger:
    """获取全局logger实例"""
    global _logger
    if _logger is not None:
        return _logger

    _logger = logging.getLogger("regex")
    _logger.setLevel(_log_config["level"])
    _logger.propagate = False  # 避免重复日志
    
    # 避免重复添加处理器
    if _logger.handlers:
        return _logger

    # 格式化器
    log_format_parts = [
        "%(asctime)s",
        "%(levelname)s"
    ]
    
    if _log_config["include_pid"]:
        log_format_parts.append("PID:%(process)d")
    
    if _log_config["include_thread"]:
        log_format_parts.append("TID:%(thread)d")
        
    log_format_parts.extend([
        "%(module)s.%(funcName)s",
        "%(message)s"
    ])
    
    if _log_config["detailed"]:
        log_format = " - ".join(log_format_parts) + "\nCall stack:\n%(exc_info)s"
    else:
        log_format = " - ".join(log_format_parts)
    
    formatter = logging.Formatter(log_format)

    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(_log_config["level"])
    _logger.addHandler(console_handler)

    # 文件处理器
    if _log_config["log_file"]:
        if _log_config["rotation"] == "size":
            file_handler = logging.handlers.RotatingFileHandler(
                _log_config["log_file"],
                maxBytes=_log_config["max_bytes"],
                backupCount=_log_config["backup_count"],
                encoding=_log_config["encoding"]
            )
        else:
            file_handler = logging.handlers.TimedRotatingFileHandler(
                _log_config["log_file"],
                when="midnight",
                backupCount=_log_config["backup_count"],
                encoding=_log_config["encoding"]
            )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(_log_config["level"])
        _logger.addHandler(file_handler)

    return _logger


def set_log_config(
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    detailed: Optional[bool] = None
) -> None:
    """
    动态配置日志
    
    Args:
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径，如果为None则只输出到控制台
        detailed: 是否启用详细日志模式
    """
    global _logger, _log_config
    
    if level is not None:
        _log_config["level"] = level.upper()
    if log_file is not None:
        _log_config["log_file"] = log_file
    if detailed is not None:
        _log_config["detailed"] = detailed
    
    # 重置logger
    if _logger is not None:
        for handler in _logger.handlers[:]:
            handler.close()
            _logger.removeHandler(handler)
        _logger = None
    _get_logger()


def desensitize_params(
    params: Dict[str, Any], 
    additional_sensitive_keys: set = None
) -> Dict[str, Any]:
    """
    脱敏敏感参数
    
    Args:
        params: 原始参数字典
        additional_sensitive_keys: 额外的敏感字段集合
    """
    sensitive_keys = {
        "password", "passwd", "pwd",
        "token", "auth_token", "access_token", "refresh_token",
        "secret", "api_secret", "client_secret",
        "key", "api_key", "access_key", "secret_key",
        "credential", "credentials", "certificate",
        "phone", "mobile", "tel", "phone_number",
        "email", "email_address", "username", "user_id"
    }
    
    if additional_sensitive_keys:
        sensitive_keys.update(additional_sensitive_keys)
    
    result = {}
    for k, v in params.items():
        if k.lower() in sensitive_keys:
            # 根据类型进行不同的脱敏处理
            if isinstance(v, str):
                if len(v) <= 4:
                    result[k] = "***REDACTED***"
                else:
                    # 保留前2位和后2位
                    result[k] = f"{v[:2]}***{v[-2:]}"
            else:
                result[k] = "***REDACTED***"
        else:
            # 递归处理嵌套字典
            if isinstance(v, dict):
                result[k] = desensitize_params(v, additional_sensitive_keys)
            else:
                result[k] = v
    return result


def log_exception(
    func_name: str,
    exception: Exception,
    args: tuple = (),
    kwargs: Dict[str, Any] = None,
    additional_sensitive_keys: set = None
) -> None:
    """记录异常日志
    
    Args:
        func_name: 触发异常的函数名
        exception: 捕获到的异常实例
        args: 函数调用位置参数
        kwargs: 函数调用关键字参数
        additional_sensitive_keys: 额外的敏感字段集合用于参数脱敏
    """
    logger = _get_logger()
    
    # 脱敏参数
    safe_kwargs = desensitize_params(kwargs or {}, additional_sensitive_keys)
    args_str = ", ".join(repr(a) for a in args)
    kwargs_str = ", ".join(f"{k}={v!r}" for k, v in safe_kwargs.items())
    all_args = []
    if args_str:
        all_args.append(args_str)
    if kwargs_str:
        all_args.append(kwargs_str)
    call_signature = f"{func_name}({', '.join(all_args)})"
    
    # 获取调用栈
    stack_trace = traceback.format_exc()
    
    # 记录日志
    logger.error(
        f"Exception in {call_signature}: {type(exception).__name__}: {exception}\n"
        f"Stack trace:\n{stack_trace}"
    )


def retry_on_exception(
    max_retries: int = 3,
    retry_interval: float = 0.1,
    backoff_factor: float = 2.0,
    retry_exceptions: tuple = (ResourceWarning, OSError),
    fallback_value = None
):
    """
    重试装饰器
    
    Args:
        max_retries: 最大重试次数
        retry_interval: 初始重试间隔（秒）
        backoff_factor: 指数退避因子
        retry_exceptions: 需要重试的异常类型
        fallback_value: 所有重试失败后返回的默认值
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            current_interval = retry_interval
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except retry_exceptions as e:
                    last_exception = e
                    logger = _get_logger()
                    
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"Attempt {attempt + 1} failed for {func.__name__}: {e}. "
                            f"Retrying in {current_interval:.2f} seconds..."
                        )
                        import time
                        time.sleep(current_interval)
                        current_interval *= backoff_factor  # 指数退避
            
            # 所有重试都失败
            if last_exception is not None:
                log_exception(func.__name__, last_exception, args, kwargs)
                
                if fallback_value is not None:
                    logger.warning(f"Returning fallback value {fallback_value!r} after {max_retries} failed attempts")
                    return fallback_value
                else:
                    raise RegexRuntimeError(f"Failed after {max_retries} attempts", last_exception)
        return wrapper
    return decorator


def catch_exceptions(
    return_default=None, 
    fatal: bool = False,
    ignore_exceptions: tuple = (),
    monitor_performance: bool = False,
    additional_sensitive_keys: set = None
):
    """
    异常捕获装饰器
    
    Args:
        return_default: 非致命异常时返回的默认值
        fatal: 是否为致命异常，致命异常会包装为RegexRuntimeError抛出
        ignore_exceptions: 需要忽略的异常类型（不记录日志也不抛出）
        monitor_performance: 是否监控函数执行时间
        additional_sensitive_keys: 额外的敏感字段用于参数脱敏
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 检查全局异常捕获是否启用
            if not _enable_exception_handling:
                return func(*args, **kwargs)
                
            # 性能监控开始
            start_time = None
            if monitor_performance:
                import time
                start_time = time.perf_counter()
                
            try:
                result = func(*args, **kwargs)
                
                # 性能监控结束
                if monitor_performance:
                    elapsed_time = time.perf_counter() - start_time
                    logger = _get_logger()
                    logger.debug(f"{func.__name__} executed in {elapsed_time:.6f} seconds")
                    
                return result
                
            except ignore_exceptions:
                # 忽略指定的异常，不记录日志
                return return_default
                
            except Exception as e:
                # 记录异常日志，传入额外的敏感字段
                log_exception(func.__name__, e, args, kwargs, additional_sensitive_keys)
                
                # 处理不同类型的异常
                exception_types = {
                    (AttributeError, TypeError, ValueError): "Invalid input or operation",
                    MemoryError: "Insufficient memory",
                    RecursionError: "Recursion depth exceeded",
                    TimeoutError: "Operation timed out",
                    OverflowError: "Numeric overflow occurred",
                    LookupError: "Invalid key or index lookup",
                    RuntimeError: "Runtime error occurred"
                }
                
                if fatal:
                    # 致命异常，包装后抛出
                    error_msg = next(
                        (msg for exc_type, msg in exception_types.items() if isinstance(e, exc_type)),
                        f"Unexpected error: {e}"
                    )
                    raise RegexRuntimeError(error_msg, e)
                else:
                    # 非致命异常，返回默认值
                    logger = _get_logger()
                    logger.warning(f"Returning default value {return_default!r} due to exception: {type(e).__name__}: {e}")
                    return return_default
        return wrapper
    return decorator