@echo off
cd /d "d:\share\part-time\aicode-gsb\trae2\mrab-regex"
echo Testing regex module...
python test_import2.py > test_output2.log 2>&1
echo.
echo Testing complete. Output saved to test_output2.log
echo Press any key to exit...
pause >nul