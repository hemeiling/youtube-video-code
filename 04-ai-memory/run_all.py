"""Run all six builds over Maya's six weeks and print the scoreboard.   usage: python run_all.py"""
from lumi.tutor import Lumi, BUILDS, NAMES
from lumi.checks import CHECKS, score

cols = [name for name, _, _ in CHECKS]
print("%-22s" % "build" + "".join("%-11s" % c for c in cols) + "passed")
for b in BUILDS:
    res = score(Lumi(b).run())
    print("%-22s" % ("%s %s" % (b, NAMES[b])) +
          "".join("%-11s" % ("pass" if ok else "FAIL") for _, _, ok in res) +
          "%d/%d" % (sum(ok for *_, ok in res), len(res)))
print()
for name, desc, _ in CHECKS:
    print("  %-11s %s" % (name, desc))
