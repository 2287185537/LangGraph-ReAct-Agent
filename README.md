# LangGraph ReAct Agent

简洁的基于 LangChain / LangGraph 的 ReAct 代理服务端示例，提供交互式命令行体验与基础工具链。

## 目录结构

```
server/
├─ main.py                # 程序入口，启动交互式对话
├─ requirements.txt       # 依赖列表
├─ .env.example           # 环境变量示例
├─ app/
│  ├─ __init__.py
│  ├─ agent.py            # ReAct Agent 基于 LangGraph 的实现
│  ├─ ui.py               # Rich 控制台 UI 输出
│  ├─ config.py           # 配置与环境变量加载
│  └─ tools/              # 工具模块（拆分）
│     ├─ __init__.py      # 导出 default_registry
│     ├─ custom.py        # 自定义工具
│     ├─ mcp.py           # MCP 加载与Schema 注入
│     └─ registry.py      # 统一注册器（自定义 + MCP）
```

## 环境准备

- Python 3.10+
- 建议使用虚拟环境

安装依赖：

```bash
pip install -r server/requirements.txt
```

## 配置环境变量

在 `server/` 目录下创建 `.env`（可参考 `.env.example`）：

```
OPENAI_API_KEY=your_api_key
OPENAI_API_BASE=https://api.openai.com/v1   # 可选，默认此值
MODEL_NAME=gpt-4.1-mini                     # 可选，默认此值
# 可选：限制文件/目录类工具的工作根目录（默认 workspace）
ALLOWED_ROOT=workspace
```

说明：
- `OPENAI_API_KEY` 必填，用于 `langchain-openai`。
- `OPENAI_API_BASE`、`MODEL_NAME`、`ALLOWED_ROOT` 均有默认值，可按需覆盖。

## 运行

在仓库根目录执行：

```bash
python server/main.py
```

交互说明：
- 启动后进入命令行对话。
- 输入问题或指令与 Agent 互动。
- 输入 `quit` 或 `exit` 退出。

## 可用工具

Agent 会在对话中按需调用以下工具（由 LLM 决策）：
- `calculator(expression: str)`：计算数学表达式。
- `search(query: str)`：模拟搜索返回结果。
- `get_weather(city: str)`：返回示例天气信息。
- `read_file(file_path: str)`：读取（相对 `ALLOWED_ROOT`）文件内容。
- `write_file(file_path: str, content: str)`：写入（相对 `ALLOWED_ROOT`）文件内容。
- `list_dir(path: str = ".")`：列出目录（受 `ALLOWED_ROOT` 边界限制）。

安全边界：
- 文件与目录相关工具仅能在 `ALLOWED_ROOT` 范围内操作（默认 `workspace/`）。

## MCP 集成

- 依赖：`mcp`（已在 `requirements.txt` 中）
- Node 环境：若使用官方/社区 MCP 服务器（如 `npx @upstash/context7-mcp@latest`、`@modelcontextprotocol/server-filesystem`），需本机可运行 `npx`。
- 配置文件：项目根或 `server/` 下放置 `mcp_config.json`，两处均会自动识别。

运行后，注册器会：
- 读取配置 → 启动 MCP 服务 → `list_tools()` 自动发现 → 提取参数 Schema → 注入为 LangChain 工具（`mcp_<server>_<tool>`）。

## 关键实现说明

- `app/agent.py`：
  - 使用 `StateGraph` 将 Agent 与工具执行组织为「Analyze → Act → Observe → Synthesis」循环。
  - 通过 `ToolNode` 统一承接工具调用，并限制“每次只调用一个工具”。
- `app/ui.py`：
  - 基于 `rich` 输出美化，使用 `pyfiglet` 渲染 Banner。
- `app/config.py`：
  - 使用 `python-dotenv` 加载 `.env` 配置。
 - `app/tools/`：
   - `custom.py` 提供项目内自定义工具；`mcp.py` 负责 MCP 与参数 Schema 注入；`registry.py` 统一注册并对外导出。

## 故障排查

- 启动报错：
  - 检查 Python 版本与依赖是否安装完整。
  - 检查 `.env` 中 `OPENAI_API_KEY` 是否配置正确。
- 工具读写失败：
  - 确认目标路径位于 `ALLOWED_ROOT` 下且存在；必要时调整 `ALLOWED_ROOT`。
- MCP 未生效：
  - 确认本机可运行 `npx`；
  - 确认 `mcp_config.json` 路径正确（项目根或 `server/`）；
  - 首次 `npx` 拉包可能较慢，耐心等待或手动预拉取；
  - 日志若提示“未发现工具”，请检查目标 MCP 服务器是否正常、网络可达。

## 许可

此项目仅用于学习与演示用途，按需修改与扩展。
