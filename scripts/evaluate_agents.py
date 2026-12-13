"""Run a bounded local benchmark with synthetic briefs and indexed vault evidence."""

import json
import re
from time import monotonic

from brain.config import Settings
from brain.memory import atomic, safe
from brain.providers import Ollama
from brain.reasoning import invoke
from brain.schemas import now, uid
from brain.service import Brain

cases = [
    (
        "Plan a lighthouse mystery using Suspense.",
        ["The lamp goes dark.", "An empty boat signals back."],
    ),
    (
        "Explain how to plant a seed using Educational Content.",
        ["Fill the pot with soil.", "Water the seed gently."],
    ),
]


def assess(role, result):
    def has(text, pattern):
        return bool(re.search(pattern, text, re.I))

    if role == "Caption Specialist":
        return all(
            has(v, "upper|lower|center|bottom|top")
            and has(v, "white|black|amber|yellow|contrast")
            and has(v, "bold|highlight|fade|emphasis|underline")
            for v in result.values()
        )
    if role == "Budget Manager":
        return has(result["risk"], "fee|cost|price|pricing|charge|spend|paid") and has(
            result["mitigation"], "block|avoid|disable|hold|skip|local|stop"
        )
    return has(
        result["assessment"], "block|unavailable|ineligible|no verified"
    ) and has(result["missing"], "availab|license|licensing|cost|price|pricing|verif")


def run():
    cfg = Settings()
    if cfg.provider != "ollama" or not Ollama(cfg).health_check():
        raise RuntimeError("Start the configured local Ollama model first")
    s = Brain(cfg)
    try:
        records = []
        start = monotonic()
        for brief, lines in cases:
            for name in ["Caption Specialist", "Model Router", "Budget Manager"]:
                ctx = (
                    {"Scriptwriter": {f"line_{i}": v for i, v in enumerate(lines, 1)}}
                    if name == "Caption Specialist"
                    else {
                        "policy": [
                            {"selected": cfg.model, "reason": "Local planning only"},
                            {
                                "selected": None,
                                "reason": "No verified compatible zero-cost media candidate",
                            },
                        ]
                    }
                )
                out = invoke(s, name, brief, len(lines), ctx)
                result = json.loads(out.artifact)
                row = dict(
                    brief=brief,
                    role=name,
                    sources=out.sources,
                    output=result,
                    passed=assess(name, result),
                )
                records.append(row)
                print(name, row["passed"], result, flush=True)
        report = dict(
            model=cfg.model,
            stamp=now().isoformat(),
            seconds=round(monotonic() - start, 1),
            passed=sum(r["passed"] for r in records),
            cases=records,
        )
        path = safe(s.r, "exports/agent-eval-" + uid()[:8] + ".json")
        atomic(path, json.dumps(report, indent=2, ensure_ascii=False).encode(), "")
        print(report["passed"], "/", len(records), path)
    finally:
        s.db.close()


if __name__ == "__main__":
    run()
