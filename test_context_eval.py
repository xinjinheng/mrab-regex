import regex

# 创建一个正则表达式模式
pattern = regex.compile(r'abc', flags=regex.F)

# 定义一个简单的上下文评估函数
def context_func(context, deletions, insertions, substitutions, errors):
    print(f"Context: '{context}'")
    print(f"Deletions: {deletions}")
    print(f"Insertions: {insertions}")
    print(f"Substitutions: {substitutions}")
    print(f"Total errors: {errors}")
    
    # 只接受错误为1的匹配
    return errors <= 1

# 设置上下文评估函数
pattern.set_context_eval(context_func)

# 测试匹配
result = pattern.match('abd', fuzzy=True)
print(f"Match result: {result}")
print(f"Matched string: '{result.group()}'")

# 也可以通过regex模块直接调用regex.set_context_eval(pattern, context_func)

print("\nSecond test with set_context_eval:")
def another_context_func(context, deletions, insertions, substitutions, errors):
    # 只接受完全匹配
    return errors == 0

regex.set_context_eval(pattern, another_context_func)

result2 = pattern.match('abd', fuzzy=True)
print(f"Match result: {result2}")