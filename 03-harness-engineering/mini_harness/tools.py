"""Build 2 - tools. A few general tools with helpful errors beat many narrow ones.

SWE-agent (Yang et al., 2024) showed that an agent-computer interface matters:
its edit command runs a linter and rejects edits that would break the file.
"""
import ast, subprocess, pathlib

class Tools:
    def __init__(self, workspace, lint=False):
        self.ws = pathlib.Path(workspace)
        self.lint = lint

    def read_file(self, path):
        p = self.ws / path
        if not p.exists():
            return f"error: {path} not found. Files here: {sorted(x.name for x in self.ws.iterdir())}"
        return p.read_text()

    def write_file(self, path, content):
        if self.lint and path.endswith(".py"):
            try:
                ast.parse(content)
            except SyntaxError as e:                       # refuse to save broken code
                return f"SyntaxError line {e.lineno}: {e.msg}. File NOT saved; fix and retry."
        (self.ws / path).write_text(content)
        return f"wrote {path} ({len(content)} chars)"

    def bash(self, cmd):
        r = subprocess.run(cmd, shell=True, cwd=self.ws, capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr) or f"exit {r.returncode}"

    def run_tests(self):
        r = subprocess.run(["python3", "-B", "-m", "unittest", "-q"], cwd=self.ws,
                           capture_output=True, text=True, timeout=60)
        return r.stderr.strip()

    # a small tool for the multi-session demo (three checkout extras)
    EXTRAS = {"sales_tax": ("amount", "round(amount * 0.08, 2)"),
              "delivery_fee": ("amount", "0 if amount >= 50 else 5"),
              "gift_card": ("total, balance", "max(total - balance, 0)")}

    def write_func(self, name):
        args, body = self.EXTRAS[name]
        with open(self.ws / "extras.py", "a") as f:
            f.write(f"def {name}({args}):\n    return {body}\n\n")
        return f"implemented {name}: def {name}({args}) added to extras.py"

    def call(self, action):
        fn = getattr(self, action["tool"], None)
        if fn is None:
            return f"error: unknown tool {action['tool']}"
        return fn(**action["args"])
