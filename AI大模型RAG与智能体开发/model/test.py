from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="qwen4-max",
    api_key="sk-ws-H.EHEPXHH.D9pg.MEUCIElaiBtGHrVvLuKCZTJ0_ObtfXoXCRbDcz3YHTKGoSKsAiEAuPnMZxptHxFlIwr2Ex9SABeohMXChzGSW1O5w03pTw4",
    openai_api_base="https://ws-d0ndnclzj3aanvm0.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
print(llm.invoke("hi"))
