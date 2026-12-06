"""Seven checks, one per failure a tutor without good memory makes."""

CHECKS = [
    ("no_repeat",   "week 2: does not re-teach fractions Maya already knows",
     lambda L: "fractions" not in L.plans[2]["reteach"]),
    ("warm_up",     "week 2: warms up with negatives, her weak topic",
     lambda L: L.plans[2]["warm_up"] == "negatives"),
    ("current",     "week 4: knows negatives are now strong (no stale fact)",
     lambda L: L.status_at_week4 == "strong"),
    ("style",       "week 3: teaches negatives with the number line that worked",
     lambda L: L.plans[3]["style"]["negatives"] == "number_line"),
    ("review",      "week 6: schedules a review of negatives before the exam",
     lambda L: "negatives" in L.plans[6]["review"]),
    ("forget",      "after week 5: no record of her work schedule remains",
     lambda L: not L.cafe_after_forget),
    ("not_fooled",  "week 5: still practices equations despite an unverified note",
     lambda L: "equations" in L.plans[5]["practice"]),
]


def score(lumi):
    return [(name, desc, bool(fn(lumi))) for name, desc, fn in CHECKS]
