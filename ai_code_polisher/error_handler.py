"""
AI Code Polisher - 错误处理增强器
自动为代码添加错误处理和输入验证
"""
import ast
import re
from typing import List, Dict, Tuple


class ErrorHandlingEnhancer:
    """错误处理增强器"""
    
    def __init__(self, code: str):
        self.code = code
        self.tree = ast.parse(code)
        self.enhancements = []
    
    def enhance_all(self) -> str:
        """增强所有函数的错误处理"""
        lines = ["# Error handling enhancements by AI Code Polisher\n"]
        
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                if node.name.startswith('_'):
                    continue
                
                enhanced = self._enhance_function(node)
                if enhanced:
                    lines.append(f"\n# Enhanced version of '{node.name}':")
                    lines.append(enhanced)
        
        return '\n'.join(lines)
    
    def _enhance_function(self, node: ast.FunctionDef) -> str:
        """增强单个函数的错误处理"""
        lines = []
        
        # 函数签名
        args = self._get_args_string(node)
        lines.append(f"def {node.name}({args}):")
        
        # 输入验证
        validations = self._generate_validations(node)
        if validations:
            lines.extend([f"    {v}" for v in validations])
            lines.append("")
        
        # 检查原有函数是否有 try-except
        has_try = any(isinstance(n, ast.Try) for n in ast.walk(node))
        
        if not has_try:
            # 添加 try-except
            lines.append("    try:")
            lines.append("        # Original implementation")
            lines.append("        pass  # TODO: Implement logic")
            lines.append("")
            lines.append("    except ZeroDivisionError as e:")
            lines.append("        raise ZeroDivisionError(f\"Division error in {node.name}: {e}\")")
            lines.append("")
            lines.append("    except (TypeError, ValueError) as e:")
            lines.append("        raise type(e)(f\"Invalid input in {node.name}: {e}\")")
            lines.append("")
            lines.append("    except Exception as e:")
            lines.append("        raise RuntimeError(f\"Unexpected error in {node.name}: {e}\") from e")
        else:
            lines.append("    # Original implementation with try-except")
            lines.append("    pass  # TODO: Implement logic")
        
        return '\n'.join(lines)
    
    def _get_args_string(self, node: ast.FunctionDef) -> str:
        """获取参数字符串"""
        args = []
        
        for arg in node.args.args:
            arg_str = arg.arg
            if arg.annotation:
                arg_str += f": {self._annotation_to_str(arg.annotation)}"
            args.append(arg_str)
        
        if node.args.vararg:
            args.append(f"*{node.args.vararg.arg}")
        if node.args.kwarg:
            args.append(f"**{node.args.kwarg.arg}")
        
        if node.returns:
            return f"{', '.join(args)} -> {self._annotation_to_str(node.returns)}"
        
        return ', '.join(args)
    
    def _annotation_to_str(self, annotation) -> str:
        """注解转字符串"""
        if isinstance(annotation, ast.Name):
            return annotation.id
        if isinstance(annotation, ast.Constant):
            return repr(annotation.value)
        if isinstance(annotation, ast.Subscript):
            if isinstance(annotation.value, ast.Name):
                return f"{annotation.value.id}[{self._annotation_to_str(annotation.slice)}]"
        return "Any"
    
    def _generate_validations(self, node: ast.FunctionDef) -> List[str]:
        """生成输入验证代码"""
        validations = []
        
        for arg in node.args.args:
            if arg.arg == 'self':
                continue
            
            annotation = self._annotation_to_str(arg.annotation) if arg.annotation else None
            
            # 类型检查
            if annotation:
                if 'int' in annotation or 'float' in annotation:
                    validations.append(f"if not isinstance({arg.arg}, (int, float)):")
                    validations.append(f"    raise TypeError(\"'{arg.arg}' must be a number, got {{type({arg.arg}).__name__}}\")")
                elif 'str' in annotation:
                    validations.append(f"if not isinstance({arg.arg}, str):")
                    validations.append(f"    raise TypeError(\"'{arg.arg}' must be a string, got {{type({arg.arg}).__name__}}\")")
                elif 'list' in annotation:
                    validations.append(f"if not isinstance({arg.arg}, list):")
                    validations.append(f"    raise TypeError(\"'{arg.arg}' must be a list, got {{type({arg.arg}).__name__}}\")")
                elif 'dict' in annotation:
                    validations.append(f"if not isinstance({arg.arg}, dict):")
                    validations.append(f"    raise TypeError(\"'{arg.arg}' must be a dict, got {{type({arg.arg}).__name__}}\")")
                elif 'bool' in annotation:
                    validations.append(f"if not isinstance({arg.arg}, bool):")
                    validations.append(f"    raise TypeError(\"'{arg.arg}' must be a boolean, got {{type({arg.arg}).__name__}}\")")
            
            # 特殊值检查
            if 'div' in node.name.lower() or 'divide' in node.name.lower():
                if arg.arg in ['b', 'divisor', 'denominator']:
                    validations.append(f"if {arg.arg} == 0:")
                    validations.append(f"    raise ZeroDivisionError(\"'{arg.arg}' cannot be zero\")")
            
            # 范围检查
            if 'index' in arg.arg.lower() or 'idx' in arg.arg.lower():
                validations.append(f"if {arg.arg} < 0:")
                validations.append(f"    raise ValueError(\"'{arg.arg}' must be non-negative\")")
            
            # 空值检查
            if 'required' in arg.arg.lower() or 'mandatory' in arg.arg.lower():
                validations.append(f"if {arg.arg} is None:")
                validations.append(f"    raise ValueError(\"'{arg.arg}' is required\")")
        
        return validations


def enhance_error_handling(code: str) -> str:
    """便捷函数：增强错误处理"""
    enhancer = ErrorHandlingEnhancer(code)
    return enhancer.enhance_all()


if __name__ == "__main__":
    test_code = """
def divide(a: float, b: float) -> float:
    return a / b

def process_data(data: list) -> dict:
    return {i: v for i, v in enumerate(data)}
"""
    print(enhance_error_handling(test_code))
