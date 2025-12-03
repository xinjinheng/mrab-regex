import sys
import os
import traceback

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Python version:", sys.version)
print("Current directory:", os.getcwd())

# 尝试导入regex模块
print("\nImporting regex module...")
try:
    import regex
    print("SUCCESS: regex module imported!")
    
    # 测试基本功能
    print("\nTesting regex.search...")
    result = regex.search(r'hello', 'hello world')
    print(f"Result: {result}")
    if result:
        print(f"Match found: {result.group()}")
    else:
        print("No match found")
    
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    print("\nTraceback:")
    traceback.print_exc()