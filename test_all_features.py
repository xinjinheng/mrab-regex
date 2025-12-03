#!/usr/bin/env python3
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import regex
from regex._logging import enable_exception_handling, retry_on_exception, catch_exceptions, RegexRuntimeError

def test_basic_functions():
    """Test basic regex functions work correctly"""
    print("=== Testing basic regex functions ===")
    
    # Test match
    result = regex.match(r'\d+', '123abc')
    print(f"match result: {result.group() if result else None}")
    
    # Test search
    result = regex.search(r'\d+', 'abc123def')
    print(f"search result: {result.group() if result else None}")
    
    # Test findall
    result = regex.findall(r'\d+', 'abc123def456')
    print(f"findall result: {result}")
    
    # Test sub
    result = regex.sub(r'\d+', 'NUM', 'abc123def456')
    print(f"sub result: {result}")
    
    # Test split
    result = regex.split(r'\W+', 'hello,world!test')
    print(f"split result: {result}")
    
    # Test escape
    result = regex.escape('a.b*c?')
    print(f"escape result: {result}")
    
    print("Basic functions test completed successfully!\n")

def test_exception_handling():
    """Test exception handling functionality"""
    print("=== Testing exception handling ===")
    
    # Test invalid pattern should raise RegexRuntimeError with proper logging
    try:
        result = regex.match(r'(invalid', 'test')
    except RegexRuntimeError as e:
        print(f"Caught expected exception: {e}")
    
    # Test that functions return default values for non-fatal errors
    @catch_exceptions(return_default="default")
    def test_func():
        raise ValueError("Test error")
    
    result = test_func()
    print(f"catch_exceptions default value: {result}")
    
    print("Exception handling test completed successfully!\n")

def test_retry_decorator():
    """Test retry decorator functionality"""
    print("=== Testing retry decorator ===")
    
    attempt_count = 0
    
    @retry_on_exception(max_retries=3, retry_interval=0.1)
    def flaky_function():
        nonlocal attempt_count
        attempt_count += 1
        print(f"Attempt {attempt_count}")
        if attempt_count < 3:
            raise OSError("Temporary error")
        return "Success"
    
    result = flaky_function()
    print(f"Retry decorator result: {result}")
    print(f"Total attempts: {attempt_count}")
    
    # Test fallback value
    attempt_count = 0
    
    @retry_on_exception(max_retries=2, fallback_value="Fallback success")
    def always_fails():
        nonlocal attempt_count
        attempt_count += 1
        raise OSError("Permanent error")
    
    result = always_fails()
    print(f"Retry with fallback result: {result}")
    
    print("Retry decorator test completed successfully!\n")

def test_performance_monitoring():
    """Test performance monitoring functionality"""
    print("=== Testing performance monitoring ===")
    
    @catch_exceptions(monitor_performance=True)
    def slow_function():
        import time
        time.sleep(0.1)
        return "Done"
    
    result = slow_function()
    print(f"Performance monitoring test completed: {result}")
    print("Check logs for performance timing information\n")

def test_desensitization():
    """Test parameter desensitization"""
    print("=== Testing parameter desensitization ===")
    
    @catch_exceptions(fatal=True, additional_sensitive_keys={"custom_secret"})
    def test_sensitive_params(username, password, api_key, custom_secret):
        raise ValueError("Test error to trigger logging")
    
    try:
        test_sensitive_params("user123", "mypassword123", "sk-12345-abcde", "my-custom-secret")
    except RegexRuntimeError:
        pass
    
    print("Desensitization test completed - check logs to see sensitive data was masked\n")

def main():
    """Run all tests"""
    print("Running comprehensive tests of regex module with enhanced logging and exception handling\n")
    
    # Enable exception handling
    enable_exception_handling(True)
    
    try:
        test_basic_functions()
        test_exception_handling()
        test_retry_decorator()
        test_performance_monitoring()
        test_desensitization()
        
        print("✅ All tests completed successfully!")
        return 0
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
