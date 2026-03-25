"""
AI Code Polisher - 文档完善器
自动为代码生成完整的文档字符串和注释
"""
import ast
import re
from typing import List, Dict, Any, Optional


class DocstringGenerator:
    """文档字符串生成器"""
    
    def __init__(self, code: str):
        self.code = code
        self.tree = ast.parse(code)
    
    def generate_all(self) -> str:
        """为所有函数生成文档"""
        lines = []
        
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                if node.name.startswith('_'):
                    continue
                
                existing_doc = ast.get_docstring(node)
                if existing_doc:
                    continue
                
                docstring = self._generate_docstring(node)
                lines.append(f"\n# Suggested docstring for '{node.name}':")
                lines.append(docstring)
            
            elif isinstance(node, ast.ClassDef):
                existing_doc = ast.get_docstring(node)
                if not existing_doc:
                    docstring = self._generate_class_docstring(node)
                    lines.append(f"\n# Suggested docstring for class '{node.name}':")
                    lines.append(docstring)
        
        return '\n'.join(lines)
    
    def _generate_docstring(self, node: ast.FunctionDef) -> str:
        """生成函数文档字符串"""
        lines = []
        lines.append('"""')
        
        # 函数描述
        description = self._generate_description(node.name, node.args)
        lines.append(description)
        lines.append('')
        
        # 参数说明
        if node.args.args:
            lines.append('Args:')
            for arg in node.args.args:
                if arg.arg == 'self':
                    continue
                
                arg_type = self._get_type_annotation(arg.annotation)
                arg_desc = self._generate_arg_description(arg.arg, arg_type)
                lines.append(f'    {arg.arg}: {arg_desc}')
            lines.append('')
        
        # 返回值说明
        if node.returns:
            return_type = self._get_type_annotation(node.returns)
            lines.append(f'Returns:')
            lines.append(f'    {return_type}: {self._generate_return_description(node)}')
            lines.append('')
        
        # 异常说明
        raises = self._detect_exceptions(node)
        if raises:
            lines.append('Raises:')
            for exc in raises:
                lines.append(f'    {exc}: {self._generate_exception_description(exc)}')
            lines.append('')
        
        # 示例
        lines.append('Example:')
        lines.append(f'    >>> {self._generate_example(node)}')
        lines.append('"""')
        
        return '\n'.join(lines)
    
    def _generate_class_docstring(self, node: ast.ClassDef) -> str:
        """生成类文档字符串"""
        lines = []
        lines.append('"""')
        lines.append(f'{node.name} class.')
        lines.append('')
        lines.append('Attributes:')
        
        # 查找 __init__ 方法的参数
        init_method = None
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == '__init__':
                init_method = item
                break
        
        if init_method and init_method.args.args:
            for arg in init_method.args.args:
                if arg.arg == 'self':
                    continue
                arg_type = self._get_type_annotation(arg.annotation)
                lines.append(f'    {arg.arg}: {self._generate_arg_description(arg.arg, arg_type)}')
        
        lines.append('"""')
        return '\n'.join(lines)
    
    def _generate_description(self, name: str, args: ast.arguments) -> str:
        """生成函数描述"""
        # 根据函数名和参数推测功能
        name_lower = name.lower()
        
        if 'add' in name_lower:
            return "Add two or more values together."
        elif 'subtract' in name_lower or 'sub' in name_lower:
            return "Subtract one value from another."
        elif 'multiply' in name_lower or 'mul' in name_lower:
            return "Multiply two or more values."
        elif 'divide' in name_lower or 'div' in name_lower:
            return "Divide one value by another."
        elif 'get' in name_lower:
            return f"Get a {name.replace('get_', '')} value."
        elif 'set' in name_lower:
            return f"Set a {name.replace('set_', '')} value."
        elif 'create' in name_lower:
            return f"Create a new {name.replace('create_', '')}."
        elif 'delete' in name_lower or 'remove' in name_lower:
            return f"Delete or remove a {name.replace('delete_', '').replace('remove_', '')}."
        elif 'check' in name_lower or 'validate' in name_lower:
            return f"Check or validate {name.replace('check_', '').replace('validate_', '')}."
        elif 'parse' in name_lower:
            return f"Parse input and return structured data."
        elif 'format' in name_lower:
            return f"Format input into a specific structure."
        elif 'load' in name_lower:
            return f"Load data from a source."
        elif 'save' in name_lower:
            return f"Save data to a destination."
        elif 'read' in name_lower:
            return f"Read data from a source."
        elif 'write' in name_lower:
            return f"Write data to a destination."
        elif 'calculate' in name_lower or 'compute' in name_lower:
            return f"Calculate or compute a result."
        elif 'process' in name_lower:
            return f"Process input data."
        elif 'transform' in name_lower or 'convert' in name_lower:
            return f"Transform or convert input to another format."
        elif 'find' in name_lower or 'search' in name_lower:
            return f"Find or search for specific data."
        elif 'sort' in name_lower:
            return f"Sort data in a specific order."
        elif 'filter' in name_lower:
            return f"Filter data based on criteria."
        elif 'count' in name_lower:
            return f"Count items or occurrences."
        elif 'sum' in name_lower:
            return f"Calculate the sum of values."
        elif 'max' in name_lower:
            return f"Find the maximum value."
        elif 'min' in name_lower:
            return f"Find the minimum value."
        elif 'average' in name_lower or 'avg' in name_lower:
            return f"Calculate the average value."
        elif 'initialize' in name_lower or 'init' in name_lower:
            return f"Initialize and setup resources."
        elif 'cleanup' in name_lower or 'close' in name_lower:
            return f"Cleanup and release resources."
        elif 'run' in name_lower or 'execute' in name_lower:
            return f"Run or execute the main logic."
        elif 'start' in name_lower:
            return f"Start a process or service."
        elif 'stop' in name_lower:
            return f"Stop a process or service."
        elif 'update' in name_lower:
            return f"Update existing data."
        elif 'delete' in name_lower:
            return f"Delete data."
        elif 'connect' in name_lower:
            return f"Establish a connection."
        elif 'disconnect' in name_lower:
            return f"Close a connection."
        elif 'send' in name_lower:
            return f"Send data to a destination."
        elif 'receive' in name_lower or 'recv' in name_lower:
            return f"Receive data from a source."
        elif 'encode' in name_lower:
            return f"Encode data into a specific format."
        elif 'decode' in name_lower:
            return f"Decode data from a specific format."
        elif 'encrypt' in name_lower:
            return f"Encrypt data for security."
        elif 'decrypt' in name_lower:
            return f"Decrypt encrypted data."
        elif 'hash' in name_lower:
            return f"Generate a hash value."
        elif 'verify' in name_lower:
            return f"Verify authenticity or validity."
        elif 'authenticate' in name_lower or 'auth' in name_lower:
            return f"Authenticate a user or request."
        elif 'authorize' in name_lower:
            return f"Authorize access to resources."
        elif 'log' in name_lower:
            return f"Log information for debugging or auditing."
        elif 'print' in name_lower:
            return f"Print output to console or file."
        elif 'display' in name_lower:
            return f"Display information to the user."
        elif 'render' in name_lower:
            return f"Render content for display."
        elif 'build' in name_lower:
            return f"Build or construct an object."
        elif 'parse' in name_lower:
            return f"Parse and analyze input."
        elif 'validate' in name_lower:
            return f"Validate input data."
        elif 'normalize' in name_lower:
            return f"Normalize data to a standard format."
        elif 'aggregate' in name_lower:
            return f"Aggregate data from multiple sources."
        elif 'merge' in name_lower:
            return f"Merge multiple data sets."
        elif 'split' in name_lower:
            return f"Split data into parts."
        elif 'join' in name_lower:
            return f"Join data elements together."
        elif 'reverse' in name_lower:
            return f"Reverse the order of data."
        elif 'flatten' in name_lower:
            return f"Flatten nested data structures."
        elif 'group' in name_lower:
            return f"Group data by criteria."
        elif 'map' in name_lower:
            return f"Map values using a function."
        elif 'reduce' in name_lower:
            return f"Reduce data to a single value."
        elif 'iterate' in name_lower or 'iter' in name_lower:
            return f"Iterate over data."
        elif 'generate' in name_lower:
            return f"Generate data or values."
        elif 'sample' in name_lower:
            return f"Sample data from a population."
        elif 'shuffle' in name_lower:
            return f"Shuffle data randomly."
        elif 'random' in name_lower:
            return f"Generate random data."
        elif 'unique' in name_lower:
            return f"Find unique values."
        elif 'duplicate' in name_lower:
            return f"Create duplicates of data."
        elif 'copy' in name_lower:
            return f"Create a copy of data."
        elif 'clone' in name_lower:
            return f"Create a clone of an object."
        elif 'compare' in name_lower:
            return f"Compare two or more values."
        elif 'equal' in name_lower or 'eq' in name_lower:
            return f"Check if values are equal."
        elif 'not_equal' in name_lower or 'neq' in name_lower:
            return f"Check if values are not equal."
        elif 'greater' in name_lower or 'gt' in name_lower:
            return f"Check if a value is greater than another."
        elif 'less' in name_lower or 'lt' in name_lower:
            return f"Check if a value is less than another."
        elif 'contains' in name_lower:
            return f"Check if data contains a value."
        elif 'exists' in name_lower:
            return f"Check if data exists."
        elif 'is_empty' in name_lower or 'isempty' in name_lower:
            return f"Check if data is empty."
        elif 'is_valid' in name_lower or 'isvalid' in name_lower:
            return f"Check if data is valid."
        elif 'is_none' in name_lower or 'isnone' in name_lower:
            return f"Check if a value is None."
        elif 'to_string' in name_lower or 'tostring' in name_lower or 'str' == name_lower:
            return f"Convert data to string representation."
        elif 'to_int' in name_lower or 'toint' in name_lower or 'int' == name_lower:
            return f"Convert data to integer."
        elif 'to_float' in name_lower or 'tofloat' in name_lower or 'float' == name_lower:
            return f"Convert data to float."
        elif 'to_list' in name_lower or 'tolist' in name_lower or 'list' == name_lower:
            return f"Convert data to list."
        elif 'to_dict' in name_lower or 'todict' in name_lower or 'dict' == name_lower:
            return f"Convert data to dictionary."
        elif 'to_tuple' in name_lower or 'totuple' in name_lower or 'tuple' == name_lower:
            return f"Convert data to tuple."
        elif 'to_set' in name_lower or 'toset' in name_lower or 'set' == name_lower:
            return f"Convert data to set."
        elif 'index' in name_lower:
            return f"Get the index of a value."
        elif 'find' in name_lower:
            return f"Find a value in data."
        elif 'count' in name_lower:
            return f"Count occurrences of a value."
        elif 'length' in name_lower or 'len' == name_lower:
            return f"Get the length of data."
        elif 'size' in name_lower:
            return f"Get the size of data."
        elif 'shape' in name_lower:
            return f"Get the shape of data."
        elif 'dimension' in name_lower or 'dim' in name_lower:
            return f"Get the dimensions of data."
        elif 'reshape' in name_lower:
            return f"Reshape data to new dimensions."
        elif 'transpose' in name_lower:
            return f"Transpose data."
        elif 'rotate' in name_lower:
            return f"Rotate data."
        elif 'scale' in name_lower:
            return f"Scale data by a factor."
        elif 'translate' in name_lower:
            return f"Translate data by an offset."
        elif 'crop' in name_lower:
            return f"Crop data to a region."
        elif 'resize' in name_lower:
            return f"Resize data to new dimensions."
        elif 'pad' in name_lower:
            return f"Pad data with values."
        elif 'slice' in name_lower:
            return f"Slice data."
        elif 'concatenate' in name_lower or 'concat' in name_lower:
            return f"Concatenate data."
        elif 'stack' in name_lower:
            return f"Stack data."
        elif 'unstack' in name_lower:
            return f"Unstack data."
        elif 'chunk' in name_lower:
            return f"Split data into chunks."
        elif 'batch' in name_lower:
            return f"Create batches from data."
        elif 'shuffle' in name_lower:
            return f"Shuffle data randomly."
        elif 'sort' in name_lower:
            return f"Sort data."
        elif 'argsort' in name_lower:
            return f"Get indices that would sort data."
        elif 'partition' in name_lower:
            return f"Partition data."
        elif 'select' in name_lower:
            return f"Select elements from data."
        elif 'where' in name_lower:
            return f"Select elements based on condition."
        elif 'mask' in name_lower:
            return f"Apply a mask to data."
        elif 'fill' in name_lower:
            return f"Fill data with values."
        elif 'replace' in name_lower:
            return f"Replace values in data."
        elif 'drop' in name_lower:
            return f"Drop values from data."
        elif 'keep' in name_lower:
            return f"Keep specific values in data."
        elif 'apply' in name_lower:
            return f"Apply a function to data."
        elif 'transform' in name_lower:
            return f"Transform data."
        elif 'pipe' in name_lower:
            return f"Pipe data through functions."
        elif 'chain' in name_lower:
            return f"Chain operations on data."
        elif 'compose' in name_lower:
            return f"Compose functions."
        elif 'partial' in name_lower:
            return f"Create a partial function."
        elif 'curry' in name_lower:
            return f"Curry a function."
        elif 'memoize' in name_lower:
            return f"Memoize a function."
        elif 'cache' in name_lower:
            return f"Cache function results."
        elif 'lazy' in name_lower:
            return f"Create a lazy evaluation."
        elif 'delay' in name_lower:
            return f"Delay execution."
        elif 'defer' in name_lower:
            return f"Defer execution."
        elif 'async' in name_lower:
            return f"Execute asynchronously."
        elif 'sync' in name_lower:
            return f"Synchronize execution."
        elif 'parallel' in name_lower:
            return f"Execute in parallel."
        elif 'sequential' in name_lower:
            return f"Execute sequentially."
        elif 'concurrent' in name_lower:
            return f"Execute concurrently."
        elif 'thread' in name_lower:
            return f"Execute in a thread."
        elif 'process' in name_lower:
            return f"Execute in a process."
        elif 'pool' in name_lower:
            return f"Use a pool of workers."
        elif 'queue' in name_lower:
            return f"Use a queue for data."
        elif 'stack' in name_lower:
            return f"Use a stack for data."
        elif 'heap' in name_lower:
            return f"Use a heap for data."
        elif 'tree' in name_lower:
            return f"Use a tree structure."
        elif 'graph' in name_lower:
            return f"Use a graph structure."
        elif 'linked' in name_lower:
            return f"Use a linked structure."
        elif 'array' in name_lower:
            return f"Use an array structure."
        elif 'matrix' in name_lower:
            return f"Use a matrix structure."
        elif 'tensor' in name_lower:
            return f"Use a tensor structure."
        elif 'vector' in name_lower:
            return f"Use a vector structure."
        elif 'scalar' in name_lower:
            return f"Use a scalar value."
        else:
            return f"{name.replace('_', ' ').capitalize()}."
    
    def _generate_arg_description(self, arg: str, arg_type: str = "") -> str:
        """生成参数描述"""
        arg_lower = arg.lower()
        
        if 'name' in arg_lower or 'user' in arg_lower or 'username' in arg_lower:
            return "The name or username."
        elif 'email' in arg_lower:
            return "The email address."
        elif 'password' in arg_lower or 'passwd' in arg_lower or 'pwd' in arg_lower:
            return "The password."
        elif 'token' in arg_lower:
            return "The authentication token."
        elif 'key' in arg_lower:
            return "The key or identifier."
        elif 'value' in arg_lower or 'val' in arg_lower:
            return "The value."
        elif 'data' in arg_lower:
            return "The data to process."
        elif 'input' in arg_lower or 'inp' in arg_lower:
            return "The input data."
        elif 'output' in arg_lower or 'out' in arg_lower:
            return "The output destination."
        elif 'file' in arg_lower or 'filename' in arg_lower or 'filepath' in arg_lower:
            return "The file path."
        elif 'path' in arg_lower:
            return "The path."
        elif 'url' in arg_lower or 'uri' in arg_lower:
            return "The URL or URI."
        elif 'host' in arg_lower or 'hostname' in arg_lower:
            return "The hostname."
        elif 'port' in arg_lower:
            return "The port number."
        elif 'timeout' in arg_lower:
            return "The timeout in seconds."
        elif 'retry' in arg_lower:
            return "The number of retries."
        elif 'count' in arg_lower or 'num' in arg_lower or 'number' in arg_lower:
            return "The count or number."
        elif 'size' in arg_lower:
            return "The size."
        elif 'length' in arg_lower or 'len' in arg_lower:
            return "The length."
        elif 'width' in arg_lower:
            return "The width."
        elif 'height' in arg_lower:
            return "The height."
        elif 'depth' in arg_lower:
            return "The depth."
        elif 'index' in arg_lower or 'idx' in arg_lower:
            return "The index."
        elif 'start' in arg_lower:
            return "The start value."
        elif 'end' in arg_lower:
            return "The end value."
        elif 'step' in arg_lower:
            return "The step value."
        elif 'limit' in arg_lower:
            return "The limit."
        elif 'offset' in arg_lower:
            return "The offset."
        elif 'page' in arg_lower:
            return "The page number."
        elif 'page_size' in arg_lower or 'pagesize' in arg_lower:
            return "The page size."
        elif 'sort' in arg_lower:
            return "The sort order."
        elif 'order' in arg_lower:
            return "The order."
        elif 'filter' in arg_lower:
            return "The filter criteria."
        elif 'query' in arg_lower:
            return "The query string."
        elif 'search' in arg_lower:
            return "The search term."
        elif 'pattern' in arg_lower:
            return "The pattern."
        elif 'regex' in arg_lower or 'regexp' in arg_lower:
            return "The regular expression."
        elif 'flags' in arg_lower:
            return "The flags."
        elif 'options' in arg_lower or 'opts' in arg_lower:
            return "The options."
        elif 'config' in arg_lower or 'cfg' in arg_lower:
            return "The configuration."
        elif 'settings' in arg_lower:
            return "The settings."
        elif 'params' in arg_lower or 'parameters' in arg_lower:
            return "The parameters."
        elif 'args' in arg_lower or 'arguments' in arg_lower:
            return "The arguments."
        elif 'kwargs' in arg_lower or 'keyword' in arg_lower:
            return "The keyword arguments."
        elif 'callback' in arg_lower or 'cb' in arg_lower:
            return "The callback function."
        elif 'handler' in arg_lower:
            return "The handler function."
        elif 'listener' in arg_lower:
            return "The listener."
        elif 'observer' in arg_lower:
            return "The observer."
        elif 'subscriber' in arg_lower:
            return "The subscriber."
        elif 'publisher' in arg_lower:
            return "The publisher."
        elif 'sender' in arg_lower:
            return "The sender."
        elif 'receiver' in arg_lower or 'recv' in arg_lower:
            return "The receiver."
        elif 'client' in arg_lower:
            return "The client."
        elif 'server' in arg_lower:
            return "The server."
        elif 'connection' in arg_lower or 'conn' in arg_lower:
            return "The connection."
        elif 'socket' in arg_lower:
            return "The socket."
        elif 'stream' in arg_lower:
            return "The stream."
        elif 'buffer' in arg_lower:
            return "The buffer."
        elif 'reader' in arg_lower:
            return "The reader."
        elif 'writer' in arg_lower:
            return "The writer."
        elif 'context' in arg_lower or 'ctx' in arg_lower:
            return "The context."
        elif 'session' in arg_lower:
            return "The session."
        elif 'transaction' in arg_lower or 'tx' in arg_lower:
            return "The transaction."
        elif 'lock' in arg_lower:
            return "The lock."
        elif 'mutex' in arg_lower:
            return "The mutex."
        elif 'semaphore' in arg_lower:
            return "The semaphore."
        elif 'event' in arg_lower:
            return "The event."
        elif 'signal' in arg_lower:
            return "The signal."
        elif 'message' in arg_lower or 'msg' in arg_lower:
            return "The message."
        elif 'request' in arg_lower or 'req' in arg_lower:
            return "The request."
        elif 'response' in arg_lower or 'resp' in arg_lower:
            return "The response."
        elif 'error' in arg_lower or 'err' in arg_lower:
            return "The error."
        elif 'exception' in arg_lower or 'exc' in arg_lower:
            return "The exception."
        elif 'result' in arg_lower:
            return "The result."
        elif 'status' in arg_lower:
            return "The status."
        elif 'state' in arg_lower:
            return "The state."
        elif 'mode' in arg_lower:
            return "The mode."
        elif 'format' in arg_lower or 'fmt' in arg_lower:
            return "The format."
        elif 'encoding' in arg_lower:
            return "The encoding."
        elif 'locale' in arg_lower:
            return "The locale."
        elif 'timezone' in arg_lower or 'tz' in arg_lower:
            return "The timezone."
        elif 'language' in arg_lower or 'lang' in arg_lower:
            return "The language."
        elif 'currency' in arg_lower:
            return "The currency."
        elif 'amount' in arg_lower:
            return "The amount."
        elif 'price' in arg_lower:
            return "The price."
        elif 'cost' in arg_lower:
            return "The cost."
        elif 'tax' in arg_lower:
            return "The tax."
        elif 'discount' in arg_lower:
            return "The discount."
        elif 'rate' in arg_lower:
            return "The rate."
        elif 'ratio' in arg_lower:
            return "The ratio."
        elif 'percentage' in arg_lower or 'percent' in arg_lower:
            return "The percentage."
        elif 'probability' in arg_lower or 'prob' in arg_lower:
            return "The probability."
        elif 'threshold' in arg_lower:
            return "The threshold."
        elif 'tolerance' in arg_lower:
            return "The tolerance."
        elif 'precision' in arg_lower:
            return "The precision."
        elif 'accuracy' in arg_lower:
            return "The accuracy."
        elif 'scale' in arg_lower:
            return "The scale."
        elif 'factor' in arg_lower:
            return "The factor."
        elif 'multiplier' in arg_lower:
            return "The multiplier."
        elif 'divisor' in arg_lower:
            return "The divisor."
        elif 'operand' in arg_lower:
            return "The operand."
        elif 'operator' in arg_lower:
            return "The operator."
        elif 'expression' in arg_lower or 'expr' in arg_lower:
            return "The expression."
        elif 'statement' in arg_lower or 'stmt' in arg_lower:
            return "The statement."
        elif 'block' in arg_lower:
            return "The block."
        elif 'line' in arg_lower:
            return "The line."
        elif 'column' in arg_lower or 'col' in arg_lower:
            return "The column."
        elif 'row' in arg_lower:
            return "The row."
        elif 'cell' in arg_lower:
            return "The cell."
        elif 'range' in arg_lower:
            return "The range."
        elif 'interval' in arg_lower:
            return "The interval."
        elif 'period' in arg_lower:
            return "The period."
        elif 'duration' in arg_lower:
            return "The duration."
        elif 'frequency' in arg_lower or 'freq' in arg_lower:
            return "The frequency."
        elif 'sample' in arg_lower:
            return "The sample."
        elif 'population' in arg_lower:
            return "The population."
        elif 'distribution' in arg_lower:
            return "The distribution."
        elif 'mean' in arg_lower:
            return "The mean."
        elif 'median' in arg_lower:
            return "The median."
        elif 'mode' in arg_lower:
            return "The mode."
        elif 'variance' in arg_lower:
            return "The variance."
        elif 'deviation' in arg_lower or 'std' in arg_lower:
            return "The standard deviation."
        elif 'correlation' in arg_lower:
            return "The correlation."
        elif 'covariance' in arg_lower:
            return "The covariance."
        elif 'weight' in arg_lower:
            return "The weight."
        elif 'bias' in arg_lower:
            return "The bias."
        elif 'gradient' in arg_lower or 'grad' in arg_lower:
            return "The gradient."
        elif 'loss' in arg_lower:
            return "The loss."
        elif 'cost' in arg_lower:
            return "The cost."
        elif 'reward' in arg_lower:
            return "The reward."
        elif 'penalty' in arg_lower:
            return "The penalty."
        elif 'constraint' in arg_lower:
            return "The constraint."
        elif 'objective' in arg_lower:
            return "The objective."
        elif 'goal' in arg_lower:
            return "The goal."
        elif 'target' in arg_lower:
            return "The target."
        elif 'source' in arg_lower:
            return "The source."
        elif 'destination' in arg_lower or 'dest' in arg_lower:
            return "The destination."
        elif 'origin' in arg_lower:
            return "The origin."
        elif 'center' in arg_lower or 'centre' in arg_lower:
            return "The center."
        elif 'position' in arg_lower or 'pos' in arg_lower:
            return "The position."
        elif 'location' in arg_lower or 'loc' in arg_lower:
            return "The location."
        elif 'coordinate' in arg_lower or 'coord' in arg_lower:
            return "The coordinate."
        elif 'direction' in arg_lower or 'dir' in arg_lower:
            return "The direction."
        elif 'angle' in arg_lower:
            return "The angle."
        elif 'distance' in arg_lower or 'dist' in arg_lower:
            return "The distance."
        elif 'speed' in arg_lower:
            return "The speed."
        elif 'velocity' in arg_lower:
            return "The velocity."
        elif 'acceleration' in arg_lower or 'accel' in arg_lower:
            return "The acceleration."
        elif 'force' in arg_lower:
            return "The force."
        elif 'energy' in arg_lower:
            return "The energy."
        elif 'power' in arg_lower:
            return "The power."
        elif 'work' in arg_lower:
            return "The work."
        elif 'heat' in arg_lower:
            return "The heat."
        elif 'temperature' in arg_lower or 'temp' in arg_lower:
            return "The temperature."
        elif 'pressure' in arg_lower:
            return "The pressure."
        elif 'volume' in arg_lower:
            return "The volume."
        elif 'density' in arg_lower:
            return "The density."
        elif 'mass' in arg_lower:
            return "The mass."
        elif 'weight' in arg_lower:
            return "The weight."
        elif 'time' in arg_lower or 't' == arg_lower:
            return "The time."
        elif 'date' in arg_lower:
            return "The date."
        elif 'datetime' in arg_lower or 'dt' in arg_lower:
            return "The datetime."
        elif 'timestamp' in arg_lower or 'ts' in arg_lower:
            return "The timestamp."
        elif 'year' in arg_lower or 'y' == arg_lower:
            return "The year."
        elif 'month' in arg_lower or 'm' == arg_lower:
            return "The month."
        elif 'day' in arg_lower or 'd' == arg_lower:
            return "The day."
        elif 'hour' in arg_lower or 'h' == arg_lower:
            return "The hour."
        elif 'minute' in arg_lower or 'min' in arg_lower:
            return "The minute."
        elif 'second' in arg_lower or 's' == arg_lower:
            return "The second."
        elif 'millisecond' in arg_lower or 'ms' in arg_lower:
            return "The millisecond."
        elif 'microsecond' in arg_lower or 'us' in arg_lower:
            return "The microsecond."
        elif 'nanosecond' in arg_lower or 'ns' in arg_lower:
            return "The nanosecond."
        elif 'weekday' in arg_lower:
            return "The weekday."
        elif 'weekend' in arg_lower:
            return "The weekend."
        elif 'quarter' in arg_lower:
            return "The quarter."
        elif 'semester' in arg_lower:
            return "The semester."
        elif 'year' in arg_lower:
            return "The year."
        elif 'decade' in arg_lower:
            return "The decade."
        elif 'century' in arg_lower:
            return "The century."
        elif 'millennium' in arg_lower:
            return "The millennium."
        elif 'era' in arg_lower:
            return "The era."
        elif 'age' in arg_lower:
            return "The age."
        elif 'period' in arg_lower:
            return "The period."
        elif 'epoch' in arg_lower:
            return "The epoch."
        elif 'season' in arg_lower:
            return "The season."
        elif 'holiday' in arg_lower:
            return "The holiday."
        elif 'vacation' in arg_lower:
            return "The vacation."
        elif 'event' in arg_lower:
            return "The event."
        elif 'occasion' in arg_lower:
            return "The occasion."
        elif 'ceremony' in arg_lower:
            return "The ceremony."
        elif 'celebration' in arg_lower:
            return "The celebration."
        elif 'festival' in arg_lower:
            return "The festival."
        elif 'conference' in arg_lower:
            return "The conference."
        elif 'meeting' in arg_lower:
            return "The meeting."
        elif 'appointment' in arg_lower:
            return "The appointment."
        elif 'schedule' in arg_lower:
            return "The schedule."
        elif 'calendar' in arg_lower:
            return "The calendar."
        elif 'agenda' in arg_lower:
            return "The agenda."
        elif 'plan' in arg_lower:
            return "The plan."
        elif 'strategy' in arg_lower:
            return "The strategy."
        elif 'tactic' in arg_lower:
            return "The tactic."
        elif 'method' in arg_lower:
            return "The method."
        elif 'technique' in arg_lower:
            return "The technique."
        elif 'approach' in arg_lower:
            return "The approach."
        elif 'way' in arg_lower:
            return "The way."
        elif 'manner' in arg_lower:
            return "The manner."
        elif 'style' in arg_lower:
            return "The style."
        elif 'format' in arg_lower:
            return "The format."
        elif 'template' in arg_lower:
            return "The template."
        elif 'pattern' in arg_lower:
            return "The pattern."
        elif 'model' in arg_lower:
            return "The model."
        elif 'schema' in arg_lower:
            return "The schema."
        elif 'structure' in arg_lower:
            return "The structure."
        elif 'organization' in arg_lower or 'organisation' in arg_lower:
            return "The organization."
        elif 'arrangement' in arg_lower:
            return "The arrangement."
        elif 'layout' in arg_lower:
            return "The layout."
        elif 'design' in arg_lower:
            return "The design."
        elif 'architecture' in arg_lower:
            return "The architecture."
        elif 'framework' in arg_lower:
            return "The framework."
        elif 'platform' in arg_lower:
            return "The platform."
        elif 'system' in arg_lower:
            return "The system."
        elif 'component' in arg_lower:
            return "The component."
        elif 'module' in arg_lower:
            return "The module."
        elif 'package' in arg_lower:
            return "The package."
        elif 'library' in arg_lower:
            return "The library."
        elif 'dependency' in arg_lower:
            return "The dependency."
        elif 'requirement' in arg_lower:
            return "The requirement."
        elif 'specification' in arg_lower or 'spec' in arg_lower:
            return "The specification."
        elif 'documentation' in arg_lower or 'doc' in arg_lower:
            return "The documentation."
        elif 'manual' in arg_lower:
            return "The manual."
        elif 'guide' in arg_lower:
            return "The guide."
        elif 'tutorial' in arg_lower:
            return "The tutorial."
        elif 'example' in arg_lower:
            return "The example."
        elif 'sample' in arg_lower:
            return "The sample."
        elif 'demo' in arg_lower:
            return "The demo."
        elif 'prototype' in arg_lower:
            return "The prototype."
        elif 'mockup' in arg_lower:
            return "The mockup."
        elif 'wireframe' in arg_lower:
            return "The wireframe."
        elif 'draft' in arg_lower:
            return "The draft."
        elif 'version' in arg_lower or 'ver' in arg_lower:
            return "The version."
        elif 'revision' in arg_lower or 'rev' in arg_lower:
            return "The revision."
        elif 'release' in arg_lower:
            return "The release."
        elif 'build' in arg_lower:
            return "The build."
        elif 'deploy' in arg_lower:
            return "The deploy."
        elif 'environment' in arg_lower or 'env' in arg_lower:
            return "The environment."
        elif 'configuration' in arg_lower or 'config' in arg_lower:
            return "The configuration."
        elif 'setting' in arg_lower:
            return "The setting."
        elif 'option' in arg_lower:
            return "The option."
        elif 'parameter' in arg_lower or 'param' in arg_lower:
            return "The parameter."
        elif 'argument' in arg_lower or 'arg' in arg_lower:
            return "The argument."
        elif 'input' in arg_lower:
            return "The input."
        elif 'output' in arg_lower:
            return "The output."
        elif 'result' in arg_lower:
            return "The result."
        elif 'outcome' in arg_lower:
            return "The outcome."
        elif 'effect' in arg_lower:
            return "The effect."
        elif 'impact' in arg_lower:
            return "The impact."
        elif 'influence' in arg_lower:
            return "The influence."
        elif 'consequence' in arg_lower:
            return "The consequence."
        elif 'implication' in arg_lower:
            return "The implication."
        elif 'significance' in arg_lower:
            return "The significance."
        elif 'importance' in arg_lower:
            return "The importance."
        elif 'relevance' in arg_lower:
            return "The relevance."
        elif 'priority' in arg_lower:
            return "The priority."
        elif 'urgency' in arg_lower:
            return "The urgency."
        elif 'severity' in arg_lower:
            return "The severity."
        elif 'criticality' in arg_lower:
            return "The criticality."
        elif 'risk' in arg_lower:
            return "The risk."
        elif 'issue' in arg_lower:
            return "The issue."
        elif 'problem' in arg_lower:
            return "The problem."
        elif 'challenge' in arg_lower:
            return "The challenge."
        elif 'obstacle' in arg_lower:
            return "The obstacle."
        elif 'barrier' in arg_lower:
            return "The barrier."
        elif 'constraint' in arg_lower:
            return "The constraint."
        elif 'limitation' in arg_lower:
            return "The limitation."
        elif 'restriction' in arg_lower:
            return "The restriction."
        elif 'rule' in arg_lower:
            return "The rule."
        elif 'regulation' in arg_lower:
            return "The regulation."
        elif 'policy' in arg_lower:
            return "The policy."
        elif 'procedure' in arg_lower:
            return "The procedure."
        elif 'process' in arg_lower:
            return "The process."
        elif 'workflow' in arg_lower:
            return "The workflow."
        elif 'pipeline' in arg_lower:
            return "The pipeline."
        elif 'stage' in arg_lower:
            return "The stage."
        elif 'phase' in arg_lower:
            return "The phase."
        elif 'step' in arg_lower:
            return "The step."
        elif 'task' in arg_lower:
            return "The task."
        elif 'activity' in arg_lower:
            return "The activity."
        elif 'action' in arg_lower:
            return "The action."
        elif 'operation' in arg_lower or 'op' in arg_lower:
            return "The operation."
        elif 'function' in arg_lower or 'func' in arg_lower:
            return "The function."
        elif 'method' in arg_lower:
            return "The method."
        elif 'procedure' in arg_lower:
            return "The procedure."
        elif 'routine' in arg_lower:
            return "The routine."
        elif 'subroutine' in arg_lower:
            return "The subroutine."
        elif 'procedure' in arg_lower:
            return "The procedure."
        elif 'algorithm' in arg_lower:
            return "The algorithm."
        elif 'formula' in arg_lower:
            return "The formula."
        elif 'equation' in arg_lower:
            return "The equation."
        elif 'expression' in arg_lower:
            return "The expression."
        elif 'statement' in arg_lower:
            return "The statement."
        elif 'instruction' in arg_lower:
            return "The instruction."
        elif 'command' in arg_lower:
            return "The command."
        elif 'directive' in arg_lower:
            return "The directive."
        elif 'order' in arg_lower:
            return "The order."
        elif 'request' in arg_lower:
            return "The request."
        elif 'requirement' in arg_lower:
            return "The requirement."
        elif 'specification' in arg_lower:
            return "The specification."
        elif 'criterion' in arg_lower:
            return "The criterion."
        elif 'standard' in arg_lower:
            return "The standard."
        elif 'benchmark' in arg_lower:
            return "The benchmark."
        elif 'metric' in arg_lower:
            return "The metric."
        elif 'measure' in arg_lower:
            return "The measure."
        elif 'indicator' in arg_lower:
            return "The indicator."
        elif 'signal' in arg_lower:
            return "The signal."
        elif 'sign' in arg_lower:
            return "The sign."
        elif 'symbol' in arg_lower:
            return "The symbol."
        elif 'mark' in arg_lower:
            return "The mark."
        elif 'label' in arg_lower:
            return "The label."
        elif 'tag' in arg_lower:
            return "The tag."
        elif 'keyword' in arg_lower:
            return "The keyword."
        elif 'term' in arg_lower:
            return "The term."
        elif 'word' in arg_lower:
            return "The word."
        elif 'phrase' in arg_lower:
            return "The phrase."
        elif 'sentence' in arg_lower:
            return "The sentence."
        elif 'paragraph' in arg_lower:
            return "The paragraph."
        elif 'section' in arg_lower:
            return "The section."
        elif 'chapter' in arg_lower:
            return "The chapter."
        elif 'part' in arg_lower:
            return "The part."
        elif 'volume' in arg_lower:
            return "The volume."
        elif 'book' in arg_lower:
            return "The book."
        elif 'document' in arg_lower:
            return "The document."
        elif 'file' in arg_lower:
            return "The file."
        elif 'record' in arg_lower:
            return "The record."
        elif 'entry' in arg_lower:
            return "The entry."
        elif 'item' in arg_lower:
            return "The item."
        elif 'element' in arg_lower:
            return "The element."
        elif 'node' in arg_lower:
            return "The node."
        elif 'vertex' in arg_lower:
            return "The vertex."
        elif 'edge' in arg_lower:
            return "The edge."
        elif 'link' in arg_lower:
            return "The link."
        elif 'connection' in arg_lower:
            return "The connection."
        elif 'relationship' in arg_lower:
            return "The relationship."
        elif 'association' in arg_lower:
            return "The association."
        elif 'correlation' in arg_lower:
            return "The correlation."
        elif 'dependency' in arg_lower:
            return "The dependency."
        elif 'dependency' in arg_lower:
            return "The dependency."
        else:
            if arg_type:
                return f"The {arg_type.lower()} value."
            return f"The {arg} value."
    
    def _generate_return_description(self, node: ast.FunctionDef) -> str:
        """生成返回值描述"""
        if node.returns:
            return_type = self._get_type_annotation(node.returns)
            return f"The {return_type.lower()} result."
        return "The result."
    
    def _detect_exceptions(self, node: ast.FunctionDef) -> List[str]:
        """检测可能的异常"""
        exceptions = []
        
        for child in ast.walk(node):
            if isinstance(child, ast.BinOp) and isinstance(child.op, ast.Div):
                exceptions.append("ZeroDivisionError")
            if isinstance(child, ast.Subscript):
                exceptions.append("IndexError")
            if isinstance(child, ast.Attribute):
                if child.attr == 'open':
                    exceptions.append("FileNotFoundError")
                if child.attr in ['connect', 'execute']:
                    exceptions.append("ConnectionError")
        
        return list(set(exceptions))
    
    def _generate_exception_description(self, exc: str) -> str:
        """生成异常描述"""
        descriptions = {
            "ZeroDivisionError": "When division by zero occurs.",
            "IndexError": "When index is out of range.",
            "KeyError": "When key is not found.",
            "ValueError": "When value is invalid.",
            "TypeError": "When type is incorrect.",
            "AttributeError": "When attribute is not found.",
            "FileNotFoundError": "When file is not found.",
            "PermissionError": "When permission is denied.",
            "ConnectionError": "When connection fails.",
            "TimeoutError": "When operation times out.",
            "RuntimeError": "When a runtime error occurs."
        }
        return descriptions.get(exc, f"When {exc.lower()} occurs.")
    
    def _get_type_annotation(self, annotation) -> str:
        """获取类型注解字符串"""
        if annotation is None:
            return "Any"
        if isinstance(annotation, ast.Name):
            return annotation.id
        if isinstance(annotation, ast.Constant):
            return repr(annotation.value)
        if isinstance(annotation, ast.Subscript):
            if isinstance(annotation.value, ast.Name):
                return f"{annotation.value.id}[{self._get_type_annotation(annotation.slice)}]"
        return "Any"
    
    def _generate_example(self, node: ast.FunctionDef) -> str:
        """生成示例调用"""
        args = []
        for arg in node.args.args:
            if arg.arg == 'self':
                continue
            annotation = self._get_type_annotation(arg.annotation)
            args.append(self._get_sample_value(annotation))
        
        return f"{node.name}({', '.join(args)})"
    
    def _get_sample_value(self, annotation: str) -> str:
        """获取示例值"""
        if 'int' in annotation:
            return '0'
        if 'float' in annotation:
            return '0.0'
        if 'str' in annotation:
            return '"example"'
        if 'bool' in annotation:
            return 'True'
        if 'list' in annotation:
            return '[]'
        if 'dict' in annotation:
            return '{}'
        if 'tuple' in annotation:
            return '()'
        if 'set' in annotation:
            return 'set()'
        if 'Optional' in annotation:
            return 'None'
        return 'None'


def generate_docstrings(code: str) -> str:
    """便捷函数：生成文档字符串"""
    generator = DocstringGenerator(code)
    return generator.generate_all()


if __name__ == "__main__":
    test_code = """
def add(a: int, b: int) -> int:
    return a + b

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b
"""
    print(generate_docstrings(test_code))
