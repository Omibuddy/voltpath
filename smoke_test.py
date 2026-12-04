"""Checks that each model can call a tool, then runs one traced deep agent."""
from deepagents import create_deep_agent
from langchain.agents.middleware import ModelFallbackMiddleware
from langchain_core.tools import tool
from langchain_core.tracers.langchain import wait_for_all_tracers

from models import available


@tool
def ping(text: str) -> str:
    """Echo the given text."""
    return text


models = available()
for name, model in models.items():
    if name == "strong":
        continue  # save the small daily quota
    try:
        reply = model.bind_tools([ping]).invoke("Call ping with the text hello.")
        print(name, "tool call:", bool(reply.tool_calls))
    except Exception as error:
        print(name, "FAILED:", type(error).__name__, str(error)[:200])

chain = [m for n, m in models.items() if n != "strong"]
agent = create_deep_agent(
    model=chain[0],
    tools=[ping],
    middleware=[ModelFallbackMiddleware(*chain[1:])] if chain[1:] else [],
)
result = agent.invoke({"messages": [{"role": "user", "content": "Call ping with 'ok', then reply done."}]})
print("agent:", result["messages"][-1].text)
wait_for_all_tracers()
