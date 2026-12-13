from typing import Literal

from pydantic import AwareDatetime, Field, HttpUrl

from .schemas import ID, Schema, Text
from .seed import slug

Category = Literal[
    "LLM",
    "Image",
    "Video",
    "Editing",
    "Voice",
    "Music",
    "Transcription",
    "Embeddings",
    "Evaluation",
]


class Model(Schema):
    id: ID
    display: Text
    category: Category
    provider: str | None = None
    modalities: list[str] = []
    inputs: list[str] = []
    outputs: list[str] = []
    deployment: Literal["local", "cloud"] | None = None
    hardware: str | None = None
    max_ms: int | None = Field(None, gt=0)
    resolutions: list[str] = []
    price: float | None = Field(None, ge=0)
    currency: str | None = None
    unit: str | None = None
    commercial: bool | None = None
    available: bool | None = None
    verified: bool = False
    urls: list[HttpUrl] = []
    verified_at: AwareDatetime | None = None
    limitations: str = "Research candidate. Capabilities and terms unknown."
    quality: int | None = Field(None, ge=0, le=100)


def candidates():
    return [
        Model(id=slug(t), display=t, category=k)
        for k, names in {
            "LLM": "GPT,Claude,Gemini,Qwen,Llama",
            "Image": "FLUX,Stable Diffusion",
            "Video": "Wan,LTX-Video,Kling,Seedance,MiniMax",
            "Voice": "Kokoro,ElevenLabs",
            "Transcription": "Whisper",
        }.items()
        for t in names.split(",")
    ] + [
        Model(
            id="mock-planner",
            display="Mock Planner",
            category="LLM",
            provider="mock",
            modalities=["text"],
            inputs=["text"],
            outputs=["plan"],
            deployment="local",
            hardware="cpu",
            price=0,
            currency="USD",
            unit="plan",
            available=True,
            verified=True,
            limitations="Built-in deterministic planning simulation only",
        )
    ]


class Route(Schema):
    category: Category = "LLM"
    output: Text = "plan"
    modality: Text = "text"
    resolution: str | None = None
    duration_ms: int = Field(0, ge=0)
    commercial: bool = False
    private: bool = True
    budget: float = Field(0, ge=0)
    min_quality: int = Field(0, ge=0, le=100)
    prefer_local: bool = True


class Recommendation(Schema):
    selected: str | None
    reason: str
    excluded: dict[str, str]


def recommend(r: Route, models, providers=("mock",), hardware=("cpu",)):
    eligible = []
    excluded = {}
    for m in models:
        if m.category != r.category:
            continue
        checks = [
            (
                m.verified and m.available and m.provider in providers,
                "Unavailable or unverified",
            ),
            (m.price == 0 and m.price <= r.budget, "Unknown or paid cost blocked"),
            (not r.commercial or m.commercial is True, "Commercial rights unclear"),
            (not r.private or m.deployment == "local", "Privacy"),
            (m.hardware in hardware, "Hardware"),
            (
                r.output in m.outputs and r.modality in m.modalities,
                "Unsupported output",
            ),
            (not r.resolution or r.resolution in m.resolutions, "Resolution"),
            (not r.duration_ms or (m.max_ms or 0) >= r.duration_ms, "Duration"),
            ((m.quality or 0) >= r.min_quality, "Quality"),
        ]
        for ok, reason in checks:
            if not ok:
                excluded[m.id] = reason
                break
        else:
            eligible.append(
                (
                    (m.quality or 0)
                    + 10 * (r.prefer_local and m.deployment == "local"),
                    m.id,
                )
            )
    return Recommendation(
        selected=max(eligible)[1] if eligible else None,
        reason="Verified available zero-cost match within requested constraints"
        if eligible
        else "No verified compatible zero-cost candidate",
        excluded=excluded,
    )
