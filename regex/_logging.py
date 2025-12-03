import logging
import logging.handlers
import os
import sys
import traceback
from datetime import datetime

# 默认日志配置
DEFAULT_LOG_LEVEL = logging.WARNING
DEFAULT_LOG_FILE = None  # 默认只输出到控制台
DEFAULT_LOG_FORMAT = ('%(asctime)s - %(levelname)s - %(name)s - %(funcName)s - ' 
                       'Line %(lineno)d - Exception: %(exc_type)s - %(exc_message)s - ' 
                       'Params: %(params)s')
DEFAULT_LOG_ROTATE_WHEN = 'midnight'
DEFAULT_LOG_ROTATE_INTERVAL = 1
DEFAULT_LOG_ROTATE_BACKUP_COUNT = 30

# 敏感信息脱敏函数
def _sanitize_params(params):
    if not isinstance(params, dict):
        return str(params)
    
    sanitized = {}
    sensitive_keys = ['password', 'secret', 'token', 'key', 'credential']
    
    for key, value in params.items():
        lower_key = key.lower()
        if any(sensitive in lower_key for sensitive in sensitive_keys):
            sanitized[key] = '***REDACTED***'
        else:
            sanitized[key] = value
    
    return str(sanitized)

# 自定义日志格式化器
class RegexLogFormatter(logging.Formatter):
    def formatException(self, exc_info):
        return traceback.format_exception_only(exc_info[0], exc_info[1])[0].rstrip()
    
    def format(self, record):
        # 添加异常类型和消息
        if record.exc_info:
            record.exc_type = record.exc_info[0].__name__
            record.exc_message = self.formatException(record.exc_info)
        else:
            record.exc_type = ''
            record.exc_message = ''
        
        # 添加参数信息（已脱敏）
        if hasattr(record, 'params'):
            record.params = _sanitize_params(record.params)
        else:
            record.params = ''
        
        return super().format(record)

# 日志配置类
class LogConfig:
    def __init__(self):
        self.log_level = DEFAULT_LOG_LEVEL
        self.log_file = DEFAULT_LOG_FILE
        self.log_format = DEFAULT_LOG_FORMAT
        self.log_rotate_when = DEFAULT_LOG_ROTATE_WHEN
        self.log_rotate_interval = DEFAULT_LOG_ROTATE_INTERVAL
        self.log_rotate_backup_count = DEFAULT_LOG_ROTATE_BACKUP_COUNT
        
    def load_from_env(self):
        # 从环境变量加载日志配置
        log_level_env = os.getenv('REGEX_LOG_LEVEL')
        if log_level_env:
            self.log_level = getattr(logging, log_level_env.upper(), DEFAULT_LOG_LEVEL)
        
        log_file_env = os.getenv('REGEX_LOG_FILE')
        if log_file_env:
            self.log_file = log_file_env
        
        log_format_env = os.getenv('REGEX_LOG_FORMAT')
        if log_format_env:
            self.log_format = log_format_env
        
        log_rotate_when_env = os.getenv('REGEX_LOG_ROTATE_WHEN')
        if log_rotate_when_env:
            self.log_rotate_when = log_rotate_when_env
        
        log_rotate_interval_env = os.getenv('REGEX_LOG_ROTATE_INTERVAL')
        if log_rotate_interval_env:
            try:
                self.log_rotate_interval = int(log_rotate_interval_env)
            except ValueError:
                pass
        
        log_rotate_backup_count_env = os.getenv('REGEX_LOG_ROTATE_BACKUP_COUNT')
        if log_rotate_backup_count_env:
            try:
                self.log_rotate_backup_count = int(log_rotate_backup_count_env)
            except ValueError:
                pass

# 全局日志配置实例
_global_log_config = LogConfig()
_global_log_config.load_from_env()

# 初始化日志记录器
def _init_logger():
    logger = logging.getLogger('regex')
    logger.setLevel(_global_log_config.log_level)
    
    # 移除现有的处理器
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # 创建格式化器
    formatter = RegexLogFormatter(_global_log_config.log_format)
    
    # 添加控制台处理器
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 如果配置了日志文件，添加文件处理器
    if _global_log_config.log_file:
        file_handler = logging.handlers.TimedRotatingFileHandler(
            _global_log_config.log_file,
            when=_global_log_config.log_rotate_when,
            interval=_global_log_config.log_rotate_interval,
            backupCount=_global_log_config.log_rotate_backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

# 全局日志记录器
_global_logger = _init_logger()

# 动态配置日志的函数
def set_log_config(
    log_level=None,
    log_file=None,
    log_format=None,
    log_rotate_when=None,
    log_rotate_interval=None,
    log_rotate_backup_count=None
):
    """动态配置日志参数"""
    global _global_log_config, _global_logger
    
    if log_level is not None:
        _global_log_config.log_level = log_level
    if log_file is not None:
        _global_log_config.log_file = log_file
    if log_format is not None:
        _global_log_config.log_format = log_format
    if log_rotate_when is not None:
        _global_log_config.log_rotate_when = log_rotate_when
    if log_rotate_interval is not None:
        _global_log_config.log_rotate_interval = log_rotate_interval
    if log_rotate_backup_count is not None:
        _global_log_config.log_rotate_backup_count = log_rotate_backup_count
    
    # 重新初始化日志记录器
    _global_logger = _init_logger()

# 获取日志记录器
def get_logger():
    return _global_logger

# 异常捕获和日志记录装饰器
def exception_handler(func):
    def wrapper(*args, **kwargs):
        logger = get_logger()
        
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # 记录异常信息
            exc_type, exc_value, exc_traceback = sys.exc_info()
            
            # 收集调用参数（已脱敏）
            params = {}
            if func.__code__.co_argcount > 0:
                arg_names = func.__code__.co_varnames[:func.__code__.co_argcount]
                for i, arg_name in enumerate(arg_names):
                    if i < len(args):
                        params[arg_name] = args[i]
                    else:
                        params[arg_name] = kwargs.get(arg_name, None)
            
            # 记录错误日志
            logger.error(
                "Exception occurred in function",
                exc_info=(exc_type, exc_value, exc_traceback),
                extra={'params': params}
            )
            
            # 确定异常类型并处理
            if isinstance(e, (MemoryError, RecursionError)):
                # 致命异常，包装为 RegexRuntimeError 抛出
                from ._main import RegexRuntimeError
                raise RegexRuntimeError(f"Fatal error: {exc_type.__name__}: {exc_value}") from e
            else:
                # 非致命异常，返回合理的默认值
                if func.__name__ in ['match', 'search', 'fullmatch']:
                    return None
                elif func.__name__ in ['findall']:
                    return []
                elif func.__name__ in ['finditer', 'splititer']:
                    return iter([])
                elif func.__name__ in ['split']:
                    return [args[1]] if len(args) > 1 else []
                elif func.__name__ in ['sub', 'subf']:
                    return args[2] if len(args) > 2 else ''
                elif func.__name__ in ['subn', 'subfn']:
                    return (args[2] if len(args) > 2 else '', 0)
                elif func.__name__ in ['compile', 'template']:
                    # 编译函数异常返回 None
                    return None
                else:
                    # 其他函数返回 None
                    return None
    
    return wrapper