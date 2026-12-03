"""Rule-based recommendation engine (FR-12, FR-13, FR-14, FR-15).

1. Remove every ingredient whose allergy tags match the user's allergies.
2. Apply safety rules (pregnancy -> no retinol; sensitive skin -> at most one strong active).
3. Pick a cleanser, treatments for the detected concerns, a moisturizer and (AM) a sunscreen.
4. Never put two conflicting ingredients in the same routine (AM or PM).
5. Write a plain-language explanation for each step (template text). services/explainer.py then asks the
   LLM to reword the explanations when an API key is configured, and keeps the template text otherwise (FR-15).
"""
from __future__ import annotations

CONCERN_LABEL = {"acne": "acne / breakouts", "dryness": "dryness", "pigmentation": "dark spots / pigmentation",
                 "oiliness": "oiliness", "sensitivity": "sensitive skin", "general": "overall skin health"}
STEP_ORDER = {"cleanser": 1, "treatment": 2, "moisturizer": 3, "sunscreen": 4}
MAX_TREATMENTS = {"low": 1, "medium": 2, "high": 3}


def _score(ing: dict, skin_type: str, wanted: dict[str, float]) -> float:
    """Higher = better fit: matches skin type + covers the user's strongest concerns."""
    score = 1.0 if skin_type in ing["skin_types"] else -2.0
    score += sum(conf for c, conf in wanted.items() if c in ing["concerns"])
    if ing["strength"] == "gentle":
        score += 0.05
    return score


def _conflicts(a: dict, b: dict) -> bool:
    """True if the two must not be in the same routine: a listed conflict, or the same strong
    active twice (e.g. a salicylic acid cleanser plus a salicylic acid serum = over-exfoliation)."""
    same_active = (a["strength"] == b["strength"] == "active"
                   and a["name"].split()[0].lower() == b["name"].split()[0].lower())
    return same_active or b["name"] in a["conflicts"] or a["name"] in b["conflicts"]


def build_routine(profile: dict, answers: dict, ingredients: list[dict]) -> dict:
    skin_type = profile["skin_type"]
    allergies = set(answers.get("allergies", []))
    sensitive = bool(answers.get("sensitive", False))
    pregnant = bool(answers.get("pregnant", False))
    budget = answers.get("budget", "medium")

    # concerns the routine should target, strongest first
    wanted = {c: v["confidence"] for c, v in profile["concerns"].items() if v["detected"]}
    if skin_type in ("oily", "combination"):
        wanted["oiliness"] = 0.6 if skin_type == "oily" else 0.4
    if sensitive:
        wanted["sensitivity"] = 0.7
    wanted.setdefault("general", 0.2)

    # ---- step 1 & 2: filter (allergies + safety rules) ----
    excluded, pool = [], []
    for ing in ingredients:
        hit = allergies & set(ing["allergy_tags"])
        if hit:
            excluded.append({"name": ing["name"], "reason": "allergy: " + ", ".join(sorted(hit))})
        elif pregnant and ing["name"].lower().startswith("retinol"):
            excluded.append({"name": ing["name"], "reason": "not recommended during pregnancy"})
        else:
            pool.append(ing)

    def best(category: str, slot: str, chosen: list[dict]) -> dict | None:
        options = [i for i in pool if i["category"] == category
                   and slot in i["time_of_day"].split("/")
                   and not any(_conflicts(i, c) for c in chosen)]
        return max(options, key=lambda i: _score(i, skin_type, wanted), default=None)

    am, pm, notes = [], [], []

    # ---- step 3: cleanser + moisturizer (both routines), sunscreen (AM) ----
    for slot, routine in (("AM", am), ("PM", pm)):
        for cat in ("cleanser", "moisturizer"):
            pick = best(cat, slot, routine)
            if pick:
                routine.append(pick)
    sunscreen = best("sunscreen", "AM", am)
    if sunscreen:
        am.append(sunscreen)

    # ---- step 3 & 4: treatments for the concerns, avoiding conflicts ----
    # Round 1 gives every target concern one treatment; round 2 adds a second one for
    # detected concerns while the budget allows (low = 1, medium = 2, high = 3 treatments).
    limit = MAX_TREATMENTS.get(budget, 2)
    strong_used = 0
    ranked = [c for c in sorted(wanted, key=wanted.get, reverse=True) if c != "general"]
    detected = [c for c in ranked if profile["concerns"].get(c, {}).get("detected")]

    def n_treatments(routine):
        return sum(1 for i in routine if i["category"] == "treatment")

    for concern in ranked + detected:
        if n_treatments(am) + n_treatments(pm) >= limit:
            break
        candidates = sorted((i for i in pool if i["category"] == "treatment" and concern in i["concerns"]
                             and i not in am + pm and skin_type in i["skin_types"]),
                            key=lambda i: _score(i, skin_type, wanted), reverse=True)
        for ing in candidates:
            if sensitive and ing["strength"] == "active" and strong_used >= 1:
                continue
            # prefer the routine with fewer treatments; on a tie, strong actives go to the night
            slots = sorted(ing["time_of_day"].split("/"),
                           key=lambda s: (n_treatments(am if s == "AM" else pm),
                                          (s != "PM") if ing["strength"] == "active" else (s != "AM")))
            placed = False
            for slot in slots:
                routine = am if slot == "AM" else pm
                if not any(_conflicts(ing, other) for other in routine):
                    routine.append(ing)
                    placed = True
                    break
            if placed:
                strong_used += ing["strength"] == "active"
                break

    # ---- step 5: explanations + safety notes ----
    def explain(ing: dict) -> dict:
        reasons = [CONCERN_LABEL[c] for c in ing["concerns"] if c in wanted and c != "general"]
        why = (f"Chosen for your {', '.join(reasons)}" if reasons
               else f"Suits {skin_type} skin")
        tips = []
        if ing["strength"] == "active":
            tips.append("Start 2-3 times a week, then increase slowly. Patch test on your jaw for 24 hours first.")
        if ing["category"] == "sunscreen":
            tips.append("Apply two finger-lengths for face and neck; reapply every 2-3 hours outdoors.")
        return {"step": ing["category"], "name": ing["name"],
                "explanation": f"{ing['function'][0].upper()}{ing['function'][1:]}. {why}.", "tips": tips}

    am.sort(key=lambda i: STEP_ORDER[i["category"]])
    pm.sort(key=lambda i: STEP_ORDER[i["category"]])

    if any(i["strength"] == "active" for i in am + pm):
        notes.append("Your routine contains active ingredients: always use sunscreen in the morning.")
    if profile["concerns"].get("acne", {}).get("confidence", 0) >= 0.8:
        notes.append("Frequent or painful breakouts should be checked by a dermatologist.")
    if pregnant:
        notes.append("You said you are pregnant or breastfeeding: confirm every product with your doctor.")
    notes.append("This is cosmetic guidance only and does not replace a dermatologist.")

    return {
        "skin_type": skin_type,
        "targets": [CONCERN_LABEL[c] for c in sorted(wanted, key=wanted.get, reverse=True) if c != "general"],
        "AM": [explain(i) for i in am],
        "PM": [explain(i) for i in pm],
        "excluded": excluded,
        "notes": notes,
        "explanation_source": "rule-based template",
    }
