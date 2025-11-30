import sys
import os
sys.path.insert(0, os.path.abspath('.'))

print("Python version:", sys.version)
print("Path:", sys.path[0])

try:
    import regex
    print("Successfully imported regex module!")
    print("Regex version:", regex.__version__)
except Exception as e:
    print(f"Error importing regex: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
