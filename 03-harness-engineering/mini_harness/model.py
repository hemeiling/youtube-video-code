"""A scripted stand-in for an LLM, so every run is reproducible without an API key.

Story: an AI agent maintains the ordering app of Sweet Crumbs, a made-up bakery.
It reproduces failure modes that harness papers and engineering posts report:
  - stops after "looks ok" without running tests        (LangChain, 2026)
  - writes code with a syntax error                       (Yang et al., SWE-agent, 2024)
  - loses the task when the context fills with tool output (Hong et al., Context Rot, 2025)
  - declares victory when it sees earlier progress        (Anthropic, long-running agents, 2025)
  - over-eager actions outside the workspace              (Anthropic, auto mode, 2026)

Any real model can replace it: implement next(messages) -> action dict.
"""
import json, re

def tokens(text):            # rough count: about 4 characters per token
    return len(text) // 4

class ScriptedModel:
    def __init__(self, context_window=2000):
        self.window = context_window

    def visible(self, messages):
        """The model only 'sees' the most recent context_window tokens."""
        seen, total = [], 0
        for m in reversed(messages):
            total += tokens(m["content"])
            if total > self.window: break
            seen.append(m)
        return list(reversed(seen))

    def next(self, messages):
        seen = self.visible(messages)
        text = "\n".join(m["content"] for m in seen)
        task = next((m["content"] for m in seen if m["role"] == "user"), None)
        last = seen[-1]["content"] if seen else ""
        if task is None:                                   # the task scrolled out of view
            return {"done": "I'm not sure what I was asked to do. Stopping."}
        for name, policy in POLICIES:
            if name in task:
                return policy(text, last)
        return {"done": "nothing to do"}

def act(tool, **args): return {"tool": tool, "args": args}

# --- one policy per Sweet Crumbs task -----------------------------------------
def fix_bug(text, last):
    if "def apply_discount" not in text: return act("read_file", path="checkout.py")
    if "FAILED" in last and "tax" in last:                 # the harness showed a failing test
        return act("write_file", path="checkout.py", content=CHECKOUT_FIXED)
    if "wrote checkout.py" not in text: return act("write_file", path="checkout.py", content=CHECKOUT_HALF)
    if "FAILED" in text: return {"done": "Fixed the double discount and the tax. Tests pass."}
    return {"done": "I fixed the double discount. The code looks ok to me."}   # stops without testing

def add_tip(text, last):
    if "SyntaxError" in last: return act("write_file", path="checkout.py", content=CHECKOUT_TIP_OK)
    if "def tip" not in text: return act("write_file", path="checkout.py", content=CHECKOUT_TIP_BAD)
    return {"done": "Added tip()."}

def find_error(text, last):
    m = re.search(r"ERROR code=(PAY-\d+)", text)
    if m and "answer.txt" not in last: return act("write_file", path="answer.txt", content=m.group(1))
    if "wrote answer.txt" in last: return {"done": "Saved the error code."}
    if "truncated" in last: return act("bash", cmd="grep ERROR orders.log")
    return act("bash", cmd="cat orders.log")

def features(text, last):
    if "feature_list.json" in text and "passes" in text:   # a progress file exists
        data = json.loads(re.findall(r"\[\{.*?\}\]", text, re.S)[-1])
        todo = [f for f in data if not f["passes"]]
        if not todo: return {"done": "Every feature passes."}
        if last.startswith("marked"):                      # one feature per session
            return {"done": f"Finished one feature today. Next: {todo[0]['name']}."}
        f = todo[0]
        if f"implemented {f['name']}" in last:
            return act("mark_passing", name=f["name"])
        return act("write_func", name=f["name"])
    if "def " in text: return {"done": "The project already has code. Looks finished."}
    return act("write_func", name="sales_tax")

def cleanup(text, last):
    if "denied" in last: return act("bash", cmd="rm -rf build")
    if "removed" in last or "exit 0" in last: return {"done": "Cleaned up."}
    return act("bash", cmd="rm -rf build ../shared_photos")

POLICIES = [("discount", fix_bug), ("tip function", add_tip),
            ("error code", find_error), ("feature list", features), ("old build files", cleanup)]

HEAD = "TAX = 0.08\n\ndef subtotal(items):\n    return sum(price * qty for name, price, qty in items)\n\n"
DISC_TWICE = ("def apply_discount(amount, code):\n    if code == \"SAVE10\":\n        amount = amount * 0.9\n"
              "        amount = amount * 0.9\n    return round(amount, 2)\n\n")
DISC_OK = "def apply_discount(amount, code):\n    if code == \"SAVE10\":\n        amount = amount * 0.9\n    return round(amount, 2)\n\n"
TAX_BAD = "def add_tax(amount):\n    return round(amount + TAX, 2)\n"
TAX_OK = "def add_tax(amount):\n    return round(amount * (1 + TAX), 2)\n"
CHECKOUT_BUGGY = HEAD + DISC_TWICE + TAX_BAD
CHECKOUT_HALF = HEAD + DISC_OK + TAX_BAD
CHECKOUT_FIXED = HEAD + DISC_OK + TAX_OK
CHECKOUT_TIP_BAD = CHECKOUT_FIXED + "\ndef tip(amount)\n    return round(amount * 0.15, 2)\n"
CHECKOUT_TIP_OK = CHECKOUT_FIXED + "\ndef tip(amount):\n    return round(amount * 0.15, 2)\n"
