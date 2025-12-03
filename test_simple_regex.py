import sys
import os
import traceback

# 添加当前目录到Python路径以便导入regex模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing simple regex functionality...")
try:
    # 导入基本的re模块进行比较
    import re
    print("SUCCESS: Imported standard re module")
    result = re.search(r'\d+', 'abc123def')
    print(f"re.search result: {result}")
    print(f"re.search matched group: {result.group()}")
    
except Exception as e:
    print("ERROR: Failed with standard re module:")
    print(f"Exception: {e}")
    traceback.print_exc()

print("\nNow testing regex module...")
print("Note: This may fail if our changes broke the module.")

# 尝试从原始文件导入，不使用装饰器
try:
    # 直接导入原始的_main模块，不使用我们修改过的
    import regex._main as main
    print("SUCCESS: Imported regex._main module")
    
    # 尝试使用compile函数（不使用装饰器）
    try:
        pattern = main.compile(r'\d+')
        print("SUCCESS: Compiled regex pattern")
        
        # 尝试搜索
        match = pattern.search('abc123def')
        print(f"SUCCESS: Found match: {match}")
        print(f"Matched group: {match.group()}")
        
    except Exception as e:
        print("ERROR: Failed to use compile function:")
        print(f"Exception: {e}")
        traceback.print_exc()
        
except Exception as e:
    print("ERROR: Failed to import regex._main module:")
    print(f"Exception: {e}")
    traceback.print_exc()