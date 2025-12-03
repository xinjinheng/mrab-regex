import sys
import os

# 添加当前目录到sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing regex module import...")

try:
    import regex
    print("Successfully imported regex module!")
    
    # 测试基本功能
    pattern = r'hello'
    text = 'hello world'
    result = regex.search(pattern, text)
    print(f"regex.search('{pattern}', '{text}') = {result}")
    
    print("All tests passed!")
    
except Exception as e:
    print(f"Error importing regex module: {e}")
    import traceback
    traceback.print_exc()