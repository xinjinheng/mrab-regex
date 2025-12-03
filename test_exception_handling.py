#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试regex模块的异常捕获和日志记录机制"""

import sys
import os
import traceback

# 添加当前目录到Python路径以便导入regex模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Attempting to import regex module...")
try:
    import regex
    print("SUCCESS: Successfully imported regex module!")
except Exception as e:
    print("ERROR: Failed to import regex module:")
    print(f"Exception type: {type(e)}")
    print(f"Exception message: {e}")
    print("\nFull traceback:")
    traceback.print_exc()

print("\nAttempting to test regex functionality...")
try:
    import regex
    result = regex.search(r'\d+', 'abc123def')
    print(f"SUCCESS: regex.search returned: {result}")
    print(f"Matched group: {result.group()}")
except Exception as e:
    print("ERROR: Failed to test regex functionality:")
    print(f"Exception type: {type(e)}")
    print(f"Exception message: {e}")
    print("\nFull traceback:")
    traceback.print_exc(), RegexRuntimeError


# 配置日志级别为DEBUG以便查看所有日志
set_log_config(log_level=logging.DEBUG, console_output=True)


print("Testing regex module exception handling and logging...")
print("=" * 70)


# 测试1: 测试公开接口的异常捕获
try:
    print("\n1. Testing search() with invalid pattern:")
    # 使用无效的正则表达式模式
    result = regex.search("(invalid", "test string")
    print(f"   Result: {result}")
    print("   ✓ search() handled invalid pattern gracefully")
except Exception as e:
    print(f"   ✗ search() raised unexpected exception: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试2: 测试compile()的异常捕获
try:
    print("\n2. Testing compile() with invalid pattern:")
    # 使用无效的正则表达式模式
    pattern = regex.compile("(invalid")
    print(f"   Result: {pattern}")
    print("   ✗ compile() did not raise expected exception")
except RegexRuntimeError as e:
    print(f"   ✓ compile() raised expected RegexRuntimeError: {e}")
    print(f"   ✓ Exception wrapped correctly")
except Exception as e:
    print(f"   ✗ compile() raised unexpected exception: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试3: 测试match()的异常捕获
try:
    print("\n3. Testing match() with None string:")
    # 使用None作为字符串参数
    result = regex.match("test", None)
    print(f"   Result: {result}")
    print("   ✓ match() handled None string gracefully")
except RegexRuntimeError as e:
    print(f"   ✓ match() raised expected RegexRuntimeError: {e}")
except Exception as e:
    print(f"   ✗ match() raised unexpected exception: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试4: 测试split()的异常捕获
try:
    print("\n4. Testing split() with invalid pattern:")
    # 使用无效的正则表达式模式
    result = regex.split("(invalid", "test string")
    print(f"   Result: {result}")
    print("   ✓ split() handled invalid pattern gracefully")
except Exception as e:
    print(f"   ✗ split() raised unexpected exception: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试5: 测试findall()的异常捕获
try:
    print("\n5. Testing findall() with invalid pattern:")
    # 使用无效的正则表达式模式
    result = regex.findall("(invalid", "test string")
    print(f"   Result: {result}")
    print("   ✓ findall() handled invalid pattern gracefully")
except Exception as e:
    print(f"   ✗ findall() raised unexpected exception: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试6: 测试sub()的异常捕获
try:
    print("\n6. Testing sub() with invalid pattern:")
    # 使用无效的正则表达式模式
    result = regex.sub("(invalid", "replacement", "test string")
    print(f"   Result: {result}")
    print("   ✓ sub() handled invalid pattern gracefully")
except Exception as e:
    print(f"   ✗ sub() raised unexpected exception: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试7: 测试log配置功能
try:
    print("\n7. Testing log configuration:")
    # 获取当前配置
    config = get_log_config()
    print(f"   Current log config: {config}")
    
    # 修改日志级别为INFO
    set_log_config(log_level=logging.INFO)
    new_config = get_log_config()
    print(f"   New log config: {new_config}")
    
    # 恢复默认配置
    set_log_config(log_level=logging.DEBUG)
    
    print("   ✓ Log configuration works correctly")
except Exception as e:
    print(f"   ✗ Log configuration failed: {type(e).__name__}: {e}")
    traceback.print_exc()


# 测试8: 测试有效正则表达式
try:
    print("\n8. Testing valid regex operations:")
    # 测试有效的正则表达式
    result = regex.search(r'\d+', 'test 123 test')
    print(f"   search() result: {result}")
    
    result = regex.match(r'test', 'test string')
    print(f"   match() result: {result}")
    
    result = regex.findall(r'\w+', 'test string')
    print(f"   findall() result: {result}")
    
    print("   ✓ Valid regex operations work correctly")
except Exception as e:
    print(f"   ✗ Valid regex operation failed: {type(e).__name__}: {e}")
    traceback.print_exc()


print("\n" + "=" * 70)
print("Testing completed!")
print("\nNote: Check the logs above to verify that:")
print("1. Each exception is logged with details (type, message, stack trace, function name, params)")
print("2. Public interfaces return default values on non-fatal errors")
print("3. Compile raises RegexRuntimeError on fatal errors")
print("4. Log configuration changes work properly")