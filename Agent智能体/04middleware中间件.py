import os
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain.agents.middleware import AgentMiddleware, AgentState
from langgraph.runtime import Runtime
from typing import Any

# ========== 1. 定义工具 get_weather ==========
@tool(description="获取指定城市明天的天气，当用户询问天气时调用。")
def get_weather(city: str) -> str:
    """
    获取指定城市明天的天气，当用户询问天气时调用。
    Args:
        city: 城市名称，例如：深圳、北京
    """
    # 这里是模拟天气接口，你可以替换成真实天气API   
    return f"{city}明天：多云，气温24~30℃，微风。"

'''
1、agent执行前
2、agent执行后
3、model执行前
4、model执行后
5、工具执行中
6、模型执行中

节点式 (Node-style)（在特定的执行点运行）：

@before_agent - 代理启动前（每次调用一次）
@before_model - 每次模型调用前
@after_model - 每次模型响应后
@after_agent - 代理完成时（每次调用最多一次）
包装式 (Wrap-style)（拦截并控制执行）：

@wrap_model_call - 每次模型调用周围
@wrap_tool_call - 每次工具调用周围
便利装饰器 (Convenience decorators)：

@dynamic_prompt) - 生成动态系统提示词（相当于修改提示词的 @wrap_model_call)）
'''
# todo::老版本写法
@before_agent
def log_before_agent(state: AgentState, runtime: Runtime) -> None:
    # agent执行前会调用这个函数并传入state,runtime两个对象
    print(f"[befor_agent]agent启动，并附带{len(state['messages'])}条消息")

@after_agent
def log_after_agent(state: AgentState, runtime: Runtime) -> None:
    # agent执行后会调用这个函数并传入state,runtime两个对象
    print(f"[after_agent]agent完成，并附带{len(state['messages'])}条消息")

@before_model
def log_before_model(state: AgentState, runtime: Runtime) -> None:
    print(f"[before_model]模型调用前，附带{len(state['messages'])}条消息")

@after_model
def log_after_model(state: AgentState, runtime: Runtime) -> None:
    print(f"[after_model]模型调用后，附带{len(state['messages'])}条消息")

@wrap_model_call
def model_call_hook(request, handler):
    print("模型调用啦")
    return handler(request)

@wrap_tool_call
def tool_call_hook(request, handler):
    print("工具调用啦")
    print(f"工具调用参数：{request.tool_call['name']}")
    print(f"工具调用参数：{request.tool_call['args']}")
    return handler(request)


# ========== 2. 创建智能体Agent ==========
agent = create_agent(
    model=ChatTongyi(model="qwen4-max"),    # 智能体的大脑LLM
    tools=[get_weather],                   # 向智能体提供工具列表
    system_prompt="你是一个聊天助手，可以回答用户问题。",
    middleware=[log_before_agent, log_after_agent, log_before_model, log_after_model, model_call_hook, tool_call_hook]
)

# ========== 3. 调用agent ==========
res = agent.invoke(
    {
        "messages": [
            {"role": "user", "content": "明天深圳的天气如何？"},
        ]
    }
)

# ========== 4. 遍历打印消息 ==========
for msg in res["messages"]:
    print(type(msg).__name__, msg.content)
