"""工具定义和注册"""
from langchain.tools import tool
from typing import List
from langchain_core.tools import BaseTool
import os
from pathlib import Path


@tool
def calculator(expression: str) -> str:
    """计算数学表达式
    
    Args:
        expression: 数学表达式,例如 "2 + 3 * 4"
    """
    try:
        result = eval(expression)
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


@tool
def search(query: str) -> str:
    """搜索信息
    
    Args:
        query: 搜索关键词
    """
    return f"搜索 '{query}' 的结果: 这是一个模拟搜索结果"


@tool
def get_weather(city: str) -> str:
    """获取天气信息
    
    Args:
        city: 城市名称
    """
    return f"{city} 的天气: 晴天,温度 25°C"


@tool
def read_file(file_path: str) -> str:
    """读取文件内容
    
    Args:
        file_path: 文件路径,支持相对路径和绝对路径
    """
    try:
        path = Path(file_path)
        if not path.is_absolute():
            # 相对于 workspace 目录
            workspace_root = Path(os.getenv("ALLOWED_ROOT", "workspace"))
            path = workspace_root / path
        
        if not path.exists():
            return f"错误: 文件不存在 - {path}"
        
        if not path.is_file():
            return f"错误: 不是文件 - {path}"
        
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"文件内容:\n{content}"
    
    except Exception as e:
        return f"读取文件错误: {str(e)}"


@tool
def write_file(file_path: str, content: str) -> str:
    """写入文件内容
    
    Args:
        file_path: 文件路径,支持相对路径和绝对路径
        content: 要写入的内容
    """
    try:
        path = Path(file_path)
        if not path.is_absolute():
            # 相对于 workspace 目录
            workspace_root = Path(os.getenv("ALLOWED_ROOT", "workspace"))
            path = workspace_root / path
        
        # 创建父目录
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"成功写入文件: {path}"
    
    except Exception as e:
        return f"写入文件错误: {str(e)}"


@tool
def list_dir(path: str = ".") -> str:
    """列出目录内容
    
    Args:
        path: 目录路径,支持相对或绝对路径; 相对路径相对于 ALLOWED_ROOT
    """
    try:
        root = Path(os.getenv("ALLOWED_ROOT", "workspace"))
        target = Path(path)
        if not target.is_absolute():
            target = root / target
        target = target.resolve()

        # 安全边界: 只能在 ALLOWED_ROOT 内
        root_abs = root.resolve()
        try:
            target.relative_to(root_abs)
        except Exception:
            return f"错误: 路径越界 - {target} 不在 {root_abs} 内"

        if not target.exists():
            return f"错误: 路径不存在 - {target}"
        if not target.is_dir():
            return f"错误: 不是目录 - {target}"

        entries = []
        for p in sorted(target.iterdir()):
            kind = "[D]" if p.is_dir() else "[F]"
            entries.append(f"{kind} {p.name}")
        listing = "\n".join(entries) if entries else "(空)"
        rel = "." if target == root_abs else str(target.relative_to(root_abs))
        return f"目录: {rel}\n{listing}"
    except Exception as e:
        return f"列目录错误: {str(e)}"


class ToolRegistry:
    """工具注册器"""
    
    def __init__(self):
        self.tools: List[BaseTool] = []
    
    def register(self, tool: BaseTool):
        """注册工具"""
        self.tools.append(tool)
    
    def get_tools(self) -> List[BaseTool]:
        """获取所有工具"""
        return self.tools


# 默认工具注册
default_registry = ToolRegistry()
default_registry.register(calculator)
default_registry.register(search)
default_registry.register(get_weather)
default_registry.register(read_file)
default_registry.register(write_file)
default_registry.register(list_dir)
