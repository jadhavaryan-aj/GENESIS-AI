import asyncio

from fastapi import FastAPI, Query
from fastapi import Request as HTTPRequest
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .agents import agents
from .config import Settings
from .production import Request
from .routing import Route
from .schemas import Capture
from .service import Brain, Experience
from .workflows import workflows


def create_app(s=None):
    s = s or Brain(Settings())
    app = FastAPI(title=s.cfg.name, version="0.1.0")
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )
    gate = asyncio.Lock()

    @app.middleware("http")
    async def local(request: HTTPRequest, call_next):
        if request.method != "GET":
            if (
                request.headers.get("origin")
                not in (None, str(request.base_url).rstrip("/"))
                or request.headers.get("sec-fetch-site") == "cross-site"
            ):
                return JSONResponse({"detail": "Use local CLI or HTTP client"}, 403)
            length = request.headers.get("content-length", "0")
            if (
                not length.isdigit()
                or int(length) > 64000
                or "transfer-encoding" in request.headers
            ):
                return JSONResponse({"detail": "Body too large"}, 413)
        async with gate:
            return await call_next(request)

    @app.exception_handler(KeyError)
    async def missing(r, e):
        return JSONResponse({"detail": "Record not found"}, 404)

    @app.exception_handler(PermissionError)
    async def denied(r, e):
        return JSONResponse({"detail": "Operation denied"}, 403)

    @app.exception_handler(ValueError)
    async def invalid(r, e):
        return JSONResponse({"detail": "Invalid operation or revision conflict"}, 409)

    @app.exception_handler(RequestValidationError)
    async def fields(r, e):
        return JSONResponse(
            {"detail": [{"field": x["loc"], "error": x["type"]} for x in e.errors()]},
            422,
        )

    @app.get("/health")
    def health():
        return {"database": s.db.execute("select 1").fetchone()[0] == 1}

    v = "/api/v1"
    app.get(v + "/brain/status")(s.status)

    @app.get(v + "/brain/capabilities")
    def capabilities():
        return dict(
            search=True,
            planning=True,
            embeddings=False,
            rendering=False,
            external=False,
        )

    @app.get(v + "/knowledge/search")
    @app.get(v + "/memory/search")
    def search(
        request: HTTPRequest,
        q: str = Query("", max_length=500),
        domain: str | None = None,
        kind: str | None = None,
        tag: str | None = None,
        trust: str | None = None,
        project: str | None = None,
        near: str | None = None,
        limit: int = Query(10, ge=1, le=100),
    ):
        return s.search(
            q,
            tag,
            domain,
            kind,
            trust,
            project,
            limit,
            near,
            "/memory/" in request.url.path,
        )

    @app.get(v + "/knowledge/notes/{id}")
    def note(id: str):
        return s.note(id)

    @app.post(v + "/knowledge/notes", status_code=201)
    @app.post(v + "/memory/record", status_code=201)
    def capture(c: Capture):
        return {"id": s.capture(c)}

    @app.post(v + "/knowledge/reindex")
    def index(rebuild: bool = False):
        return s.index(rebuild)

    app.get(v + "/graph")(s.export_graph)

    @app.get(v + "/graph/neighbors/{id}")
    def neighbors(id: str, depth: int = Query(1, ge=1, le=4)):
        return s.neighbors(id, depth)

    @app.get(v + "/agents")
    def roster():
        return list(agents.values())

    app.get(v + "/models")(s.models)

    @app.post(v + "/models/recommend")
    def recommend(r: Route):
        return s.route(r)

    @app.get(v + "/workflows")
    def flows():
        return [w for _, w in workflows]

    @app.post(v + "/plans", status_code=201)
    def plan(r: Request):
        return s.plan(r)

    @app.get(v + "/tasks/{id}")
    def task(id: str):
        return s.task(id)

    @app.post(v + "/feedback")
    def feedback(x: Experience):
        return s.feedback(x)

    app.get(v + "/learning/proposals")(s.proposals)

    @app.post(v + "/learning/proposals/{id}/approve")
    def approve(id: str):
        return s.decide(id, "approved")

    @app.post(v + "/learning/proposals/{id}/reject")
    def reject(id: str):
        return s.decide(id, "rejected")

    @app.post(v + "/learning/proposals/{id}/rollback")
    def rollback(id: str):
        return s.decide(id, "rolled-back")

    return app
