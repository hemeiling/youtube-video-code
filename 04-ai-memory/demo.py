"""Show one build's six weeks: the plan Lumi makes and what it writes to memory.
usage: python demo.py B0   (or B1 ... B5)"""
import sys
from lumi.tutor import Lumi, NAMES
from lumi.checks import score

b = sys.argv[1] if len(sys.argv) > 1 else "B5"
L = Lumi(b).run()
print("--- %s %s ---" % (b, NAMES[b]))
for line in L.trace:
    print(line)
res = score(L)
print("\nresult: %d/%d checks passed" % (sum(ok for *_, ok in res), len(res)))
for name, _, ok in res:
    print("  %-11s %s" % (name, "pass" if ok else "FAIL"))
