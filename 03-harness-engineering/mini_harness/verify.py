"""Build 6 - verification. Don't take "done" for an answer: check it.

LangChain (Trivedy, 2026): the most common failure was the agent re-reading its code,
deciding it "looks ok", and stopping. Their fix was a pre-completion checklist.
"""
import pathlib

def completion_gate(tools, workspace):
    """Run the tests before accepting 'done'. Return None to accept, or feedback."""
    if not list(pathlib.Path(workspace).glob("test_*.py")):
        return None                                        # nothing to check
    report = tools.run_tests()
    if report.endswith("OK"):
        return None
    return f"Not done yet. The tests FAILED:\n{report[-600:]}"

class LoopDetector:
    """If the agent edits the same file again and again, suggest a new approach."""
    def __init__(self, limit=4):
        self.edits, self.limit = {}, limit

    def check(self, action):
        if action.get("tool") != "write_file":
            return None
        path = action["args"]["path"]
        self.edits[path] = self.edits.get(path, 0) + 1
        if self.edits[path] > self.limit:
            return f"You have edited {path} {self.edits[path]} times. Step back and rethink."
        return None
