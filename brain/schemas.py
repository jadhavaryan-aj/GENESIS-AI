from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import uuid4

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)


def now():
    return datetime.now(UTC)


def uid():
    return uuid4().hex


ID = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,79}$")]
Text = Annotated[str, Field(min_length=1, max_length=4000)]


class Schema(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )


class Meta(Schema):
    id: ID
    title: str = Field(pattern=r"^[\w .()&-]{1,120}$")
    type: Literal[
        "core",
        "knowledge",
        "agent",
        "model",
        "api",
        "workflow",
        "prompt",
        "project",
        "character",
        "experience",
        "feedback",
        "research",
        "decision",
        "evaluation",
        "proposal",
        "index",
        "template",
        "preference",
        "lesson",
        "failure",
        "semantic",
        "procedural",
        "episodic",
    ]
    domain: Text
    status: Literal[
        "approved", "pending", "archived", "rejected", "draft", "rolled-back"
    ]
    trust_level: Literal["curated", "unverified", "reviewed"]
    confidence: float = Field(ge=0, le=1, strict=True)
    version: int = Field(ge=1, strict=True)
    created_at: AwareDatetime
    updated_at: AwareDatetime
    source_type: Text
    source_urls: list[HttpUrl]
    tags: list[Text]
    related: list[Text]
    review_required: bool = Field(strict=True)
    project: ID | None = None

    @model_validator(mode="after")
    def dates(self):
        if self.updated_at < self.created_at:
            raise ValueError("Invalid revision date")
        return self


def metadata(title, kind, domain, id=None, **kw):
    t = now()
    return Meta(
        id=id or uid(),
        title=title,
        type=kind,
        domain=domain,
        status="approved",
        trust_level="curated",
        confidence=0.7,
        version=1,
        created_at=t,
        updated_at=t,
        source_type="original",
        source_urls=[],
        tags=[domain.lower().replace(" ", "-")],
        related=[],
        review_required=False,
        **kw,
    )


class Capture(Schema):
    title: Text
    body: Text
    domain: ID
    type: Literal[
        "semantic",
        "episodic",
        "procedural",
        "preference",
        "knowledge",
        "research",
        "failure",
    ] = "semantic"
    consent: bool = False
    project: ID | None = None
