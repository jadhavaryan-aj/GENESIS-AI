"""Exercise a real loopback server on an ephemeral port and stop it."""

import socket
import threading
import time

import httpx
import uvicorn

from brain.api import create_app

with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    server = uvicorn.Server(uvicorn.Config(create_app(), log_level="error"))
    thread = threading.Thread(
        target=server.run, kwargs={"sockets": [sock]}, daemon=True
    )
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        with httpx.Client(
            base_url=f"http://127.0.0.1:{sock.getsockname()[1]}", trust_env=False
        ) as c:
            for path in [
                "/health",
                "/docs",
                "/openapi.json",
                "/api/v1/brain/status",
                "/api/v1/knowledge/search?q=lighting",
            ]:
                result = c.get(path)
                result.raise_for_status()
                print(path, result.status_code)
    finally:
        server.should_exit = True
        thread.join(5)
