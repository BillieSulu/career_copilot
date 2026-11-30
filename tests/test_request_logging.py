import logging

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

test_app = FastAPI()
logger = logging.getLogger("app.http")


@test_app.middleware("http")
async def log_http_requests(request: Request, call_next):
    logger.info(
        "HTTP %s %s",
        request.method,
        request.url.path,
    )
    response = await call_next(request)
    logger.info(
        "HTTP request completed with status %s",
        response.status_code,
    )
    return response


@test_app.get("/health")
def health():
    return {"status": "ok"}


def test_request_logging(caplog):
    with caplog.at_level(logging.INFO, logger="app.http"):
        with TestClient(test_app) as client:
            response = client.get("/health")

    assert response.status_code == 200
    assert "HTTP GET /health" in caplog.text
    assert "status 200" in caplog.text
