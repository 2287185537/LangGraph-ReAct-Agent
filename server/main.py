"""主程序入口"""
from app.agent import ReactAgent


def main():
    """主函数"""
    agent = ReactAgent()
    agent.chat()


if __name__ == "__main__":
    main()
