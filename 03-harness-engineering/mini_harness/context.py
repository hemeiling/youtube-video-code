"""Build 3 - context management. Long tool output pushes the task out of view.

Chroma's "Context Rot" report (Hong, Troynikov & Huber, 2025) tested 18 models:
performance gets less reliable as the input grows, even on simple tasks.
"""

def clip(output, limit=1500):
    """Keep the head and tail of a long tool result and say what was cut."""
    if len(output) <= limit:
        return output
    lines = output.count("\n")
    head, tail = output[: limit // 2], output[-limit // 2 :]
    return (f"{head}\n... [output truncated: {lines:,} lines, {len(output):,} chars."
            f" Use grep or head to see the part you need] ...\n{tail}")

def compact(messages, keep_last=6):
    """When the history gets long, keep the task, a one-line summary, and recent turns."""
    if len(messages) <= keep_last + 1:
        return messages
    task, old, recent = messages[0], messages[1:-keep_last], messages[-keep_last:]
    tools_used = [m["content"][:40] for m in old if m["role"] == "assistant"]
    summary = {"role": "user", "content": f"[summary of {len(old)} earlier messages: {tools_used}]"}
    return [task, summary] + recent
