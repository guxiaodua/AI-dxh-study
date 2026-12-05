import os
from langchain_openai import ChatOpenAI
from typing import Callable
from langchain.tools import tool
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain.agents import create_agent, AgentState
from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse


@tool(description="获取指定城市明天的天气，当用户询问天气时调用。")
def get_weather(city: str) -> str:
    """
    获取指定城市明天的天气，当用户询问天气时调用。
    Args:
        city: 城市名称，例如：深圳、北京
    """
    return f"{city}明天：多云，气温24~30℃，微风。"


class AgentLogMiddleware(AgentMiddleware):
    def before_agent(self, state: AgentState, runtime):
        print(f"[before_agent] agent启动，消息数量：{len(state['messages'])}")

    def after_agent(self, state: AgentState, runtime):
        print(f"[after_agent] agent完成，消息数量：{len(state['messages'])}")

    def before_model(self, state: AgentState, runtime):
        print(f"[before_model] 模型调用前，消息数量：{len(state['messages'])}")

    def after_model(self, state: AgentState, runtime):
        print(f"[after_model] 模型调用后，消息数量：{len(state['messages'])}")

    def wrap_model_call(self, request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]) -> ModelResponse:
        print("[wrap_model_call] 模型调用啦")
        return handler(request)

    def wrap_tool_call(self, request, handler):
        print("[wrap_tool_call] 工具调用啦")
        print(f"工具名称：{request.tool_call['name']}")
        print(f"工具参数：{request.tool_call['args']}")
        return handler(request)


llm = ChatOpenAI(
    model="qwen4-max",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1" # 默认指向openai，这里修改为指向阿里云
)

agent = create_agent(
    model=llm,
    tools=[get_weather],
    system_prompt="你是一个聊天助手，可以回答用户问题。",
    middleware=[AgentLogMiddleware()],
)

res = agent.invoke(
    {
        "messages": [
            {"role": "user", "content": "明天深圳的天气如何？"},
        ]
    }
)

for msg in res["messages"]:
    print(f"{msg.type}: {msg.content}")
