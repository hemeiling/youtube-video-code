"""The full harness: the Build 1 loop with Builds 2-7 switched on one by one.

    Agent = Model + Harness
"""
from . import context, guard, verify, trace
from .tools import Tools
from .memory import Memory

class Harness:
    def __init__(self, model, workspace, lint=False, manage_context=False, memory=False,
                 guardrails=False, verification=False, trace_file=None,
                 sessions=1, max_steps=8):
        self.model, self.ws = model, workspace
        self.tools = Tools(workspace, lint=lint)
        self.manage_context, self.guardrails, self.verification = manage_context, guardrails, verification
        self.memory = Memory(workspace) if memory else None
        self.trace_file, self.sessions, self.max_steps = trace_file, sessions, max_steps

    def note(self, **event):
        self.transcript.append(event)
        if self.trace_file: trace.log(self.trace_file, **event)

    def run(self, task):
        self.transcript = []
        if self.memory: self.memory.initialize()
        for session in range(self.sessions):               # each session starts empty
            self.note(kind="session", n=session + 1)
            first = task + ("\n\n" + self.memory.briefing() if self.memory else "")
            messages, loops, tested = [{"role": "user", "content": first}], verify.LoopDetector(), False
            for step in range(self.max_steps):
                view = context.compact(messages) if self.manage_context else messages
                action = self.model.next(view)
                if "done" in action:
                    feedback = verify.completion_gate(self.tools, self.ws) if self.verification else None
                    self.note(kind="done", result=action["done"], tested=self.verification)
                    if feedback is None:
                        break                              # accepted: end this session
                    self.note(kind="gate", result=feedback)
                    messages.append({"role": "user", "content": feedback})
                    continue
                result = self.execute(action, loops)
                self.note(kind="tool", action=str(action), result=result[:300])
                messages.append({"role": "assistant", "content": str(action)})
                messages.append({"role": "tool", "content": result})
        return messages

    def execute(self, action, loops):
        if self.guardrails:
            reason = guard.check(action, self.ws)
            if reason: return reason
        if action["tool"] == "mark_passing" and self.memory:
            return self.memory.mark_passing(**action["args"])
        result = self.tools.call(action)
        if self.verification:
            hint = loops.check(action)
            if hint: result += "\n" + hint
        return context.clip(result) if self.manage_context else result
