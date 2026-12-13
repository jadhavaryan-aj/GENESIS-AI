import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError

from .memory import redact
from .schemas import ID, Schema, Text, uid
from .seed import roles, slug


class Input(Schema):
    task: Text
    context: str = ""


class Output(Schema):
    artifact: Text
    sources: list[ID] = []
    model: str | None = None


class Agent(Schema):
    id: str
    name: str
    role: str
    responsibilities: str
    domains: list[str]
    tools: list[str] = ["draft"]
    memory: list[str] = ["read"]
    input_schema: str = "Input"
    output_schema: str = "Output"
    quality: str = "Nonempty typed draft within the brief"
    failure: str = "Stop after bounded retries and preserve prior results"
    limitations: str = "Planning only. No execution or direct writes."
    version: int = 1

    def permit(self, tool, domain, op):
        if (
            tool not in self.tools
            or domain not in self.domains
            or op not in self.memory
        ):
            raise PermissionError("Agent capability denied")


agents = {
    name: Agent(
        id=slug(name),
        name=name,
        role=name,
        responsibilities=role,
        domains=["planning", domain],
    )
    for (name, role), domain in zip(
        roles.items(),
        [
            "workflows",
            "research",
            "storytelling",
            "composition",
            "cinematography",
            "characters",
            "prompts",
            "audio",
            "editing",
            "captions",
            "design",
            "models",
            "cost",
            "evaluation",
            "learning",
        ],
        strict=True,
    )
}
transitions = {
    "RECEIVED": ["VALIDATED"],
    "VALIDATED": ["CLASSIFIED"],
    "CLASSIFIED": ["CONTEXT_RETRIEVED"],
    "CONTEXT_RETRIEVED": ["PLANNING"],
    "PLANNING": ["AWAITING_APPROVAL", "PLAN_READY", "EVALUATING"],
    "AWAITING_APPROVAL": ["PLAN_READY"],
    "PLAN_READY": ["EXECUTING"],
    "EXECUTING": ["EVALUATING"],
    "EVALUATING": ["COMPLETED", "PLAN_READY"],
}


class Task:
    def __init__(self, service):
        self.s = service
        self.id = uid()
        self.history = ["RECEIVED"]
        self.save()

    def save(self, result=None):
        with self.s.db as db:
            db.execute(
                "insert into tasks values(?,?,?,?) on conflict(id) do update set state=excluded.state,history=excluded.history,result=excluded.result",
                (
                    self.id,
                    self.history[-1],
                    json.dumps(self.history),
                    json.dumps(result),
                ),
            )

    def move(self, state, result=None):
        allowed = transitions.get(self.history[-1], [])
        if not allowed or state not in allowed + ["CANCELLED", "FAILED"]:
            raise ValueError("Invalid state transition")
        self.history.append(state)
        self.save(result)

    def run(self, name, inputs: Input, fn, cancel=None):
        agent = agents[name]
        agent.permit("draft", "planning", "read")
        for attempt in range(self.s.cfg.retries + 1):
            if cancel and cancel.is_set():
                self.move("CANCELLED")
                raise ValueError("Cancelled")
            pool = ThreadPoolExecutor(1)
            try:
                out = Output.model_validate(
                    pool.submit(fn, inputs).result(self.s.cfg.timeout)
                )
                log = redact(out.model_dump_json())
                return out
            except Exception as e:
                log = json.dumps(dict(error=type(e).__name__))
                if isinstance(e, TimeoutError) or attempt == self.s.cfg.retries:
                    self.move("FAILED", dict(agent=name, error=type(e).__name__))
                    raise ValueError(f"{name} failed. Inspect task {self.id}") from None
            finally:
                pool.shutdown(wait=False, cancel_futures=True)
                with self.s.db as db:
                    db.execute(
                        "insert into runs(task,agent,attempt,output) values(?,?,?,?)",
                        (self.id, agent.id, attempt, log),
                    )
