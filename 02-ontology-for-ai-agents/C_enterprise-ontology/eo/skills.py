"""Tool discovery and governance, following the paper's scoring:
score = w1*text_match + w2*domain_match + w3*capability_match + w4*role_match
domain_match = 1.0 exact vertical, 0.5 parent vertical, 0.0 otherwise.
A skill is offered only if its quality >= the strictest threshold of the domains it touches.
(The paper does not publish its weights; these are ours.)"""
W = {"text": 0.4, "domain": 0.3, "cap": 0.2, "role": 0.1}

SKILLS = [
    {"name": "auto_claim_triage",   "domains": ["insurance.pc.auto"], "caps": ["claims"],   "roles": ["claims_manager"], "quality": 0.91,
     "text": "triage auto claims total loss damage estimate"},
    {"name": "loss_ratio_report",   "domains": ["insurance"],          "caps": ["analytics"], "roles": ["cfo", "underwriter"], "quality": 0.88,
     "text": "loss ratio combined ratio report by line"},
    {"name": "quick_quote",         "domains": ["insurance.pc.auto"], "caps": ["pricing"],  "roles": ["underwriter"], "quality": 0.82,
     "text": "auto quote pricing rate"},
    {"name": "life_lapse_forecast", "domains": ["insurance.life"],    "caps": ["analytics"], "roles": ["cfo"], "quality": 0.90,
     "text": "lapse persistency forecast"},
]


def text_match(query, text):
    q, t = set(query.lower().split()), set(text.split())
    return len(q & t) / len(q) if q else 0.0


def domain_match(skill_domains, vertical):
    best = 0.0
    for d in skill_domains:
        if d == vertical:
            best = max(best, 1.0)
        elif vertical.startswith(d + "."):
            best = max(best, 0.5)
    return best


def threshold(resolver, domains):
    return max(resolver.domain(d).get("governance", {}).get("quality_threshold", 0.0) for d in domains)


def discover(resolver, query, vertical, role, cap=None, k=3):
    ranked = []
    for s in SKILLS:
        gate = threshold(resolver, s["domains"])
        if s["quality"] < gate:
            ranked.append((None, s["name"], f"blocked: quality {s['quality']} < {gate}"))
            continue
        score = (W["text"] * text_match(query, s["text"]) + W["domain"] * domain_match(s["domains"], vertical)
                 + W["cap"] * (cap in s["caps"]) + W["role"] * (role in s["roles"]))
        ranked.append((round(score, 3), s["name"], "ok"))
    ok = sorted([r for r in ranked if r[0] is not None], reverse=True)[:k]
    return ok, [r for r in ranked if r[0] is None]
