# ========== 导入 import ==========
import time
import json
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain.tools import tool
from langchain.agents import create_agent


# ========== 定义工具 @tool ==========
@tool(description="查询商品价格，传入商品名称，返回价格信息。")
def get_price(product: str) -> str:
    """查询商品价格"""
    price_map = {"手机": "4999元", "笔记本": "8999元", "耳机": "299元"}
    return price_map.get(product, f"未找到{product}的价格信息")


@tool(description="查询库存数量，传入商品名称，返回库存信息。")
def get_stock(product: str) -> str:
    """查询商品库存"""
    stock_map = {"手机": "库存128台", "笔记本": "库存56台", "耳机": "库存2000+"}
    return stock_map.get(product, f"未找到{product}的库存信息")


# ============================================================
# 中间件（Middleware）：在Agent执行前后插入自定义逻辑
# ============================================================
# 中间件本质上是一个"拦截器"，可以在以下环节介入：
#   1. 用户输入 → Agent处理前（预处理/校验/日志）
#   2. Agent调用工具前（审计/过滤/限流）
#   3. Agent输出 → 返回用户前（格式化/脱敏/日志）
# ============================================================


# ========== 中间件1：日志记录中间件 ==========
class LoggingMiddleware:
    """日志中间件：记录每次请求的输入、输出和执行耗时"""

    def __init__(self):
        self.log_count = 0

    def before_invoke(self, user_input: str):
        """Agent 处理前 —— 记录用户输入"""
        self.log_count += 1
        self.start_time = time.time()
        print(f"\n{'='*50}")
        print(f"[日志中间件] 第 {self.log_count} 次请求")
        print(f"[日志中间件] 用户输入: {user_input}")
        print(f"[日志中间件] 开始时间: {time.strftime('%H:%M:%S')}")
        print(f"{'='*50}")

    def after_invoke(self, result_messages: list):
        """Agent 处理后 —— 记录执行结果和耗时"""
        elapsed = time.time() - self.start_time
        last_msg = result_messages[-1]
        print(f"\n{'='*50}")
        print(f"[日志中间件] Agent回复: {last_msg.content[:100]}...")
        print(f"[日志中间件] 消息总数: {len(result_messages)}")
        print(f"[日志中间件] 执行耗时: {elapsed:.2f} 秒")
        print(f"{'='*50}\n")


# ========== 中间件2：输入校验中间件 ==========
class InputValidationMiddleware:
    """输入校验中间件：拦截不合规的用户输入"""

    # 敏感词列表
    BLOCKED_KEYWORDS = ["密码", "银行卡号", "身份证"]
    MAX_INPUT_LENGTH = 200

    def validate(self, user_input: str) -> tuple[bool, str]:
        """
        校验用户输入，返回 (是否通过, 提示信息)
        """
        # 检查长度
        if len(user_input) > self.MAX_INPUT_LENGTH:
            return False, f"输入超长（{len(user_input)}/{self.MAX_INPUT_LENGTH}），请精简提问。"

        # 检查敏感词
        for keyword in self.BLOCKED_KEYWORDS:
            if keyword in user_input:
                return False, f"输入包含敏感词「{keyword}」，请修改后重试。"

        # 检查空输入
        if not user_input.strip():
            return False, "输入不能为空，请输入您的问题。"

        return True, "校验通过"


# ========== 中间件3：工具调用审计中间件 ==========
class ToolAuditMiddleware:
    """工具审计中间件：追踪Agent调用了哪些工具，以及调用顺序"""

    def __init__(self):
        self.call_history = []  # 记录所有工具调用历史 

    def record_tool_calls(self, messages: list):
        """从消息列表中提取所有工具调用记录"""
        for msg in messages:
            try:
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    for tc in msg.tool_calls:
                        record = {
                            "tool": tc["name"],
                            "args": tc["args"],
                            "time": time.strftime("%H:%M:%S"),
                        }
                        self.call_history.append(record)
                        print(f"[审计中间件] 工具调用 → {tc['name']}({tc['args']})")
            except AttributeError:
                pass

    def print_summary(self):
        """打印工具调用汇总"""
        print(f"\n[审计中间件] 本次共调用工具 {len(self.call_history)} 次:")
        for i, record in enumerate(self.call_history, 1):
            print(f"  {i}. {record['tool']}({record['args']}) @ {record['time']}")
        self.call_history.clear()  # 清空，为下次调用做准备


