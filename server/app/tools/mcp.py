"""加载 MCP 服务、自动发现工具并注入参数 Schema"""
import os
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, create_model


def _resolve_config_path(json_path: str) -> Optional[Path]:
    """解析并定位 MCP 配置文件的实际路径"""
    cfg = Path(json_path)
    if cfg.is_absolute() and cfg.exists():
        return cfg
    # server/ sibling search
    server_dir = Path(__file__).resolve().parents[1]
    cand1 = server_dir / json_path
    if cand1.exists():
        return cand1
    proj_root = server_dir.parent
    cand2 = proj_root / json_path
    if cand2.exists():
        return cand2
    return cfg if cfg.exists() else None


def _jsonschema_to_pydantic_model(tool_name: str, schema: Optional[Dict[str, Any]]):
    """将 JSON Schema 转换为 Pydantic 模型以供工具参数约束"""
    if not schema or not isinstance(schema, dict):
        return None
    if schema.get("type") != "object":
        return None
    properties: Dict[str, Any] = schema.get("properties", {}) or {}
    required = set(schema.get("required", []) or [])

    fields: Dict[str, Tuple[Any, Any]] = {}
    for key, prop in properties.items():
        ptype = (prop or {}).get("type")
        if ptype == "string":
            py_type = str
        elif ptype == "number":
            py_type = float
        elif ptype == "integer":
            py_type = int
        elif ptype == "boolean":
            py_type = bool
        else:
            py_type = Any
        default = ... if key in required else None
        fields[key] = (py_type, default)

    if not fields:
        return None

    model_name = f"Args_{tool_name.replace('-', '_')}"
    try:
        return create_model(model_name, **fields, __base__=BaseModel)  # type: ignore[arg-type]
    except Exception:
        return None


def _create_mcp_tool_wrapper(server_name: str, command: str, args: list, tool_name: str, args_schema: Optional[type[BaseModel]] = None):
    """创建带可选参数 Schema 的 LangChain 工具包装器"""
    def tool_func(**kwargs) -> str:
        try:
            from mcp import ClientSession, StdioServerParameters
            from mcp.client.stdio import stdio_client
            import asyncio

            async def run_mcp_tool():
                params = StdioServerParameters(command=command, args=args)
                async with stdio_client(params) as (read, write):
                    async with ClientSession(read, write) as session:
                        await session.initialize()
                        result = await session.call_tool(tool_name, arguments=kwargs)
                        return str(result.content[0].text if result.content else "")

            return asyncio.run(run_mcp_tool())
        except Exception as e:
            return f"MCP 工具执行错误: {str(e)}"

    tool_kwargs = {
        "func": tool_func,
        "name": f"mcp_{server_name}_{tool_name}",
        "description": f"MCP 工具: {tool_name} (来自 {server_name} 服务器)",
    }
    if args_schema is not None:
        return StructuredTool(**tool_kwargs, args_schema=args_schema)
    else:
        return StructuredTool.from_function(**tool_kwargs)


async def _discover_tools(command: str, args: List[str]):
    """调用 MCP list_tools 自动发现工具名称与输入 Schema"""
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def run():
        params = StdioServerParameters(command=command, args=args)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools_list = await session.list_tools()
                infos = []
                for t in getattr(tools_list, "tools", []) or []:
                    name = getattr(t, "name", None)
                    if not name:
                        continue
                    input_schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None)
                    if input_schema is None and hasattr(t, "model_dump"):
                        try:
                            md = t.model_dump()
                            input_schema = md.get("input_schema") or md.get("inputSchema")
                        except Exception:
                            input_schema = None
                    infos.append({"name": name, "schema": input_schema})
                return infos

    import asyncio
    return await run()


def load_mcp_tools_from_config(registry, json_path: str):
    """根据 JSON 配置加载 MCP 工具并注册到传入的注册器"""
    try:
        cfg_path = _resolve_config_path(json_path)
        if not cfg_path:
            return
        with open(cfg_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        servers: List[Dict[str, Any]] = []
        if isinstance(config, dict):
            if "mcp_servers" in config and isinstance(config["mcp_servers"], list):
                servers = config["mcp_servers"]
            elif "mcpServers" in config:
                msv = config["mcpServers"]
                if isinstance(msv, dict):
                    for name, scfg in msv.items():
                        if isinstance(scfg, dict):
                            sc = {"name": name}
                            sc.update(scfg)
                            servers.append(sc)
                elif isinstance(msv, list):
                    servers = msv
        if not isinstance(servers, list):
            print("MCP 配置格式无效：期望 mcp_servers(list) 或 mcpServers(dict/list)")
            return

        for sc in servers:
            if not isinstance(sc, dict):
                continue
            server_name = sc.get("name", "unknown")
            command = sc.get("command")
            args = sc.get("args", [])
            tool_names = sc.get("tools", [])
            if not command:
                print(f"跳过 MCP 服务器 '{server_name}': 缺少 command")
                continue
            # 自动发现
            if not tool_names:
                try:
                    import asyncio
                    discovered = asyncio.run(_discover_tools(command, args)) or []
                except Exception as e:
                    print(f"自动发现 MCP 工具失败 ({server_name}): {e}")
                    continue
                if not discovered:
                    print(f"未在服务器 '{server_name}' 上发现工具，跳过。")
                    continue
                tool_names = discovered
            # 注册
            for item in tool_names:
                if isinstance(item, dict):
                    tname = item.get("name")
                    tschema = item.get("schema")
                else:
                    tname = str(item)
                    tschema = None
                args_schema = _jsonschema_to_pydantic_model(tname, tschema) if tschema else None
                tool = _create_mcp_tool_wrapper(server_name, command, args, tname, args_schema)
                if tool:
                    registry.register(tool)
    except ImportError:
        print("MCP 未安装，跳过 MCP 工具加载。请运行: pip install mcp")
    except Exception as e:
        print(f"加载 MCP 工具失败: {str(e)}")
