"""Constrained local decisions. The model may advise, never authorize."""

POLICY_ROLES = {"Model Router", "Budget Manager"}
STYLE = {
    "placement": ("upper third", "lower third", "center"),
    "palette": ("white on black", "amber on charcoal", "black on white"),
    "emphasis": ("bold key words", "underline the focus word", "fade in each phrase"),
}
RISKS = {
    "Unverified API pricing": "Block external requests until rates and authorization are recorded.",
    "Paid retries after a failed render": "Disable automatic paid retries and review errors locally.",
    "Potential asset licensing fees": "Hold asset use until zero-cost rights are documented.",
}
CHECKS = {
    "availability": "Verify local availability and documented output support.",
    "cost": "Verify the price per output and any retry fees.",
    "license": "Verify licensing terms for the intended use.",
}


def choices(role, n):
    if role == "Caption Specialist":
        return {
            f"{key}_{i}": values
            for i in range(1, n + 1)
            for key, values in STYLE.items()
        }
    if role == "Model Router":
        return {"priority": tuple(CHECKS)}
    if role == "Budget Manager":
        return {"risk": tuple(RISKS)}
    return {}


def render(role, n, context, data):
    """Translate model selections into the existing artifact contract."""
    options = choices(role, n)
    if not options:
        return data
    if set(data) != set(options) or any(
        data[key] not in values for key, values in options.items()
    ):
        raise ValueError("Invalid agent selection")
    if role == "Caption Specialist":
        return {
            f"caption_{i}": ", ".join(data[f"{key}_{i}"] for key in STYLE)
            for i in range(1, n + 1)
        }
    if role == "Budget Manager":
        return {"risk": data["risk"], "mitigation": RISKS[data["risk"]]}
    planning, media = context["policy"]
    status = (
        "Blocked" if media["selected"] is None else f"Candidate {media['selected']}"
    )
    return {
        "assessment": f"Planning with {planning['selected']}. Media · {status}. {media['reason']}",
        "missing": CHECKS[data["priority"]],
    }
