"""ReAct Agent 实现"""
from typing import TypedDict, Annotated, Sequence
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import operator

from app.config import OPENAI_API_KEY, OPENAI_API_BASE, MODEL_NAME, TEMPERATURE, MAX_ITERATIONS
from app.tools.registry import default_registry
from app.ui import RichUI


class AgentState(TypedDict):
    """Agent 状态"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    iteration: int


class ReactAgent:
    """ReAct Agent"""
    
    SYSTEM_PROMPT_TEMPLATE = """你是一个智能助手,能够使用工具来完成用户的任务。

你的工作流程:
1. 理解用户需求
2. 分解任务为多个步骤
3. 每次只执行一个工具调用
4. 根据工具结果继续下一步
5. 所有步骤完成后给出最终答案

可用工具:
{tools_description}

重要规则:
- **每次只调用一个工具**,不要同时调用多个工具
- 逐步思考,逐步执行
- 当用户要求查看目录/列文件/“有哪些文件”时,使用 list_dir 工具(默认 path=".")
- 当用户要求读取文件时,使用 read_file 工具; 如果提供的是目录,应改用 list_dir
- 只有当用户明确要求创建/生成/写入文件时,才使用 write_file 工具,否则禁止创建文件
- 不要只是询问,要主动执行任务
- 给出具体的、可执行的答案
"""
    
    def __init__(self, tools=None):
        self.ui = RichUI()
        self.tools = tools or default_registry.get_tools()
        self.max_iterations = MAX_ITERATIONS
        
        # 动态生成工具描述
        tools_desc = self._generate_tools_description()
        system_prompt = self.SYSTEM_PROMPT_TEMPLATE.format(tools_description=tools_desc)
        
        # 初始化对话历史,包含系统提示词
        self.chat_history = [SystemMessage(content=system_prompt)]
        
        # 初始化 LLM
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            temperature=TEMPERATURE,
            openai_api_key=OPENAI_API_KEY,
            openai_api_base=OPENAI_API_BASE
        ).bind_tools(self.tools)
        
        # 构建图
        self.graph = self._build_graph()
    
    def _generate_tools_description(self) -> str:
        """动态生成工具描述"""
        tools_list = []
        for tool in self.tools:
            tool_name = tool.name
            tool_desc = tool.description
            tools_list.append(f"- {tool_name}: {tool_desc}")
        return "\n".join(tools_list)
    
    def _build_graph(self):
        """构建 LangGraph"""
        workflow = StateGraph(AgentState)
        
        # 添加节点
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", ToolNode(self.tools))
        
        # 设置入口
        workflow.set_entry_point("agent")
        
        # 添加条件边
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        
        # 工具执行后返回 agent
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    def _agent_node(self, state: AgentState):
        """代理节点"""
        messages = state["messages"]
        iteration = state.get("iteration", 0)
        
        # 显示迭代信息
        if iteration > 0:
            self.ui.print_iteration(iteration, self.max_iterations)
        # 阶段：分析
        self.ui.print_phase("Analyze", "magenta")
        
        # 调用 LLM
        response = self.llm.invoke(messages)
        
        # 如果有多个工具调用,只保留第一个
        if hasattr(response, "tool_calls") and len(response.tool_calls) > 1:
            response.tool_calls = [response.tool_calls[0]]
        
        # 显示思考过程
        if response.content:
            self.ui.print_agent_thought(response.content)
        
        # 显示工具调用
        if hasattr(response, "tool_calls") and response.tool_calls:
            # 阶段：执行
            self.ui.print_phase("Act", "blue")
            for tool_call in response.tool_calls:
                self.ui.print_tool_call(
                    tool_call.get("name", "unknown"),
                    str(tool_call.get("args", {}))
                )
        
        return {
            "messages": [response],
            "iteration": iteration + 1
        }
    
    def _should_continue(self, state: AgentState):
        """判断是否继续"""
        messages = state["messages"]
        last_message = messages[-1]
        iteration = state.get("iteration", 0)
        
        # 检查是否超过最大迭代次数
        if iteration >= self.max_iterations:
            return "end"
        
        # 检查是否有工具调用
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        
        return "end"
    
    def run(self, user_input: str):
        """运行 Agent"""
        self.ui.print_user_input(user_input)
        
        try:
            # 添加用户消息到历史
            self.chat_history.append(HumanMessage(content=user_input))
            
            # 初始状态包含完整历史
            initial_state = {
                "messages": self.chat_history.copy(),
                "iteration": 0
            }
            
            # 执行图
            prev_len = len(self.chat_history)
            result = self.graph.invoke(initial_state)
            all_msgs = result["messages"]
            new_messages = all_msgs[prev_len:]
            
            # 获取最终消息
            final_message = all_msgs[-1]
            
            # 显示工具结果（阶段：观测）
            observed = False
            for msg in new_messages:
                if isinstance(msg, ToolMessage):
                    if not observed:
                        self.ui.print_phase("Observe", "cyan")
                        observed = True
                    self.ui.print_tool_result(msg.content)
            
            # 显示最终答案（阶段：合成）
            if hasattr(final_message, "content") and final_message.content:
                self.ui.print_phase("Synthesis", "green")
                self.ui.print_final_answer(final_message.content)
            
            # 更新历史: 添加本轮所有新消息(除了初始的用户消息)
            self.chat_history.extend(new_messages)
            
            return final_message.content
            
        except Exception as e:
            self.ui.print_error(f"执行错误: {str(e)}")
            return None
    
    def chat(self):
        """交互式对话"""
        self.ui.print_header("LangGraph Coder")
        self.ui.console.print("[dim]输入 'quit' 或 'exit' 退出[/dim]\n")
        
        while True:
            try:
                user_input = input(">>> ")
                if user_input.lower() in ["quit", "exit"]:
                    self.ui.console.print("\n[yellow]再见![/yellow]")
                    break
                
                if not user_input.strip():
                    continue
                
                self.run(user_input)
                print()
                
            except KeyboardInterrupt:
                self.ui.console.print("\n\n[yellow]再见![/yellow]")
                break
            except Exception as e:
                self.ui.print_error(f"错误: {str(e)}")
