"""Build 1 - the agent loop (the ReAct pattern: think, act, observe, repeat).

Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models", ICLR 2023.
"""

def agent_loop(model, tools, task, max_steps=10):
    messages = [{"role": "user", "content": task}]
    for step in range(max_steps):
        action = model.next(messages)                 # 1. the model picks an action
        if "done" in action:                          # 2. or says it is finished
            return action["done"], messages
        result = tools.call(action)                   # 3. the harness runs the tool
        messages.append({"role": "assistant", "content": str(action)})
        messages.append({"role": "tool", "content": result})   # 4. and shows the result
    return "stopped: step limit", messages
