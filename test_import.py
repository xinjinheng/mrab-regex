import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath('.'))

try:
    print("Testing import of _logging module...")
    from regex import _logging
    print("_logging module imported successfully!")
    
    print("\nTesting import of _main module...")
    from regex import _main
    print("_main module imported successfully!")
    
    print("\nTesting full regex module import...")
    import regex
    print(f"Successfully imported regex version {regex.__version__}")
    
    # 测试基本功能
    print("\nTesting basic regex functionality...")
    result = regex.match(r'\d+', '12345')
    print(f"Match result: {result}")
    
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()