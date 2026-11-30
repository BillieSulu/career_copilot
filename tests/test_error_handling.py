from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

test_app = FastAPI()


@test_app.get("/test-error")
def trigger_error():
    raise RuntimeError("Internal details should not reach the client")


@test_app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception,
):
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred."
        },
    )


def test_unexpected_error_returns_generic_message():
    with TestClient(test_app, raise_server_exceptions=False) as client:
        response = client.get("/test-error")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "An unexpected server error occurred."
    }
    assert "Internal details" not in response.text
