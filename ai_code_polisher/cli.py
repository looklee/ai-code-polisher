"""
AI Code Polisher - CLI 工具
"""
import argparse
import sys
import os
from pathlib import Path

from ai_code_polisher.checker import CodeQualityChecker, check_code
from ai_code_polisher.test_gen import TestGenerator, generate_tests
from ai_code_polisher.doc_gen import DocstringGenerator, generate_docstrings
from ai_code_polisher.error_handler import ErrorHandlingEnhancer, enhance_error_handling


def cmd_check(args):
    """检查代码质量"""
    code = read_file(args.file)
    report = check_code(code)
    print(report)
    return 0 if "❌" not in report and "🔴" not in report else 1


def cmd_test(args):
    """生成测试"""
    code = read_file(args.file)
    tests = generate_tests(code)
    
    if args.output:
        write_file(args.output, tests)
        print(f"✓ Tests written to {args.output}")
    else:
        print(tests)
    return 0


def cmd_doc(args):
    """生成文档"""
    code = read_file(args.file)
    docs = generate_docstrings(code)
    
    if args.output:
        write_file(args.output, docs)
        print(f"✓ Documentation written to {args.output}")
    else:
        print(docs)
    return 0


def cmd_enhance(args):
    """增强错误处理"""
    code = read_file(args.file)
    enhanced = enhance_error_handling(code)
    
    if args.output:
        write_file(args.output, enhanced)
        print(f"✓ Enhanced code written to {args.output}")
    else:
        print(enhanced)
    return 0


def cmd_polish(args):
    """完整抛光（所有检查 + 生成）"""
    code = read_file(args.file)
    
    print("=" * 60)
    print("AI CODE POLISHER - Full Polish Report")
    print("=" * 60)
    
    # 1. 质量检查
    print("\n📊 CODE QUALITY CHECK\n")
    checker = CodeQualityChecker(code)
    issues = checker.check_all()
    print(checker.get_report())
    
    # 2. 生成测试
    if args.tests:
        print("\n\n🧪 GENERATED TESTS\n")
        tests = generate_tests(code)
        print(tests)
        
        if args.output:
            test_file = args.output.replace('.py', '_test.py')
            write_file(test_file, tests)
            print(f"\n✓ Tests written to {test_file}")
    
    # 3. 生成文档
    if args.docs:
        print("\n\n📝 GENERATED DOCUMENTATION\n")
        docs = generate_docstrings(code)
        print(docs)
    
    # 4. 错误处理增强
    if args.enhance:
        print("\n\n🛡️ ERROR HANDLING ENHANCEMENTS\n")
        enhanced = enhance_error_handling(code)
        print(enhanced)
    
    # 总结
    print("\n\n" + "=" * 60)
    print(f"SUMMARY: Found {len(issues)} issue(s)")
    
    critical = sum(1 for i in issues if i.severity.name == "CRITICAL")
    error = sum(1 for i in issues if i.severity.name == "ERROR")
    warning = sum(1 for i in issues if i.severity.name == "WARNING")
    info = sum(1 for i in issues if i.severity.name == "INFO")
    
    print(f"  🔴 Critical: {critical}")
    print(f"  ❌ Error: {error}")
    print(f"  ⚠️  Warning: {warning}")
    print(f"  ℹ️  Info: {info}")
    print("=" * 60)
    
    return 0 if critical == 0 and error == 0 else 1


def read_file(path: str) -> str:
    """读取文件"""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def write_file(path: str, content: str):
    """写入文件"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def main():
    parser = argparse.ArgumentParser(
        description="AI Code Polisher - Automatically improve AI-generated code",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check code quality
  ai-polisher check myfile.py
  
  # Generate tests
  ai-polisher test myfile.py
  
  # Generate documentation
  ai-polisher doc myfile.py
  
  # Enhance error handling
  ai-polisher enhance myfile.py
  
  # Full polish (all features)
  ai-polisher polish myfile.py --tests --docs --enhance
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # check command
    check_parser = subparsers.add_parser('check', help='Check code quality')
    check_parser.add_argument('file', help='File to check')
    check_parser.set_defaults(func=cmd_check)
    
    # test command
    test_parser = subparsers.add_parser('test', help='Generate unit tests')
    test_parser.add_argument('file', help='File to generate tests for')
    test_parser.add_argument('-o', '--output', help='Output file')
    test_parser.set_defaults(func=cmd_test)
    
    # doc command
    doc_parser = subparsers.add_parser('doc', help='Generate documentation')
    doc_parser.add_argument('file', help='File to generate docs for')
    doc_parser.add_argument('-o', '--output', help='Output file')
    doc_parser.set_defaults(func=cmd_doc)
    
    # enhance command
    enhance_parser = subparsers.add_parser('enhance', help='Enhance error handling')
    enhance_parser.add_argument('file', help='File to enhance')
    enhance_parser.add_argument('-o', '--output', help='Output file')
    enhance_parser.set_defaults(func=cmd_enhance)
    
    # polish command
    polish_parser = subparsers.add_parser('polish', help='Full polish (all features)')
    polish_parser.add_argument('file', help='File to polish')
    polish_parser.add_argument('--tests', action='store_true', help='Generate tests')
    polish_parser.add_argument('--docs', action='store_true', help='Generate docs')
    polish_parser.add_argument('--enhance', action='store_true', help='Enhance error handling')
    polish_parser.add_argument('-o', '--output', help='Output file')
    polish_parser.set_defaults(func=cmd_polish)
    
    args = parser.parse_args()
    
    if args.command:
        sys.exit(args.func(args))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