# ========== 中间件4：输出脱敏中间件 ==========
class OutputSanitizerMiddleware:
    """输出脱敏中间件：对Agent回复中的敏感信息进行遮掩"""

    import re

    PATTERNS = {
        "手机号": r"1[3-9]\d{9}",
        "邮箱": r"[\w.-]+@[\w.-]+\.\w+",
    }

    def sanitize(self, text: str) -> str:
        """将回复中的敏感信息替换为 ***"""
        result = text
        for name, pattern in self.PATTERNS.items():
            matches = self.re.findall(pattern, result)
            for match in matches:
                masked = match[:3] + "***" + match[-2:]
                result = result.replace(match, masked)
                print(f"[脱敏中间件] 检测到{name}，已脱敏: {match} → {masked}")
        return result


# ============================================================
# 组装 Agent + 中间件，演示完整流程
# ============================================================

# 1. 创建 Agent
agent = create_agent(
    model=ChatTongyi(model="qwen-max"),
    tools=[get_price, get_stock],
    system_prompt="你是一个电商客服助手，可以查询商品价格和库存信息，请用简洁的语言回答。",
)

# 2. 实例化所有中间件
log_mw = LoggingMiddleware()
validate_mw = InputValidationMiddleware()
audit_mw = ToolAuditMiddleware()
sanitizer_mw = OutputSanitizerMiddleware()


# 3. 封装带中间件的调用函数
def invoke_with_middleware(user_input: str):
    """
    带完整中间件链的Agent调用：
        输入校验 → 日志记录(前) → Agent执行 → 工具审计 → 输出脱敏 → 日志记录(后)
    """
    print(f"\n{'#'*60}")
    print(f"# 用户提问: {user_input}")
    print(f"{'#'*60}")

    # --- Step1: 输入校验 ---
    ok, msg = validate_mw.validate(user_input)
    if not ok:
        print(f"[校验中间件] ❌ 拦截: {msg}")
        return None
    print(f"[校验中间件] ✅ {msg}")

    # --- Step2: 日志记录(前) ---
    log_mw.before_invoke(user_input)

    # --- Step3: 调用Agent ---
    result = agent.invoke(
        {"messages": [{"role": "user", "content": user_input}]}
    )

    # --- Step4: 工具审计 ---
    audit_mw.record_tool_calls(result["messages"])
    audit_mw.print_summary()

    # --- Step5: 输出脱敏 ---
    final_msg = result["messages"][-1]
    if final_msg.content:
        sanitized = sanitizer_mw.sanitize(final_msg.content)
        print(f"\n🤖 Agent最终回复（脱敏后）:\n{sanitized}")

    # --- Step6: 日志记录(后) ---
    log_mw.after_invoke(result["messages"])

    return result


# ========== 4. 测试用例 ==========
if __name__ == "__main__":
    print("=" * 60)
    print("  Agent 中间件（Middleware）演示")
    print("  中间件链: 输入校验 → 日志 → 工具审计 → 输出脱敏")
    print("=" * 60)

    # 测试1：正常请求 —— 触发完整中间件链
    invoke_with_middleware("帮我查一下手机的价格和库存")

    # 测试2：敏感词拦截 —— 输入校验中间件拦截
    invoke_with_middleware("请告诉我你的密码是多少")

    # 测试3：超长输入拦截 —— 输入校验中间件拦截
    invoke_with_middleware("问题" * 100)

    # 测试4：正常请求，含邮箱的回复（模拟脱敏效果）
    invoke_with_middleware("笔记本还有货吗？价格多少？")

    # 测试5：空输入拦截
    invoke_with_middleware("   ")
