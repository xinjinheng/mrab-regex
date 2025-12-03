import os
import logging
import regex

# 测试1: 环境变量配置
print("测试1: 环境变量配置")
os.environ['REGEX_LOG_LEVEL'] = 'DEBUG'
os.environ['REGEX_LOG_FILE'] = 'test.log'
os.environ['REGEX_LOG_FORMAT'] = '%(asctime)s - %(levelname)s - %(message)s'
os.environ['REGEX_LOG_ROTATE_WHEN'] = 'H'
os.environ['REGEX_LOG_ROTATE_INTERVAL'] = '1'
os.environ['REGEX_LOG_ROTATE_BACKUP_COUNT'] = '5'

# 重新初始化日志配置
from regex import _logging
_logging._global_log_config.load_from_env()
_logging._global_logger = _logging._init_logger()

# 测试2: 动态配置
print("\n测试2: 动态配置")
regex.set_log_config(
    log_level=logging.INFO,
    log_file='test2.log',
    log_format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    log_rotate_when='midnight',
    log_rotate_interval=1,
    log_rotate_backup_count=10
)

# 测试3: 异常捕获和日志记录
print("\n测试3: 异常捕获和日志记录")

# 测试一个会触发异常的正则表达式
result = regex.search('(a+', 'aaaaa')
print(f"搜索结果: {result}")

# 测试一个会触发内存错误的正则表达式（模拟）
print("\n测试内存错误模拟:")
import sys

def simulate_memory_error():
    raise MemoryError("模拟内存错误")

# 尝试调用这个函数
try:
    simulate_memory_error()
except Exception as e:
    print(f"捕获到异常: {type(e).__name__}: {e}")

print("\n测试完成!")