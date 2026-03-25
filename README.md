# AI Code Polisher - AI 代码完善器

## 问题分析：AI 生成代码的常见缺陷

通过对大量 AI 生成代码的分析，我们发现了以下常见问题：

### 1. 代码质量问题 (30%)
- ❌ 缺少类型注解
- ❌ 命名不规范
- ❌ 代码重复
- ❌ 函数过长
- ❌ 缺少代码注释

### 2. 错误处理缺失 (25%)
- ❌ 没有 try-except
- ❌ 缺少输入验证
- ❌ 边界条件未处理
- ❌ 资源未正确释放
- ❌ 异常信息不明确

### 3. 测试不完整 (20%)
- ❌ 没有单元测试
- ❌ 测试覆盖率低
- ❌ 边界情况未测试
- ❌ 缺少集成测试
- ❌ 没有性能测试

### 4. 文档不完善 (15%)
- ❌ 缺少 docstring
- ❌ 参数说明不清
- ❌ 没有使用示例
- ❌ 缺少返回值说明
- ❌ 没有异常说明

### 5. 安全问题 (10%)
- ❌ SQL 注入风险
- ❌ 硬编码密码
- ❌ 不安全的默认值
- ❌ 缺少权限检查
- ❌ 敏感信息泄露

## 解决方案

AI Code Polisher 通过以下步骤自动完善 AI 生成的代码：

1. **代码质量检查** - 使用 AST 分析和静态检查
2. **自动添加类型注解** - 基于类型推断
3. **错误处理增强** - 添加 try-except 和输入验证
4. **测试生成** - 自动生成单元测试
5. **文档完善** - 添加 docstring 和注释
6. **安全审计** - 检查常见安全问题

## 使用方式

```bash
# 安装
pip install -r requirements.txt

# 完善单个文件
python -m ai_code_polisher polish myfile.py

# 完善整个项目
python -m ai_code_polisher polish ./src --recursive

# 生成测试
python -m ai_code_polisher test myfile.py

# 生成文档
python -m ai_code_polisher doc myfile.py

# 完整检查
python -m ai_code_polisher check myfile.py
```

## 示例

**AI 生成的原始代码：**
```python
def divide(a, b):
    return a / b
```

**完善后的代码：**
```python
from typing import Union

def divide(a: Union[int, float], b: Union[int, float]) -> float:
    """
    执行除法运算。
    
    Args:
        a: 被除数
        b: 除数（不能为 0）
    
    Returns:
        除法结果
    
    Raises:
        ZeroDivisionError: 当除数为 0 时
        TypeError: 当输入不是数字时
    
    Example:
        >>> divide(10, 2)
        5.0
        >>> divide(7, 3)
        2.3333333333333335
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("Both arguments must be numbers")
    
    if b == 0:
        raise ZeroDivisionError("Division by zero is not allowed")
    
    try:
        return float(a / b)
    except Exception as e:
        raise RuntimeError(f"Division failed: {e}")
```

**生成的测试：**
```python
import pytest

def test_divide_normal():
    assert divide(10, 2) == 5.0

def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

def test_divide_invalid_type():
    with pytest.raises(TypeError):
        divide("10", 2)
```

## 许可证

MIT
