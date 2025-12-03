import regex._main
from regex._main import *
from .regex_log import set_log_config, get_log_config
from .regex_exception import RegexRuntimeError

# 添加新的导出项
__all__ = regex._main.__all__ + ["set_log_config", "get_log_config", "RegexRuntimeError"]
