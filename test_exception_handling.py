import regex
import logging

# 配置日志
regex.set_log_config(level=logging.DEBUG, log_file='regex_test.log')

print("Testing regex module with exception handling...")

# 测试正常匹配
print("\n1. Testing normal match:")
try:
    result = regex.match(r'\d+', '12345')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")

# 测试无效正则表达式
print("\n2. Testing invalid regex pattern:")
try:
    result = regex.match(r'[a-z', 'test')
    print(f"Result: {result}")
except regex.RegexRuntimeError as e:
    print(f"RegexRuntimeError caught: {e}")

# 测试类型错误
print("\n3. Testing type error:")
try:
    result = regex.match(123, 'test')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error caught: {type(e).__name__}: {e}")

# 测试脱敏日志
print("\n4. Testing sensitive data masking:")
try:
    result = regex.sub(r'secret=(\w+)', r'****', 'password=secret123 token=abc123')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")

print("\nTest completed! Check regex_test.log for detailed logs.")