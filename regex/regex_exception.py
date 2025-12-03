"""自定义异常类

该模块定义了regex模块的自定义异常类RegexRuntimeError，用于包装致命异常。
"""

import sys
from typing import Optional, Type, Tuple


class RegexRuntimeError(Exception):
    """regex模块运行时异常

    用于包装模块中的致命异常，提供更详细的错误信息和原始异常上下文。
    """

    def __init__(
        self,
        message: str,
        exc_type: Optional[Type[BaseException]] = None,
        exc_value: Optional[BaseException] = None,
        exc_traceback: Optional[traceback.TracebackType] = None,
    ) -> None:
        """初始化RegexRuntimeError

        参数:
            message: 异常消息
            exc_type: 原始异常类型
            exc_value: 原始异常对象
            exc_traceback: 原始异常跟踪信息
        """
        super().__init__(message)
        self.exc_type = exc_type
        self.exc_value = exc_value
        self.exc_traceback = exc_traceback
        self.message = message

    def __str__(self) -> str:
        """返回异常的字符串表示"""
        if self.exc_type and self.exc_value:
            return f"{self.message} (original exception: {self.exc_type.__name__}: {self.exc_value})"
        return self.message

    def __repr__(self) -> str:
        """返回异常的正式表示"""
        if self.exc_type and self.exc_value:
            return f"RegexRuntimeError({self.message!r}, exc_type={self.exc_type!r}, exc_value={self.exc_value!r})"
        return f"RegexRuntimeError({self.message!r})"

    def reraise_original(self) -> None:
        """重新抛出原始异常"""
        if self.exc_type and self.exc_value and self.exc_traceback:
            raise self.exc_type(self.exc_value).with_traceback(self.exc_traceback)


def wrap_exception(
    exc_type: Type[BaseException],
    exc_value: BaseException,
    exc_traceback: Optional[traceback.TracebackType] = None,
    message: Optional[str] = None,
) -> RegexRuntimeError:
    """将原始异常包装为RegexRuntimeError

    参数:
        exc_type: 原始异常类型
        exc_value: 原始异常对象
        exc_traceback: 原始异常跟踪信息
        message: 自定义异常消息

    返回:
        RegexRuntimeError: 包装后的异常
    """
    if message is None:
        message = f"Runtime error in regex module"
    return RegexRuntimeError(message, exc_type, exc_value, exc_traceback)