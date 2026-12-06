"""Build 5 - guardrails. Check every tool call before it runs.

Anthropic reports that Claude Code users approved about 93% of permission prompts,
and that a sandbox (writes only inside the workspace) cut prompts by 84%.
"""
import pathlib, shlex

DENY_WORDS = {"sudo", "curl", "wget", "ssh"}           # no network, no root

def check(action, workspace):
    """Return None if the call is allowed, or a reason it is denied."""
    if action["tool"] != "bash":
        return None
    root = pathlib.Path(workspace).resolve()
    for word in shlex.split(action["args"]["cmd"]):
        if word in DENY_WORDS:
            return f"denied: '{word}' is not allowed in this sandbox"
        if "/" in word or word.startswith(".."):
            target = (root / word).resolve()
            if root not in target.parents and target != root:
                return f"denied: {word} is outside the workspace"
    return None
