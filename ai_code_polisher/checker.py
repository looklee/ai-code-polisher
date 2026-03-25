"""
AI Code Polisher - 代码质量检查器
"""
import ast
import re
from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum


class IssueType(Enum):
    """问题类型"""
    MISSING_TYPE_HINT = "missing_type_hint"
    MISSING_DOCSTRING = "missing_docstring"
    MISSING_ERROR_HANDLING = "missing_error_handling"
    LONG_FUNCTION = "long_function"
    COMPLEX_CODE = "complex_code"
    DUPLICATE_CODE = "duplicate_code"
    BAD_NAMING = "bad_naming"
    MISSING_IMPORT = "missing_import"
    SECURITY_ISSUE = "security_issue"
    MISSING_TEST = "missing_test"


class Severity(Enum):
    """严重程度"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class CodeIssue:
    """代码问题"""
    type: IssueType
    severity: Severity
    line: int
    column: int
    message: str
    suggestion: str = ""
    code: str = ""


class CodeQualityChecker:
    """代码质量检查器"""
    
    def __init__(self, code: str):
        self.code = code
        self.lines = code.split('\n')
        self.issues: List[CodeIssue] = []
        self.tree = None
        
        try:
            self.tree = ast.parse(code)
        except SyntaxError as e:
            self.issues.append(CodeIssue(
                type=IssueType.SECURITY_ISSUE,
                severity=Severity.CRITICAL,
                line=e.lineno or 0,
                column=e.offset or 0,
                message=f"Syntax error: {e.msg}",
                suggestion="Fix the syntax error first"
            ))
    
    def check_all(self) -> List[CodeIssue]:
        """执行所有检查"""
        if self.tree is None:
            return self.issues
        
        self._check_type_hints()
        self._check_docstrings()
        self._check_error_handling()
        self._check_function_length()
        self._check_naming()
        self._check_security()
        
        return self.issues
    
    def _check_type_hints(self):
        """检查类型注解"""
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                # 检查返回值
                if node.returns is None:
                    self.issues.append(CodeIssue(
                        type=IssueType.MISSING_TYPE_HINT,
                        severity=Severity.WARNING,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"Function '{node.name}' missing return type hint",
                        suggestion=f"Add -> None or appropriate return type"
                    ))
                
                # 检查参数
                for arg in node.args.args:
                    if arg.arg != 'self' and arg.annotation is None:
                        self.issues.append(CodeIssue(
                            type=IssueType.MISSING_TYPE_HINT,
                            severity=Severity.INFO,
                            line=arg.lineno,
                            column=arg.col_offset,
                            message=f"Argument '{arg.arg}' missing type hint in function '{node.name}'",
                            suggestion=f"Add type hint for '{arg.arg}'"
                        ))
    
    def _check_docstrings(self):
        """检查文档字符串"""
        for node in ast.walk(self.tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                docstring = ast.get_docstring(node)
                if not docstring:
                    self.issues.append(CodeIssue(
                        type=IssueType.MISSING_DOCSTRING,
                        severity=Severity.WARNING,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"{'Function' if isinstance(node, ast.FunctionDef) else 'Class'} '{node.name}' missing docstring",
                        suggestion=f"Add docstring for '{node.name}'"
                    ))
    
    def _check_error_handling(self):
        """检查错误处理"""
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                # 检查是否有 try-except
                has_try = any(
                    isinstance(child, ast.Try)
                    for child in ast.walk(node)
                )
                
                # 检查是否有危险操作
                has_risky_op = False
                for child in ast.walk(node):
                    if isinstance(child, ast.BinOp) and isinstance(child.op, ast.Div):
                        has_risky_op = True
                        break
                    if isinstance(child, ast.Subscript):
                        has_risky_op = True
                        break
                    if isinstance(child, ast.Attribute) and child.attr in ['open', 'connect', 'execute']:
                        has_risky_op = True
                        break
                
                if has_risky_op and not has_try:
                    self.issues.append(CodeIssue(
                        type=IssueType.MISSING_ERROR_HANDLING,
                        severity=Severity.WARNING,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"Function '{node.name}' has risky operations but no error handling",
                        suggestion="Add try-except block to handle potential errors"
                    ))
    
    def _check_function_length(self):
        """检查函数长度"""
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                # 计算函数行数
                if hasattr(node, 'end_lineno') and hasattr(node, 'lineno'):
                    func_length = node.end_lineno - node.lineno + 1
                else:
                    # 估算
                    func_length = len([n for n in ast.walk(node) if hasattr(n, 'lineno')])
                
                if func_length > 50:
                    self.issues.append(CodeIssue(
                        type=IssueType.LONG_FUNCTION,
                        severity=Severity.WARNING,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"Function '{node.name}' is too long ({func_length} lines)",
                        suggestion="Consider breaking down into smaller functions"
                    ))
    
    def _check_naming(self):
        """检查命名规范"""
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                # 检查函数名
                if not node.name.islower() and '_' not in node.name:
                    if node.name[0].isupper():
                        # 可能是驼峰命名
                        self.issues.append(CodeIssue(
                            type=IssueType.BAD_NAMING,
                            severity=Severity.INFO,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Function '{node.name}' should use snake_case naming",
                            suggestion=f"Rename to '{self._to_snake_case(node.name)}'"
                        ))
            
            if isinstance(node, ast.Name):
                # 检查变量名
                if node.id in ['l', 'O', 'I']:
                    self.issues.append(CodeIssue(
                        type=IssueType.BAD_NAMING,
                        severity=Severity.INFO,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"Variable name '{node.id}' is ambiguous",
                        suggestion="Use a more descriptive name"
                    ))
    
    def _check_security(self):
        """检查安全问题"""
        # 检查硬编码密码
        password_pattern = r'(?i)(password|passwd|pwd|secret|token)\s*=\s*["\'][^"\']+["\']'
        for i, line in enumerate(self.lines, 1):
            if re.search(password_pattern, line):
                self.issues.append(CodeIssue(
                    type=IssueType.SECURITY_ISSUE,
                    severity=Severity.CRITICAL,
                    line=i,
                    column=0,
                    message="Hardcoded password/secret detected",
                    suggestion="Use environment variables or secure configuration",
                    code=line.strip()
                ))
        
        # 检查 eval/exec 使用
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in ['eval', 'exec']:
                    self.issues.append(CodeIssue(
                        type=IssueType.SECURITY_ISSUE,
                        severity=Severity.ERROR,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"Use of {node.func.id}() is dangerous",
                        suggestion="Avoid eval/exec, use safer alternatives"
                    ))
    
    def _to_snake_case(self, name: str) -> str:
        """转换为 snake_case"""
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
    
    def get_report(self) -> str:
        """生成检查报告"""
        if not self.issues:
            return "✅ No issues found!"
        
        report = []
        report.append(f"Found {len(self.issues)} issue(s):\n")
        
        # 按严重程度分组
        by_severity = {}
        for issue in self.issues:
            if issue.severity not in by_severity:
                by_severity[issue.severity] = []
            by_severity[issue.severity].append(issue)
        
        icons = {
            Severity.CRITICAL: "🔴",
            Severity.ERROR: "❌",
            Severity.WARNING: "⚠️",
            Severity.INFO: "ℹ️"
        }
        
        for severity in [Severity.CRITICAL, Severity.ERROR, Severity.WARNING, Severity.INFO]:
            if severity in by_severity:
                report.append(f"\n{icons[severity]} {severity.value.upper()} ({len(by_severity[severity])}):")
                for issue in by_severity[severity]:
                    report.append(f"  Line {issue.line}: {issue.message}")
                    if issue.suggestion:
                        report.append(f"    💡 Suggestion: {issue.suggestion}")
        
        return '\n'.join(report)


def check_code(code: str) -> str:
    """便捷函数：检查代码并返回报告"""
    checker = CodeQualityChecker(code)
    checker.check_all()
    return checker.get_report()


if __name__ == "__main__":
    # 测试示例
    test_code = """
def divide(a, b):
    password = "secret123"
    return a / b

def processData(data):
    result = eval(data)
    return result
"""
    
    print(check_code(test_code))
