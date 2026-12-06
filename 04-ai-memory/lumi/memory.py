"""The four kinds of long-term memory Lumi can use, plus forgetting and governance.

All memory here is token-level: plain records a person can read, edit and delete.
"""
import math
import re


def words(text):
    return set(re.findall(r"[a-z]+", text.lower()))


class EpisodicLog:
    """Dated records of what happened (a diary). Search = keyword overlap."""

    def __init__(self):
        self.episodes = []                       # (week, text)

    def add(self, week, text):
        self.episodes.append((week, text))

    def search(self, query, k=3):
        q = words(query)
        scored = [(len(q & words(t)), w, t) for w, t in self.episodes]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: (-s[0], s[1]))      # most similar first, ties: oldest first
        return [(w, t) for _, w, t in scored[:k]]

    def forget(self, phrase):
        self.episodes = [(w, t) for w, t in self.episodes if phrase not in t.lower()]


class Profile:
    """Semantic memory: one current value per fact, with time, source and trust."""

    def __init__(self, verified_only=False):
        self.facts = {}                          # key -> dict(value, week, source)
        self.verified_only = verified_only

    def update(self, key, value, week, source):
        if self.verified_only and source != "quiz":
            return "IGNORED (unverified source: %s)" % source
        old = self.facts.get(key)
        self.facts[key] = {"value": value, "week": week, "source": source}
        return "UPDATE" if old else "ADD"

    def get(self, key):
        f = self.facts.get(key)
        return f["value"] if f else None

    def forget(self, phrase):
        self.facts = {k: f for k, f in self.facts.items()
                      if phrase not in k and phrase not in str(f["value"]).lower()}


class TeachingRules:
    """Procedural memory: how to teach this student, learned from what worked."""

    def __init__(self):
        self.rules = {}                          # topic -> style

    def learn(self, topic, style, before, after):
        if after > before:                       # keep a style only if scores went up
            self.rules[topic] = style
            return True
        return False


class Decay:
    """Forgetting curve: mastery fades with weeks since last practice (TASA-style idea)."""

    def __init__(self, half_life_weeks=2.0):
        self.half_life = half_life_weeks
        self.last = {}                           # topic -> (week, score 0..1)

    def practiced(self, topic, week, score):
        self.last[topic] = (week, score)

    def retention(self, topic, now):
        if topic not in self.last:
            return None
        week, score = self.last[topic]
        return score * math.pow(0.5, (now - week) / self.half_life)

    def due_for_review(self, now, threshold=0.5):
        return [t for t in self.last if self.retention(t, now) < threshold]
