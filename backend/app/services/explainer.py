"""FR-15: plain-language explanations for every routine step.

The recommender always produces template explanations, so a routine is never without text.
When an LLM API key is configured, this module asks the model to rewrite the explanations in
friendlier language. Any failure (no key, timeout, bad answer) keeps the template text, which
satisfies NFR-08: the routine is shown even when the LLM service is unavailable.

The LLM is only asked to REWORD; it never chooses ingredients. Ingredient selection and safety
checks stay in the rule-based engine, where they are explainable and testable.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from ..config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TIMEOUT_SECONDS

TEMPLATE_SOURCE = "rule-based template"
LLM_SOURCE = "rule-based routine, explanations reworded by LLM"


def llm_enabled() -> bool:
    return bool(LLM_API_KEY)


def _prompt(routine: dict) -> str:
    steps = []
    for slot in ("AM", "PM"):
        for s in routine[slot]:
            steps.append({"slot": slot, "step": s["step"], "name": s["name"], "explanation": s["explanation"]})
    return (
        "You are a friendly skincare assistant. Rewrite each explanation below in two short, simple sentences "
        "for a beginner. Keep the meaning, do not add or remove products, do not give medical advice, and "
        "mention that this is cosmetic guidance only where it fits. Answer ONLY with a JSON list of strings in "
        "the same order as the steps.\n\nSteps:\n" + json.dumps(steps, ensure_ascii=False)
    )


def _call_llm(prompt: str) -> list[str]:
    body = json.dumps({
        "model": LLM_MODEL,
        "temperature": 0.4,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        f"{LLM_BASE_URL}/chat/completions", data=body, method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {LLM_API_KEY}"},
    )
    with urllib.request.urlopen(req, timeout=LLM_TIMEOUT_SECONDS) as resp:
        data = json.loads(resp.read().decode())
    text = data["choices"][0]["message"]["content"].strip()
    if text.startswith("```"):                         # strip a markdown code fence if the model added one
        text = text.strip("`").split("\n", 1)[1] if "\n" in text else text.strip("`")
        text = text.rsplit("```", 1)[0]
    out = json.loads(text)
    if not isinstance(out, list) or not all(isinstance(x, str) for x in out):
        raise ValueError("LLM answer is not a list of strings")
    return out


def add_explanations(routine: dict) -> dict:
    """Return the routine with the best explanations available. Never raises."""
    routine["explanation_source"] = TEMPLATE_SOURCE
    if not llm_enabled():
        return routine
    try:
        texts = _call_llm(_prompt(routine))
        steps = routine["AM"] + routine["PM"]
        if len(texts) != len(steps):
            raise ValueError("LLM returned a different number of explanations")
        for step, text in zip(steps, texts):
            step["template_explanation"] = step["explanation"]
            step["explanation"] = text.strip()[:600]
        routine["explanation_source"] = LLM_SOURCE
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError, OSError) as exc:
        routine["explanation_note"] = f"LLM unavailable ({type(exc).__name__}); showing built-in explanations."
    return routine
