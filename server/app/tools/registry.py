"""统一注册自定义工具与 MCP 工具并对外提供默认注册器"""
from typing import List
from pathlib import Path
import os

from langchain_core.tools import BaseTool

from .custom import (
    calculator,
    search,
    get_weather,
    read_file,
    write_file,
    list_dir,
)
from .mcp import load_mcp_tools_from_config


class ToolRegistry:
    """维护工具列表并提供注册与查询能力"""
    def __init__(self):
        """初始化空的工具容器"""
        self.tools: List[BaseTool] = []

    def register(self, tool: BaseTool):
        """注册一个工具到容器"""
        self.tools.append(tool)

    def get_tools(self) -> List[BaseTool]:
        """返回当前已注册的全部工具"""
        return self.tools

    def has_mcp_tools(self) -> bool:
        """判断是否已加载任意 MCP 工具"""
        return any(getattr(t, "name", "").startswith("mcp_") for t in self.tools)


# 默认工具注册
default_registry = ToolRegistry()
default_registry.register(calculator)
default_registry.register(search)
default_registry.register(get_weather)
default_registry.register(read_file)
default_registry.register(write_file)
default_registry.register(list_dir)

# 加载 MCP 工具
mcp_config_path = os.getenv("MCP_CONFIG_PATH", "mcp_config.json")
_cfg_path = Path(mcp_config_path)
if not _cfg_path.is_absolute() and not _cfg_path.exists():
    _server_dir = Path(__file__).resolve().parents[1]
    _candidate1 = _server_dir / mcp_config_path
    if _candidate1.exists():
        _cfg_path = _candidate1
    else:
        _project_root = _server_dir.parent
        _candidate2 = _project_root / mcp_config_path
        if _candidate2.exists():
            _cfg_path = _candidate2
if _cfg_path.exists():
    load_mcp_tools_from_config(default_registry, str(_cfg_path))
