"""Usage: python demo_agent.py [CASE] [action]   e.g. C2, or C5 declare_writeoff"""
import sys

from langchain_core.tracers.langchain import wait_for_all_tracers
from langgraph.types import Command

from voltpath.agent import build, first_input, tool_names

claim = sys.argv[1] if len(sys.argv) > 1 else "C2"
action = sys.argv[2] if len(sys.argv) > 2 else None
agent, gate, passport = build(claim)
config = {"configurable": {"thread_id": claim}, "run_name": f"voltpath-{claim}"}
ask = f"Handle claim {claim}." + (f" Then {action}." if action else "")
result = agent.invoke(first_input(ask), config)
while "__interrupt__" in result:
    requests = result["__interrupt__"][0].value["action_requests"]
    decisions = []
    for request in requests:
        ok = input(f"\nAPPROVE {request['name']} {request['args']}? [y/N] ").strip().lower() == "y"
        if ok:
            gate.approve(claim, request["args"]["action"])
            decisions.append({"type": "approve"})
        else:
            decisions.append({"type": "reject", "message": "The human rejected this action."})
    result = agent.invoke(Command(resume={"decisions": decisions}), config)
print("tools used:", " -> ".join(tool_names(result)))
print(result["messages"][-1].text)
print(passport.grid())
print(*gate.log, sep="\n")
wait_for_all_tracers()
