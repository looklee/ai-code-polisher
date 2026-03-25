"""
AI Code Polisher - 自动完善 AI 生成的代码
"""
from ai_code_polisher.checker import CodeQualityChecker, check_code
from ai_code_polisher.test_gen import TestGenerator, generate_tests
from ai_code_polisher.doc_gen import DocstringGenerator, generate_docstrings
from ai_code_polisher.error_handler import ErrorHandlingEnhancer, enhance_error_handling

__version__ = "1.0.0"
__all__ = [
    "CodeQualityChecker",
    "check_code",
    "TestGenerator",
    "generate_tests",
    "DocstringGenerator",
    "generate_docstrings",
    "ErrorHandlingEnhancer",
    "enhance_error_handling",
]
