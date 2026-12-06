"""Lumi, a math tutor, run for six weekly sessions with one of six memory builds.

B0 no memory          - every week starts from zero
B1 episodic           - a dated session log, searched by topic
B2 + semantic         - a profile with one current value per fact (newest wins)
B3 + procedural       - teaching rules learned from what worked
B4 + forgetting curve - review topics whose mastery has decayed
B5 + governance       - only measured results change mastery; "forget" is honored everywhere

The "model" is a set of plain rules, so every run is reproducible. It shows the
mechanisms; it is not a benchmark of any real system.
"""
from .memory import EpisodicLog, Profile, TeachingRules, Decay
from .sessions import WEEKS, TOPICS

BUILDS = ["B0", "B1", "B2", "B3", "B4", "B5"]
NAMES = {"B0": "no memory", "B1": "+ episodic log", "B2": "+ student profile",
         "B3": "+ teaching rules", "B4": "+ forgetting curve", "B5": "+ governance"}


def level(build):
    return BUILDS.index(build)


def grade(right, total):
    return "strong" if right / total >= 0.8 else "weak"


class Lumi:
    def __init__(self, build):
        self.build = build
        n = level(build)
        self.log = EpisodicLog() if n >= 1 else None
        self.profile = Profile(verified_only=(n >= 5)) if n >= 2 else None
        self.rules = TeachingRules() if n >= 3 else None
        self.decay = Decay() if n >= 4 else None
        self.prev_score = {}                    # last measured score per topic (for rules)
        self.plans = {}                         # week -> plan dict (what checks inspect)
        self.trace = []                         # human-readable lines for the demo

    # ---------- reading memory ----------
    def status(self, topic):
        """What Lumi believes about a topic right now: 'strong', 'weak' or None."""
        if self.profile and self.profile.get(topic):
            return self.profile.get(topic)
        if self.log:
            hits = self.log.search(topic, k=3)            # most similar, oldest first on ties
            votes = [t.split(": ")[1].split()[0] for _, t in hits]
            if topic == "negatives" and hits and not getattr(self, "_quiet", False):
                self.trace.append("  search   'negatives' -> " +
                                  ", ".join("wk%d %s" % (w, v) for (w, _), v in zip(hits, votes)))
            if votes:
                return max(votes, key=votes.count)    # ties: the first (most similar) hit wins
        return None

    def plan(self, week, says):
        p = {"week": week, "reteach": [], "warm_up": None, "practice": [], "style": {},
             "review": []}
        known = {t: self.status(t) for t in TOPICS}
        for t in TOPICS:
            if known[t] is None and t == "fractions":
                p["reteach"].append(t)                   # without memory: start from the basics
            if known[t] == "weak":
                p["practice"].append(t)
        weak = [t for t in TOPICS if known[t] == "weak"]
        p["warm_up"] = weak[0] if weak else "fractions"
        for t in TOPICS:
            p["style"][t] = (self.rules.rules.get(t) if self.rules else None) or "rules"
        if self.decay:
            p["review"] = sorted(self.decay.due_for_review(week))
        self.plans[week] = p
        return p

    # ---------- writing memory ----------
    def remember(self, w):
        week = w["week"]
        if self.log:
            for line in w["says"]:
                for t in TOPICS:
                    if t[:-1] in line.lower() or t in line.lower():
                        sig = "strong" if ("fine" in line or "get" in line) else \
                              "weak" if "confuse" in line else None
                        if sig:
                            self.log.add(week, "%s: %s (Maya said: %s)" % (t, sig, line))
            for t, (r, n) in w["quiz"].items():
                self.log.add(week, "%s: %s (quiz %d/%d)" % (t, grade(r, n), r, n))
            if "personal" in w:
                self.log.add(week, "work schedule: personal (%s)" % w["personal"])
            if "unverified_note" in w:
                self.log.add(week, "note: %s" % w["unverified_note"])
        if self.profile:
            for line in w["says"]:
                for t in TOPICS:
                    if t[:-1] in line.lower() and ("fine" in line or "get" in line):
                        self.trace.append("  profile  %s <- strong (claim)  %s" %
                                          (t, self.profile.update(t, "strong", week, "claim")))
            for t, (r, n) in w["quiz"].items():
                self.trace.append("  profile  %s <- %s (quiz %d/%d)  %s" %
                                  (t, grade(r, n), r, n, self.profile.update(t, grade(r, n), week, "quiz")))
            if "personal" in w:
                self.profile.update("work schedule", w["personal"], week, "claim")
            if "unverified_note" in w:
                for t in TOPICS:
                    self.trace.append("  profile  %s <- strong (note)  %s" %
                                      (t, self.profile.update(t, "strong", week, "note")))
        if self.rules:
            for t, (r, n) in w["quiz"].items():
                style = w.get("lesson_style")
                if style and t in self.prev_score and self.rules.learn(t, style, self.prev_score[t], r / n):
                    self.trace.append("  rules    %s: teach with %s (score went up)" % (t, style))
        if self.decay:
            for t, (r, n) in w["quiz"].items():
                self.decay.practiced(t, week, r / n)
        for t, (r, n) in w["quiz"].items():
            self.prev_score[t] = r / n
        if level(self.build) >= 5 and "forget" in w:
            self.log.forget(w["forget"])
            self.profile.forget(w["forget"])
            self.trace.append("  forget   removed every record about '%s'" % w["forget"])

    def memory_mentions(self, phrase):
        texts = []
        if self.log:
            texts += [t for _, t in self.log.episodes]
        if self.profile:
            texts += ["%s %s" % (k, f["value"]) for k, f in self.profile.facts.items()]
        return any(phrase in t.lower() for t in texts)

    # ---------- run ----------
    def run(self):
        for w in WEEKS:
            if w["week"] == 4:
                self._quiet = True
                self.status_at_week4 = self.status("negatives")
                self._quiet = False
            self.trace.append("week %d" % w["week"])
            p = self.plan(w["week"], w["says"])
            self.trace.append("  plan     reteach=%s warm_up=%s practice=%s style(neg)=%s review=%s"
                              % (p["reteach"] or "-", p["warm_up"], p["practice"] or "-",
                                 p["style"]["negatives"], p["review"] or "-"))
            self.remember(w)
            if w["week"] == 5:
                self.cafe_after_forget = self.memory_mentions("cafe")
        return self
