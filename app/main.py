
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import psutil
import platform
import logging
import os

APP_NAME = os.getenv("APP_NAME", "AI DevOps Monitoring System")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

from app.logging_config import setup_logging

# Configure logging
setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title=APP_NAME,
    description="System Monitoring API",
    version=APP_VERSION
)


# Log every incoming API request
@app.middleware("http")
async def log_requests(request: Request, call_next):

    try:
        response = await call_next(request)

        logger.info(
            "API request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code
            }
        )

        return response

    except Exception:
        logger.exception(
            "API request failed",
            extra={
                "method": request.method,
                "path": request.url.path
            }
        )
        raise


# Handle unexpected application errors
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):

    logger.error(
        "Unexpected application error",
        exc_info=(type(exc), exc, exc.__traceback__)
    )

    return JSONResponse(
        status_code=500,
        content={
            "status": "Error",
            "message": "An internal server error occurred"
        }
    )


@app.get("/")
def home():

    logger.info("Homepage accessed")

    return {
        "message": "AI DevOps Monitoring System is running successfully with Docker and GitHub!"
    }


@app.get("/health")
def health_check():

    return {
        "status": "Healthy",
        "application": APP_NAME,
        "version": APP_VERSION,
        "success": True
    }

@app.get("/system")
def system_metrics():

    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    disk = psutil.disk_usage("/")

    return {
        "hostname": platform.node(),
        "operating_system": platform.system(),
        "cpu_usage_percent": cpu_usage,
        "memory_usage_percent": memory.percent,
        "memory_total_gb": round(
            memory.total / (1024 ** 3), 2
        ),
        "disk_usage_percent": disk.percent
    }
