import logging
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.rate_limiter import limiter
from app.api.routes import router
from app.core.logging_config import configure_logging
from app.db.database import Base, engine
from app.services.llm_services import LLMServiceError
from app.db.job_repository import DatabaseServiceError
from fastapi.middleware.cors import CORSMiddleware

configure_logging()

Base.metadata.create_all(
    bind=engine
)

app = FastAPI(
    title="CareerAI Copilot API",
    description="An AI-powered career assistant that analyzes job descriptions "
        "and helps users understand required skills, qualifications, "
        "and career opportunities.",
    version="0.1.0",
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

logger = logging.getLogger("app.http")

@app.middleware("http")
async def log_http_requests(request: Request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.exception(
            "HTTP %s %s failed after %.2fms",
            request.method,
            request.url.path,
            duration_ms,
        )
        raise

    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "HTTP %s %s completed with status %s in %.2fms",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )

    return response


app.include_router(router)

@app.exception_handler(LLMServiceError)
async def llm_exception_handler(
    request: Request,
    exc: LLMServiceError
):
    status_codes = {
        "invalid_request": 400,
        "authentication_error": 502,
        "permission_error": 502,
        "rate_limit": 429,
        "service_unavailable": 503,
        "timeout": 504,
        "unknown_error": 502,
        "llm_error": 502,
    }

    return JSONResponse(
        status_code=status_codes.get(exc.error_type, 502),
        content={
            "error": exc.error_type,
            "message": exc.message
        }
    )


@app.exception_handler(DatabaseServiceError)
async def database_exception_handler(
    request: Request,
    exc: DatabaseServiceError
):
    return JSONResponse(
        status_code=500,
        content={
            "error": "database_error",
            "message": exc.args[0]
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception,
):
    logger = logging.getLogger(__name__)

    logger.exception(
        "Unhandled exception while processing %s %s",
        request.method,
        request.url.path,
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred."
        },
    )