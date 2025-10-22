"""Rich 美化输出"""
from rich.console import Console
from rich.panel import Panel
from rich import box
from rich.text import Text
from rich.rule import Rule
from datetime import datetime
import pyfiglet  # type: ignore



class RichUI:
    """Rich界面"""
    
    def __init__(self):
        self.console = Console()
    
    def print_header(self, title: str):
        """打印标题"""
        banner = pyfiglet.figlet_format(title, font="Slant")
        self.console.print(Panel(
            Text.from_ansi(banner, justify="center", style="bright_cyan"),
            border_style="bright_cyan",
            box=box.HEAVY,
            padding=(0, 2)
        ))
        self.console.print(Rule(style="dim cyan"))

    def print_user_input(self, text: str):
        """打印用户输入"""
        return
    
    def print_agent_thought(self, thought: str):
        """打印 Agent 思考"""
        self.console.print(Panel(
            Text(thought, style="yellow"),
            title="[bold magenta]思考 · Neural Trace[/bold magenta]",
            subtitle=self._ts(),
            subtitle_align="right",
            border_style="magenta",
            box=box.ROUNDED,
            padding=(1, 2)
        ))
    
    def print_tool_call(self, tool_name: str, tool_input: str):
        """打印工具调用"""
        body = Text()
        body.append("工具: ", style="bold")
        body.append(f"{tool_name}\n")
        body.append("参数: ", style="bold")
        body.append(tool_input)
        self.console.print(Panel(
            body,
            title="[bold blue]链路 · Tool Link[/bold blue]",
            subtitle=self._ts(),
            subtitle_align="right",
            border_style="bright_blue",
            box=box.SQUARE,
            padding=(1, 2)
        ))
    
    def print_tool_result(self, result: str):
        """打印工具结果"""
        self.console.print(Panel(
            Text(result, style="cyan"),
            title="[bold cyan]遥测 · Telemetry[/bold cyan]",
            subtitle=self._ts(),
            subtitle_align="right",
            border_style="cyan",
            box=box.SIMPLE_HEAVY,
            padding=(1, 2)
        ))
    
    def print_final_answer(self, answer: str):
        """打印最终答案"""
        self.console.print(Rule(style="dim green"))
        self.console.print(Panel(
            Text(answer, style="bold bright_green"),
            title="[bold bright_green]合成 · Synthesis[/bold bright_green]",
            subtitle=self._ts(),
            subtitle_align="right",
            border_style="bright_green",
            box=box.HEAVY,
            padding=(1, 2)
        ))
    
    def print_error(self, error: str):
        """打印错误"""
        self.console.print(Panel(
            Text(error, style="bold red"),
            title="[bold red]错误[/bold red]",
            border_style="red",
            box=box.HEAVY,
            padding=(1, 2)
        ))
    
    def print_iteration(self, current: int, max_iter: int):
        """打印迭代信息"""
        self.console.print(Rule(f"◈ Sequence {current}/{max_iter} · {self._ts()}", style="dim cyan"))

    def _ts(self) -> str:
        """返回当前时间戳字符串"""
        return datetime.now().strftime("%H:%M:%S")

    def print_phase(self, name: str, color: str = "cyan"):
        """打印流程阶段分隔，例如 Analyze / Act / Observe / Synthesis"""
        style = f"bold {color}"
        self.console.print(Rule(f"◆ {name}", style=style))
