@echo off
echo Testing regex module...
echo Output will be saved to test_output.log
python test_import.py > test_output.log 2>&1
echo Testing complete. Output saved to test_output.log
pause